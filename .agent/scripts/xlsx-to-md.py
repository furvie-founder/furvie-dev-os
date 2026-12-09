#!/usr/bin/env python3
"""Convert an .xlsx feature sheet to a Markdown table per sheet (stdlib only).

Usage: python3 -I xlsx-to-md.py <file.xlsx> > feature-sheet.md
Blank cells in the first column repeat the value above (grouped rows).
"""
import sys, zipfile, xml.etree.ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
T = "{%s}t" % NS["m"]


def col_index(ref):
    n = 0
    for ch in ref:
        if ch.isalpha():
            n = n * 26 + ord(ch.upper()) - 64
    return n - 1


def main(path):
    z = zipfile.ZipFile(path)
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            shared.append("".join(t.text or "" for t in si.iter(T)))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    for sheet in wb.find("m:sheets", NS):
        target = rels[sheet.get("{%s}id" % NS["r"])].lstrip("/")
        target = target if target.startswith("xl/") else "xl/" + target
        rows = []
        for row in ET.fromstring(z.read(target)).iter("{%s}row" % NS["m"]):
            cells = {}
            for c in row.findall("m:c", NS):
                v, kind = c.find("m:v", NS), c.get("t")
                if kind == "s" and v is not None:
                    val = shared[int(v.text)]
                elif kind == "inlineStr":
                    val = "".join(t.text or "" for t in c.iter(T))
                else:
                    val = v.text if v is not None else ""
                cells[col_index(c.get("r", "A"))] = val.strip().replace("|", "/").replace("\n", "<br>")
            if any(cells.values()):
                rows.append(cells)
        if not rows:
            continue
        width = max(max(r) for r in rows) + 1
        print(f"## {sheet.get('name')}\n")
        last_first = ""
        for i, r in enumerate(rows):
            vals = [r.get(j, "") for j in range(width)]
            if i > 0:
                vals[0] = vals[0] or last_first
                last_first = vals[0]
            print("| " + " | ".join(vals) + " |")
            if i == 0:
                print("|" + " --- |" * width)
        print()


if __name__ == "__main__":
    main(sys.argv[1])
