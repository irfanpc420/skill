"""Publish a decision deck with editable charts, native tables and presenter notes."""
from pptx import Presentation
from pptx.util import Inches as inch, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_TICK_LABEL_POSITION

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

INK, SEA, PAPER, MUTED, LIGHT = "132D41","00756E","FAF9F5","496277","D2E4E4"
rgb = RGBColor.from_string


def paint(fill,color):
    fill.solid()
    fill.fore_color.rgb = rgb(color)


def style(font,size,color,bold=False):
    font.name = "Calibri"
    font.size = Pt(size)
    font.bold = bold
    font.color.rgb = rgb(color)


def text(slide,name,content,x,y,w,h,pt,color,bold=False):
    shape = slide.shapes.add_textbox(inch(x),inch(y),inch(w),inch(h))
    shape.name = name
    frame = shape.text_frame
    frame.word_wrap = True
    frame.auto_size = None
    frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = frame.paragraphs[0]
    p.text = content
    style(p.font,pt,color,bold)


def table(slide,rows,widths,y,height,numeric=False):
    box = slide.shapes.add_table(len(rows),len(widths),inch(.72),inch(y),inch(sum(widths)),inch(height))
    grid = box.table
    for j,width in enumerate(widths):
        grid.columns[j].width = inch(width)
    for i,row in enumerate(rows):
        for j,value in enumerate(row):
            cell = grid.cell(i,j)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            paint(cell.fill,INK if not i else ("E8F1F0" if i%2 else PAPER))
            p = cell.text_frame.paragraphs[0]
            p.text = value
            p.alignment = PP_ALIGN.RIGHT if j and numeric else PP_ALIGN.LEFT
            style(p.font,15 if not i else 16,"FFFFFF" if not i else INK,j==0 or i==0)


def build(case,brief=None):
    data, totals = prepare(case,brief)
    deck = Presentation()
    deck.slide_width,deck.slide_height = inch(13.333333),inch(7.5)
    deck.core_properties.title = data["title"]
    periods = data["periods"]
    def page(section,notes,dark=False):
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        paint(slide.background.fill,INK if dark else PAPER)
        text(slide,"Section",section.upper(),.72,.4,11.9,.4,14,"82E2CF" if dark else SEA,True)
        text(slide,"Source",data["source"],.72,6.92,11,.34,12,LIGHT if dark else MUTED)
        text(slide,"Folio",f"{len(deck.slides):02}",12,6.92,.6,.34,12,LIGHT if dark else MUTED)
        slide.notes_slide.notes_text_frame.text = notes+"\nSource: "+data["source"]
        return slide
    intro = page(data["title"],data["decision"]+"\n"+data["context"],True)
    text(intro,"Finding",headline(data,totals),.72,1.28,11.9,2.52,44,"FFFFFF",True)
    text(intro,"Period",f'{periods[0]["label"]} to {periods[-1]["label"]}    /    {data["scenario"]} scenario',
         .76,4.18,11.5,.56,23,"82E2CF")
    text(intro,"Totals",f'Forecast {totals["forecast"]:,}     /     Plan {totals["plan"]:,}     ({data["currency"]})',
         .76,5.1,11.6,.75,22,LIGHT)
    chart_page = page("Forecast and plan",data["context"])
    text(chart_page,"Measure",data["metric"]+" by period ("+data["currency"]+")",.72,.94,11.8,.72,30,INK,True)
    series = CategoryChartData()
    series.categories = [r["label"] for r in periods]
    for key in ("forecast","plan"):
        series.add_series(key.title(),[r[key] for r in periods],number_format="#,##0")
    graphic = chart_page.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED,inch(.68),inch(1.96),
                                        inch(11.96),inch(4.58),series)
    graphic._element.xpath(".//p:cNvPr")[0].set("descr",headline(data,totals)+". Values follow in the period table.")
    chart = graphic.chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.include_in_layout = False
    chart.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    chart.value_axis.tick_labels.number_format = "#,##0"
    style(chart.font,14,INK)
    for item,color in zip(chart.series,[SEA,"9FB5CB"]):
        paint(item.format.fill,color)
    for start in range(0,len(periods),6):
        slide = page("Period detail","Variance equals forecast minus plan. Parent figures use the same units.")
        text(slide,"Title","How the forecast differs from plan",.72,.95,11.9,.7,30,INK,True)
        rows = [["Period","Forecast","Plan","Variance"]]
        for row in periods[start:start+6]:
            a,b = row["forecast"],row["plan"]
            rows.append([row["label"],f"{a:,}",f"{b:,}",f"{a-b:+,}"])
        table(slide,rows,[2.9,3,3,3],2,.61*len(rows),True)
        text(slide,"Units",data["metric"]+"   /   "+data["currency"],.72,6.42,11,.34,14,MUTED)
    end = page("Decision",data["decision"]+"\nConfirm every owner and date before distribution.")
    text(end,"Question",data["decision"],.72,.88,11.9,1.36,28,INK,True)
    text(end,"Context",data["context"],.72,2.32,11.9,1.24,18,MUTED)
    rows = [["Next step","Owner","Due"]]+[[a["task"],a["owner"],a["due"]] for a in data["actions"]]
    table(end,rows,[6.9,3,2],3.7,3.05)
    stream = BytesIO()
    deck.save(stream)
    return stream.getvalue(), dict(totals, slides=len(deck.slides))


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
