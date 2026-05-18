from __future__ import annotations

from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side


HEADER_FILL = PatternFill(fill_type="solid", fgColor="1F4E78")
HEADER_FONT = Font(color="FFFFFF", bold=True)
TRUE_FILL = PatternFill(fill_type="solid", fgColor="C6EFCE")
FALSE_FILL = PatternFill(fill_type="solid", fgColor="F2DCDB")
SECTION_METRIC_FILLS = [
    PatternFill(fill_type="solid", fgColor="FFF2CC"),
    PatternFill(fill_type="solid", fgColor="BFD7F1"),
]
THIN_BORDER = Border(
    left=Side(style="thin", color="B7B7B7"),
    right=Side(style="thin", color="B7B7B7"),
    top=Side(style="thin", color="B7B7B7"),
    bottom=Side(style="thin", color="B7B7B7"),
)


def apply_matrix_formatting(workbook_path: Path, *, value_mode: bool) -> None:
    workbook = load_workbook(workbook_path)
    worksheet = workbook["Matrix"]

    worksheet.freeze_panes = "C2"
    worksheet.auto_filter.ref = worksheet.dimensions

    for cell in worksheet[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = THIN_BORDER

    section_ranges = []
    section_start = 2
    current_section = worksheet["A2"].value
    section_index = 0

    for row_index in range(2, worksheet.max_row + 1):
        section_value = worksheet[f"A{row_index}"].value
        if section_value != current_section:
            section_ranges.append((section_start, row_index - 1, section_index))
            section_start = row_index
            current_section = section_value
            section_index += 1
    section_ranges.append((section_start, worksheet.max_row, section_index))

    section_fill_by_row = {}
    for start_row, end_row, index in section_ranges:
        fill = SECTION_METRIC_FILLS[index % len(SECTION_METRIC_FILLS)]
        for row_index in range(start_row, end_row + 1):
            section_fill_by_row[row_index] = fill

    for row_index in range(2, worksheet.max_row + 1):
        for col_index in range(1, worksheet.max_column + 1):
            cell = worksheet.cell(row=row_index, column=col_index)
            cell.border = THIN_BORDER
            cell.alignment = Alignment(vertical="center", wrap_text=True)

        metric_cell = worksheet.cell(row=row_index, column=2)
        metric_cell.fill = section_fill_by_row[row_index]

        for col_index in range(3, worksheet.max_column + 1):
            cell = worksheet.cell(row=row_index, column=col_index)
            value = "" if cell.value is None else str(cell.value).strip()
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            if value_mode:
                cell.fill = TRUE_FILL if value else FALSE_FILL
            elif value == "true":
                cell.fill = TRUE_FILL
            elif value == "false":
                cell.fill = FALSE_FILL

    for start_row, end_row, _ in section_ranges:
        if end_row > start_row:
            worksheet.merge_cells(
                start_row=start_row,
                start_column=1,
                end_row=end_row,
                end_column=1,
            )
        section_cell = worksheet.cell(row=start_row, column=1)
        section_cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        section_cell.font = Font(bold=True, size=14)

    worksheet.column_dimensions["A"].width = 22
    worksheet.column_dimensions["B"].width = 42
    for column_index in range(3, worksheet.max_column + 1):
        column_letter = worksheet.cell(row=1, column=column_index).column_letter
        worksheet.column_dimensions[column_letter].width = 14

    workbook.save(workbook_path)
