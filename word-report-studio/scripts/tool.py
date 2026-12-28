"""Write a native Word decision memo with repeating headers, page fields and reconciled figures."""
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

from datetime import date
from io import BytesIO


def check_text(value, limit):
    if not isinstance(value,str) or not value.strip() or len(value)>limit or not value.isprintable():
        raise ValueError("Check text length and control characters")
    return value


def prepare(case, brief=None):
    data = dict(case)
    if brief is not None:
        for key in ("title","scenario","metric","currency","source","periods"):
            if key in case and case[key] != brief[key]:
                raise ValueError("Refresh the narrative or remove duplicated data before merging")
            data[key] = brief[key]
    for key, limit in {"title":48,"source":80,"scenario":20,"metric":28,"currency":5,
                       "decision":76,"context":185}.items():
        check_text(data[key],limit)
    periods, actions = data["periods"], data["actions"]
    if not 2 <= len(periods) <= 12 or len({r["label"] for r in periods})!=len(periods):
        raise ValueError("Expected distinct periods")
    for row in periods:
        if check_text(row["label"],10).startswith("="):
            raise ValueError("Use literal labels in embedded chart workbooks")
        for key in ("forecast","plan"):
            if type(row[key]) is not int or abs(row[key])>999999999:
                raise ValueError("Use bounded whole figures")
    if not 1 <= len(actions) <= 4:
        raise ValueError("Expected one to four actions")
    for action in actions:
        check_text(action["task"],60)
        check_text(action["owner"],22)
        if date.fromisoformat(action["due"]).isoformat()!=action["due"]:
            raise ValueError("Expected ISO date")
    a, b = (sum(r[k] for r in periods) for k in ("forecast","plan"))
    return data, dict(forecast=a,plan=b,variance=a-b,periods=len(periods))


def headline(data, stats):
    delta = stats["variance"]
    gap = "matches plan" if not delta else (
        f'{data["currency"]} {abs(delta):,} {"below" if delta < 0 else "above"} plan')
    return data["metric"]+(" " if not delta else " is ")+gap

def element(tag,**attrs):
    node = OxmlElement("w:"+tag)
    for k,v in attrs.items():
        node.set(qn("w:"+k),v)
    return node


def grid(doc,rows,widths,numeric=False):
    table = doc.add_table(rows=0,cols=len(widths))
    table.autofit = False
    for column,width in zip(table.columns,widths):
        column.width = Inches(width)
    for i,values in enumerate(rows):
        row = table.add_row()
        properties = row._tr.get_or_add_trPr()
        properties.append(element("cantSplit"))
        if not i:
            properties.append(element("tblHeader"))
        for j, (cell, value) in enumerate(zip(row.cells,values)):
            cell.width = Inches(widths[j])
            accent = numeric and i==len(rows)-1
            bg = "15354A" if not i else ("CBEBE5" if accent else ("EEF5F6" if i%2 else "FFFFFF"))
            cell._tc.get_or_add_tcPr().append(element("shd",fill=bg))
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            if numeric and j:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            r = p.add_run(value)
            r.bold = i==0 or accent
            r.font.size = Pt(10.5)
            r.font.color.rgb = RGBColor.from_string("FFFFFF" if not i else "142E43")


def build(case,brief=None):
    data, totals = prepare(case,brief)
    doc = Document()
    doc.core_properties.title = data["title"]
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.27), Inches(11.69)
    section.left_margin = section.right_margin = Inches(.85)
    section.top_margin, section.bottom_margin = Inches(.91), Inches(.88)
    for name,size,color in [("Normal",11,"142E43"),("Title",23,"142E43"),("Heading 1",14,"006D66")]:
        style = doc.styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_after = Pt(5)
        style.paragraph_format.space_before = Pt(10 if name=="Heading 1" else 0)
    header = section.header.paragraphs[0]
    header.add_run("OPERATIONS REVIEW    /    "+data["title"]).bold = True
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer.add_run(data["scenario"]+" scenario    /    ")
    footer._p.append(element("fldSimple",instr="PAGE"))
    footer.add_run(" of ")
    footer._p.append(element("fldSimple",instr="NUMPAGES"))
    doc.add_heading(headline(data,totals),0)
    doc.add_paragraph(data["context"])
    doc.add_heading("Decision for review",1)
    doc.add_paragraph(data["decision"])
    def numbers():
        doc.add_heading(data["metric"]+" by period ("+data["currency"]+")",1)
        rows = [["Period","Forecast","Plan","Variance"]]
        for row in data["periods"]:
            a,b = row["forecast"],row["plan"]
            rows.append([row["label"],f"{a:,}",f"{b:,}",f"{a-b:+,}"])
        rows.append(["Total",f'{totals["forecast"]:,}',f'{totals["plan"]:,}',f'{totals["variance"]:+,}'])
        grid(doc,rows,[1.62,1.65,1.65,1.65],True)
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.add_run("Source: "+data["source"]).italic = True
    long = len(data["periods"])>6 or len(data["actions"])>2
    if not long:
        numbers()
    doc.add_heading("Next steps",1)
    grid(doc,[["Action","Owner","Due"]]+[[a["task"],a["owner"],a["due"]] for a in data["actions"]],
         [3.56,1.8,1.21])
    if long:
        doc.add_page_break()
        numbers()
    stream = BytesIO()
    doc.save(stream)
    return stream.getvalue(),totals


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--brief", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        brief = json.loads(args.brief.read_text(encoding="utf-8-sig")) if args.brief else None
        payload,result = build(case,brief)
        if args.out:
            with args.out.open("xb") as dest:
                dest.write(payload)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (ValueError, KeyError, TypeError, AttributeError, ArithmeticError, OSError, IndexError) as exc:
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
