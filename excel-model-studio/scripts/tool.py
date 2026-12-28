"""Build a driver-based operating model with cached results and a two-variable sensitivity table."""
from decimal import Decimal, ROUND_HALF_UP
import io
import xlsxwriter

SCENARIOS = {"Low": 85, "Base": 100, "High": 115}


def positive(n, allow_zero=True):
    if type(n) is not int or not (0 if allow_zero else 1) <= n <= 1000000:
        raise ValueError("Use whole amounts up to one million")
    return n


def model(case):
    price = positive(case["price"], False)
    cost, fixed = positive(case["cost"]), positive(case["fixed"])
    scenario = case["scenario"]
    factor = SCENARIOS[scenario]
    periods = case["periods"]
    if not 2 <= len(periods) <= 12 or len({p["label"] for p in periods}) != len(periods):
        raise ValueError("Use 2 to 12 distinct periods")
    if not all(isinstance(x, str) and x.strip() and len(x) <= 80
               for x in [case["title"], case["source"], case["currency"]]):
        raise ValueError("Missing metadata")
    data = []
    for p in periods:
        if not isinstance(p["label"], str) or not 1 <= len(p["label"].strip()) <= 10:
            raise ValueError("Short period labels required")
        volume, plan = positive(p["units"]), positive(p["plan"])
        units = (volume*factor+50)//100
        profit = units*(price-cost)-fixed
        target = plan*(price-cost)-fixed
        data.append([p["label"], volume, plan, units, units*price, units*cost, profit, target, profit-target])
    return data


def brief(case, rows):
    info = {k: case[k] for k in ("title", "currency", "source", "scenario")}
    return dict(info, metric="Operating profit",
                periods=[dict(label=r[0], forecast=r[6], plan=r[7]) for r in rows])


