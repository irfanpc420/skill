"""Triage slide boundaries, overlapping content, font sizes and missing chart descriptions."""
from itertools import combinations
from math import isfinite
from zipfile import ZipFile, BadZipFile
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

EMU = 914400


def analyze(page, boxes, width, height, minimum):
    findings = []
    def flag(code,*shapes):
        findings.append(dict(slide=page, issue=code, objects=list(shapes)))
    for name,x,y,w,h,size in boxes:
        if not all(type(n) in (int,float) and isfinite(n) for n in [x,y,w,h]) or min(w,h)<0:
            raise ValueError("Bad geometry")
        if x < -.005 or y < -.005 or x+w > width+.005 or y+h > height+.005:
            flag("outside",name)
        if size is not None and size < minimum:
            flag("small_type",name)
    for a,b in combinations(boxes,2):
        dx = min(a[1]+a[3],b[1]+b[3])-max(a[1],b[1])
        dy = min(a[2]+a[4],b[2]+b[4])-max(a[2],b[2])
        if dx>.015 and dy>.015:
            flag("intersection",a[0],b[0])
    return findings


def scan(case, path=None):
    minimum = case.get("min_pt",12)
    if type(minimum) not in (float,int) or not 1 <= minimum <= 100:
        raise ValueError("Check font threshold")
    if not path:
        return dict(slides=1,findings=analyze(1,case["boxes"],13.333,7.5,minimum))
    try:
        with ZipFile(path) as z:
            if sum(f.file_size for f in z.infolist())>128*1024**2:
                raise ValueError("Large slide package")
        deck = Presentation(path)
    except BadZipFile as exc:
        raise ValueError("Invalid PPTX") from exc
    reports, notes, charts, inherited = [], [], 0, 0
    for page,slide in enumerate(deck.slides,1):
        boxes = []
        if not slide.has_notes_slide or not slide.notes_slide.notes_text_frame.text.strip():
            notes.append(page)
        for shape in slide.shapes:
            key = f"s{shape.shape_id}"
            if shape.rotation or shape.shape_type == MSO_SHAPE_TYPE.GROUP:
                reports.append(dict(slide=page, issue="transform_review",objects=[key]))
            frames = []
            if shape.has_text_frame and shape.text.strip():
                frames.append(shape.text_frame)
            if shape.has_table:
                frames.extend(c.text_frame for c in shape.table.iter_cells() if c.text.strip())
            if shape.has_chart:
                charts += 1
                desc = shape._element.xpath(".//p:cNvPr/@descr")
                if not desc or not desc[0].strip():
                    reports.append(dict(slide=page,issue="chart_description",objects=[key]))
            sizes = []
            for frame in frames:
                for p in frame.paragraphs:
                    for r in p.runs:
                        size = r.font.size or p.font.size
                        if size:
                            sizes.append(size.pt)
                        else:
                            inherited += 1
            if not frames and not shape.has_table and not shape.has_chart and shape.shape_type not in (
                    MSO_SHAPE_TYPE.PICTURE, MSO_SHAPE_TYPE.GROUP):
                continue
            coords = [shape.left,shape.top,shape.width,shape.height]
            if None in coords:
                reports.append(dict(slide=page,issue="missing_bounds",objects=[key]))
                continue
            boxes.append([key,*[n/EMU for n in coords],min(sizes,default=None)])
        reports.extend(analyze(page,boxes,deck.slide_width/EMU,deck.slide_height/EMU,minimum))
    return dict(slides=len(deck.slides),charts=charts,missing_notes=notes,
                inherited_runs=inherited, findings=reports)


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--file", type=Path)
    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        result = scan(case,args.file)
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
