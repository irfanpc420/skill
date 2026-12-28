"""Fill literal Word placeholders across styled runs, tables, headers and footers."""
from collections import Counter
from io import BytesIO
import re
from zipfile import ZipFile, BadZipFile
from docx import Document
from lxml import etree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
SPACE = "{http://www.w3.org/XML/1998/namespace}space"
TOKEN = re.compile(r"\{\{([A-Za-z][A-Za-z0-9_]{0,63})\}\}")


def replace(nodes, values, used):
    text = "".join(t.text or "" for t in nodes)
    residual = TOKEN.sub("", text)
    if "{{" in residual or "}}" in residual:
        raise ValueError("Malformed or split placeholder")
    spans = []
    offset = 0
    for node in nodes:
        stop = offset+len(node.text or "")
        spans.append((offset,stop,node))
        offset = stop
    for match in reversed(list(TOKEN.finditer(text))):
        key = match[1]
        if key not in values:
            raise ValueError("Missing value")
        used[key] += 1
        for start,end,node in spans:
            if start>=match.end() or end<=match.start() or start==end:
                continue
            current = node.text
            prefix = current[:max(0,match.start()-start)]
            suffix = current[max(0,match.end()-start):]
            node.text = prefix + (values[key] if start<=match.start() else "") + suffix
            node.set(SPACE,"preserve")


def edit(payload, values, used):
    root = ET.fromstring(payload, ET.XMLParser(resolve_entities=False,no_network=True))
    if root.getroottree().docinfo.doctype:
        raise ValueError("DTD unsupported")
    initial = sum(used.values())
    for p in root.iter(W+"p"):
        text = "".join(t.text or "" for t in p.iter(W+"t"))
        if "{{" not in text and "}}" not in text:
            continue
        nodes = []
        for child in p:
            if child.tag == W+"pPr":
                continue
            if child.tag != W+"r":
                raise ValueError("Use ordinary text runs for template paragraphs")
            for piece in child:
                if piece.tag == W+"t":
                    nodes.append(piece)
                elif piece.tag != W+"rPr":
                    replace(nodes,values,used)
                    nodes = []
        replace(nodes,values,used)
    if sum(used.values()) == initial:
        return payload
    return ET.tostring(root,encoding="UTF-8",xml_declaration=True,standalone=True)


def build(case, path=None):
    values = case["values"]
    if not isinstance(values,dict) or not values or not all(
            isinstance(v,str) and len(v)<=2000 and v.isprintable() and "{{" not in v and "}}" not in v
            for v in values.values()):
        raise ValueError("Use single-line literal text")
    stream = BytesIO()
    if path:
        stream.write(path.read_bytes())
    else:
        doc = Document()
        doc.add_paragraph(case["template"])
        doc.save(stream)
    out, used = BytesIO(), Counter()
    with ZipFile(stream) as archive, ZipFile(out,"w") as dest:
        if len(archive.namelist())!=len(set(archive.namelist())) or "word/document.xml" not in archive.namelist():
            raise ValueError("Invalid package")
        if sum(f.file_size for f in archive.infolist())>64*1024**2:
            raise ValueError("Large package")
        for part in archive.infolist():
            name = part.filename
            if name.lower().endswith("vbaproject.bin") or name.startswith("_xmlsignatures/"):
                raise ValueError("Use an unsigned macro-free DOCX")
            raw = archive.read(name)
            if re.fullmatch(r"word/(document|header[0-9]+|footer[0-9]+)\.xml",name):
                raw = edit(raw,values,used)
            dest.writestr(part,raw)
    if used.keys()!=values.keys():
        raise ValueError("Unused template keys")
    return out.getvalue(),dict(count=sum(used.values()),fields=len(used))


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--file", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        data,result = build(case,args.file)
        if args.out:
            with args.out.open("xb") as dest:
                dest.write(data)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (BadZipFile,ET.XMLSyntaxError,ValueError, KeyError, TypeError, AttributeError, ArithmeticError, OSError, IndexError) as exc:
        if isinstance(exc, KeyError):
            detail = f"Missing key {exc}"
        elif isinstance(exc, FileExistsError):
            detail = "Output exists. Choose a new path"
        elif isinstance(exc, OSError):
            detail = exc.strerror or "File access failed"
        else:
            detail = str(exc) or "Check the input structure"
        clean = "".join(c if c.isprintable() else " " for c in detail)
        parser.error(f"{type(exc).__name__}: {clean[:240]}")


if __name__ == "__main__":
    main()