def build(case):
    rows = model(case)
    stream = io.BytesIO()
    book = xlsxwriter.Workbook(stream, {"in_memory": True, "strings_to_formulas": False,
                                        "strings_to_urls": False})
    navy, teal = "#122E45", "#006D66"
    title = book.add_format(dict(bg_color=navy, font_color="white", bold=True, font_size=15, valign="vcenter"))
    band = book.add_format(dict(bg_color=teal, font_color="white", bold=True, valign="vcenter"))
    num = '#,##0;[Red](#,##0);"-"'
    calc = book.add_format(dict(num_format=num))
    entry = book.add_format(dict(font_color="#1558A3", bg_color="#EDF5FF", num_format=num))
    money = book.add_format(dict(num_format="#,##0.00"))
    centered = book.add_format(dict(align="center", bold=True, top=1))
    percent = book.add_format(dict(num_format="0%"))
    total = book.add_format(dict(num_format=num, top=1, bold=True, font_color=navy))
    deficit = book.add_format(dict(bg_color="#FBE3DD", font_color="#8C2316"))
    summary, inputs, detail, stress = [book.add_worksheet(n) for n in ("Review","Inputs","Model","Sensitivity")]
    for sheet in book.worksheets():
        sheet.hide_gridlines(2)
        sheet.set_landscape()
        sheet.fit_to_pages(1, 1)
        sheet.set_paper(9)
        sheet.set_default_row(21)
        sheet.set_row(0, 32)
        sheet.set_column(0, 8, 16)
        sheet.set_footer("&LPlanning model&R&P / &N")
    inputs.merge_range("A1:F1", "Assumptions and scenario", title)
    inputs.set_column("A:A", 25)
    inputs.write_row("A3", ["Driver","Value"], band)
    for i, (key, label) in enumerate([("price","Unit price"),("cost","Unit cost"),("fixed","Fixed per period"),
                                       ("scenario","Scenario")], 4):
        inputs.write(i-1, 0, label)
        inputs.write(i-1, 1, case[key], entry)
        book.define_name("Driver_"+key, f"=Inputs!$B${i}")
    inputs.data_validation("B4", {"validate":"integer","criteria":"between","minimum":1,"maximum":1000000})
    inputs.data_validation("B5:B6", {"validate":"integer","criteria":"between","minimum":0,"maximum":1000000})
    inputs.data_validation("B7", {"validate":"list","source":list(SCENARIOS)})
    inputs.write_row("D3", ["Scenario","Volume"], band)
    for i, (name, factor) in enumerate(SCENARIOS.items(), 3):
        inputs.write(i, 3, name)
        inputs.write(i, 4, factor/100, percent)
    factor = SCENARIOS[case["scenario"]]/100
    inputs.write("A8", "Volume factor")
    inputs.write_formula("B8", "=VLOOKUP(Driver_scenario,D4:E6,2,FALSE)", percent, factor)
    inputs.merge_range("A10:F10", "Edit blue cells. Scenario changes forecast volume only. Plan stays fixed.")
    inputs.merge_range("A11:F11", case["source"])
    detail.merge_range("A1:I1", "Operating profit by period   /   "+case["currency"], title)
    detail.write_row("A3", ["Period","Base units","Plan units","Forecast units","Sales","Variable cost","Profit","Plan profit","Variance"], band)
    detail.freeze_panes(3, 1)
    for i, row in enumerate(rows, 4):
        detail.write_string(i-1, 0, row[0])
        detail.write_row(i-1, 1, row[1:3], entry)
        formulas = [f"ROUND(B{i}*ROUND(100*Inputs!$B$8,0)/100,0)", f"D{i}*Driver_price", f"D{i}*Driver_cost",
                    f"E{i}-F{i}-Driver_fixed", f"C{i}*(Driver_price-Driver_cost)-Driver_fixed", f"G{i}-H{i}"]
        for j, expr in enumerate(formulas, 3):
            detail.write_formula(i-1, j, "="+expr, calc, row[j])
    end = len(rows)+3
    detail.data_validation(f"B4:C{end}", {"validate":"integer","criteria":"between","minimum":0,"maximum":1000000})
    detail.conditional_format(f"I4:I{end}", {"type":"cell","criteria":"<","value":0,"format":deficit})
    detail.write(end, 0, "Total", total)
    sums = [sum(r[j] for r in rows) for j in range(1,9)]
    for j, col in enumerate("BCDEFGHI",1):
        detail.write_formula(end, j, f"=SUM({col}4:{col}{end})", total, sums[j-1])
    summary.merge_range("A1:H1", case["title"]+"   /   "+case["currency"], title)
    summary.write_row("A3", ["Scenario","Profit","Plan profit","Variance","Check"], band)
    summary.write_formula("A4","=Driver_scenario",None,case["scenario"])
    for j, col in enumerate("GHI",1):
        summary.write_formula(3, j, f"=Model!{col}{end+1}", total, sums[4+j])
    summary.write_formula("E4",'=IF(B4-C4=D4,"OK","REVIEW")',centered,"OK")
    chart = book.add_chart({"type":"column"})
    for j, color in [(6,teal),(7,"#A7BDD1")]:
        chart.add_series({"name":["Model",2,j],"categories":["Model",3,0,end-1,0],
                          "values":["Model",3,j,end-1,j],"fill":{"color":color},"border":{"none":True}})
    chart.set_title({"name":"Forecast and plan by period"})
    chart.set_x_axis({"label_position":"low"})
    chart.set_legend({"position":"bottom"})
    chart.set_size({"width":740,"height":337})
    summary.insert_chart("A6", chart)
    summary.merge_range("A23:H23", case["source"])
    stress.merge_range("A1:F1", "Total profit by unit price and cost", title)
    stress.write("A3","Cost / price",band)
    for i, pct in enumerate((90,100,110)):
        stress.write_formula(2, i+1, f"=Driver_price*{pct}/100",money,case["price"]*pct/100)
        stress.write_formula(i+3,0, f"=Driver_cost*{pct}/100",money,case["cost"]*pct/100)
    for i, cp in enumerate((90,100,110),4):
        for j, pp in enumerate((90,100,110),1):
            expr = f"=ROUND(Model!$D${end+1}*({chr(65+j)}$3-$A{i})-Driver_fixed*{len(rows)},0)"
            cached = Decimal(sums[2]*(case["price"]*pp-case["cost"]*cp))/100-case["fixed"]*len(rows)
            stress.write_formula(i-1,j,expr,calc,int(cached.quantize(Decimal(1),rounding=ROUND_HALF_UP)))
    stress.merge_range("A8:F8","Rows vary cost and columns vary price by 10%. The centre matches Review.")
    book.close()
    return stream.getvalue(), brief(case, rows)


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--brief", type=Path)
    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        data, result = build(case)
        if args.out:
            with args.out.open("xb") as dest:
                dest.write(data)
        if args.brief:
            with args.brief.open("x", encoding="utf-8") as dest:
                json.dump(result, dest, indent=2)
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
