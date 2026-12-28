"""Reconcile two one-currency ledgers by exact text keys and integer cents."""
from collections import defaultdict, Counter
import csv
from decimal import Decimal
from io import BytesIO
import re
import xlsxwriter


def cents(text):
    if not isinstance(text, str) or not re.fullmatch(r"-?[0-9]{1,11}(?:\.[0-9]{1,2})?", text):
        raise ValueError("Expected amount text with at most two decimals")
    return int(Decimal(text)*100)


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as stream:
        reader = csv.reader(stream,strict=True)
        if next(reader,[]) != ["id","amount"]:
            raise ValueError("Expected id,amount")
        return list(reader)


def reconcile(case):
    buckets = defaultdict(lambda: [[],[]])
    tolerance = cents(case["tolerance"])
    if tolerance < 0 or not re.fullmatch("[A-Z]{3}",case["currency"]):
        raise ValueError("Use one declared currency and a nonnegative tolerance")
    for side, label in enumerate(("left","right")):
        for index, (key, amount) in enumerate(case[label],2):
            if not isinstance(key,str) or not key.strip() or key.strip()!=key or len(key)>128:
                raise ValueError("Check exact IDs")
            buckets[key][side].append((index,cents(amount)))
    rows, counts = [], Counter()
    for key, (left,right) in sorted(buckets.items()):
        a,b = [sum(n for _,n in group) for group in (left,right)]
        delta = a-b
        if max(len(left),len(right)) > 1:
            status = "ambiguous"
        elif not left or not right:
            status = "left_only" if left else "right_only"
        elif not delta:
            status = "exact"
        else:
            status = "tolerance" if abs(delta) <= tolerance else "amount"
        counts[status] += 1
        refs = [",".join(str(i) for i,_ in g) for g in (left,right)]
        if max(map(len,refs)) > 32000:
            raise ValueError("Excessive duplicates")
        rows.append([key,status,a,b,delta,*refs])
    if not rows or len(rows)>100000:
        raise ValueError("Use 1 to 100000 IDs")
    totals = [sum(r[j] for r in rows) for j in (2,3,4)]
    if max(sum(abs(r[j]) for r in rows) for j in (2,3,4)) >= 10**14:
        raise ValueError("Split ledger before writing to Excel")
    summary = dict(currency=case["currency"],counts=dict(counts),left_cents=totals[0],
                   right_cents=totals[1],difference_cents=totals[2],
                   gross_difference_cents=sum(abs(r[4]) for r in rows))
    return rows,summary


def build(rows, summary):
    buffer = BytesIO()
    book = xlsxwriter.Workbook(buffer,{"in_memory":True,"strings_to_formulas":False,"strings_to_urls":False})
    fmt = book.add_format({"num_format":'#,##0.00;[Red](#,##0.00);0.00'})
    head = book.add_format(dict(bg_color="#17344A",font_color="white",bold=True,font_size=14,valign="vcenter"))
    for label,items in [("Exceptions",[r for r in rows if r[1] not in ("exact","tolerance")]),("Full ledger",rows)]:
        sheet = book.add_worksheet(label)
        sheet.hide_gridlines(2)
        sheet.set_column(0,6,19)
        sheet.set_row(0,32)
        sheet.merge_range("A1:G1",label+"   /   "+summary["currency"],head)
        sheet.freeze_panes(3,2)
        names = ["ID","Status","Left","Right","Difference","Left records","Right records"]
        if items:
            sheet.add_table(2,0,len(items)+2,6,{"columns":[{"header":n} for n in names],"style":"Table Style Medium 2"})
            for i,row in enumerate(items,3):
                sheet.write_row(i,0,row[:2])
                sheet.write_row(i,2,[v/100 for v in row[2:5]],fmt)
                sheet.write_row(i,5,row[5:])
        else:
            sheet.write("A3","No exceptions")
        sheet.set_landscape()
        sheet.fit_to_pages(1,0)
        sheet.repeat_rows(0,2)
    book.close()
    return buffer.getvalue()


def main():
    import argparse
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("--left", type=Path)
    parser.add_argument("--right", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8-sig"))
        if bool(args.left) != bool(args.right):
            raise ValueError("Supply both ledgers")
        if args.left:
            case.update(left=read(args.left),right=read(args.right))
        rows,result = reconcile(case)
        if args.out:
            payload = build(rows,result)
            with args.out.open("xb") as dest:
                dest.write(payload)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (csv.Error, ValueError, KeyError, TypeError, AttributeError, ArithmeticError, OSError, IndexError) as exc:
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
