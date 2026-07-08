#!/usr/bin/env python3
"""Write APKPure classification rows to a three-sheet XLSX workbook.

Input JSON must be a list of objects with Chinese column names, or an object
with a top-level `rows` list. This script does not fetch APKPure pages.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

COLUMNS = [
    "关键字",
    "游戏名",
    "游戏链接",
    "版本号",
    "发布日期",
    "ABI/架构",
    "版本页链接",
    "判断结果",
    "原因",
    "备注",
]
SHEETS = ["符合条件", "不符合", "待确认"]
COLORS = {"符合条件": "70AD47", "不符合": "A5A5A5", "待确认": "F4B183"}
WIDTHS = [12, 34, 62, 16, 14, 22, 62, 12, 44, 44]


def load_rows(path: Path) -> list[dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(data, dict):
        data = data.get("rows", [])
    if not isinstance(data, list):
        raise SystemExit("Input JSON must be a list or an object with rows[].")
    rows = []
    for item in data:
        if not isinstance(item, dict):
            raise SystemExit("Each row must be a JSON object.")
        row = {col: str(item.get(col, "") or "") for col in COLUMNS}
        if row["判断结果"] not in SHEETS:
            row["判断结果"] = "待确认"
            if not row["原因"]:
                row["原因"] = "判断结果缺失或未知"
        rows.append(row)
    return rows


def write_workbook(rows: list[dict[str, str]], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    wb.remove(wb.active)

    for sheet_name in SHEETS:
        ws = wb.create_sheet(sheet_name)
        ws.append(COLUMNS)
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor=COLORS[sheet_name])
        for row in rows:
            if row["判断结果"] == sheet_name:
                ws.append([row.get(col, "") for col in COLUMNS])
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for idx, width in enumerate(WIDTHS, start=1):
            ws.column_dimensions[chr(64 + idx)].width = width
        for line in ws.iter_rows():
            for cell in line:
                cell.alignment = Alignment(wrap_text=True, vertical="top")

    wb.save(output)


def main() -> int:
    parser = argparse.ArgumentParser(description="Write APKPure result rows to XLSX.")
    parser.add_argument("input", type=Path, help="UTF-8 JSON file with rows")
    parser.add_argument("output", type=Path, help="Output .xlsx path")
    args = parser.parse_args()
    rows = load_rows(args.input)
    write_workbook(rows, args.output)
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

