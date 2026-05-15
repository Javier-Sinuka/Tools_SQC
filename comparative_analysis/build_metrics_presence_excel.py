#!/usr/bin/env python3
"""
Genera una tabla Excel legible a partir de metrics_presence_matrix.csv.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from metric_definitions import DEFAULT_OUTPUT_DIR


DEFAULT_INPUT_CSV = DEFAULT_OUTPUT_DIR / "metrics_presence_matrix.csv"
DEFAULT_OUTPUT_XLSX = DEFAULT_OUTPUT_DIR / "metrics_presence_matrix.xlsx"

HEADER_FILL = PatternFill(fill_type="solid", fgColor="1F4E78")
HEADER_FONT = Font(color="FFFFFF", bold=True)
SECTION_FILL = PatternFill(fill_type="solid", fgColor="D9EAF7")
TRUE_FILL = PatternFill(fill_type="solid", fgColor="C6EFCE")
FALSE_FILL = PatternFill(fill_type="solid", fgColor="F2DCDB")
THIN_BORDER = Border(
    left=Side(style="thin", color="B7B7B7"),
    right=Side(style="thin", color="B7B7B7"),
    top=Side(style="thin", color="B7B7B7"),
    bottom=Side(style="thin", color="B7B7B7"),
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Genera un Excel agrupado y formateado desde metrics_presence_matrix.csv."
    )
    parser.add_argument(
        "--input-csv",
        default=str(DEFAULT_INPUT_CSV),
        help="Ruta del CSV consolidado de presencia.",
    )
    parser.add_argument(
        "--output-xlsx",
        default=str(DEFAULT_OUTPUT_XLSX),
        help="Ruta del archivo Excel a generar.",
    )
    return parser.parse_args()


def resolve_path(path_str: str) -> Path:
    return Path(path_str).expanduser().resolve()


def apply_excel_formatting(workbook_path: Path) -> None:
    workbook = load_workbook(workbook_path)
    worksheet = workbook["Presence Matrix"]

    worksheet.freeze_panes = "D2"
    worksheet.auto_filter.ref = worksheet.dimensions

    for cell in worksheet[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = THIN_BORDER

    section_start = 2
    current_section = worksheet["B2"].value

    for row_index in range(2, worksheet.max_row + 2):
        section_value = worksheet[f"B{row_index}"].value if row_index <= worksheet.max_row else None
        if section_value != current_section:
            worksheet.merge_cells(start_row=section_start, start_column=1, end_row=row_index - 1, end_column=1)
            merged_cell = worksheet.cell(row=section_start, column=1)
            merged_cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            merged_cell.font = Font(bold=True)
            for merge_row in range(section_start, row_index):
                for col in range(1, worksheet.max_column + 1):
                    worksheet.cell(row=merge_row, column=col).border = THIN_BORDER
                    if col == 1:
                        worksheet.cell(row=merge_row, column=col).fill = SECTION_FILL
            section_start = row_index
            current_section = section_value

    for row in worksheet.iter_rows(min_row=2, max_row=worksheet.max_row, min_col=2, max_col=3):
        for cell in row:
            cell.alignment = Alignment(vertical="center", wrap_text=True)
            cell.border = THIN_BORDER

    for row in worksheet.iter_rows(min_row=2, max_row=worksheet.max_row, min_col=4, max_col=worksheet.max_column):
        for cell in row:
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = THIN_BORDER
            if cell.value == "true":
                cell.fill = TRUE_FILL
            elif cell.value == "false":
                cell.fill = FALSE_FILL

    widths = {
        "A": 18,
        "B": 24,
        "C": 42,
    }
    for column_letter, width in widths.items():
        worksheet.column_dimensions[column_letter].width = width

    for column_index in range(4, worksheet.max_column + 1):
        worksheet.column_dimensions[worksheet.cell(row=1, column=column_index).column_letter].width = 14

    workbook.save(workbook_path)


def main() -> int:
    args = parse_args()
    input_csv = resolve_path(args.input_csv)
    output_xlsx = resolve_path(args.output_xlsx)

    if not input_csv.exists():
        raise SystemExit(f"No existe el CSV de entrada: {input_csv}")

    dataframe = pd.read_csv(input_csv, dtype=str).fillna("false")
    dataframe = dataframe.rename(
        columns={
            "section_id": "Section ID",
            "section_name": "Section",
            "metric_name": "Metric",
            "metric_key": "Metric Key",
        }
    )

    ordered_columns = ["Section", "Metric", "Metric Key"] + [
        column
        for column in dataframe.columns
        if column not in {"Section ID", "Section", "Metric", "Metric Key"}
    ]
    export_frame = dataframe[["Section ID", *ordered_columns]].copy()

    output_xlsx.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(output_xlsx, engine="openpyxl") as writer:
        export_frame.to_excel(writer, sheet_name="Presence Matrix", index=False)

    apply_excel_formatting(output_xlsx)
    print(f"Excel generado: {output_xlsx}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
