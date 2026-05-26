# -*- coding: utf-8 -*-
"""
exporter.py
───────────
Αποθήκευση dataset σε .xlsx με openpyxl.
Καμία εξάρτηση από PyQt5 — μπορεί να κληθεί από οποιοδήποτε context.

Public API
──────────
  export_xlsx(path, dataset, noise_enabled) -> None
  Raises: any openpyxl / IO exception (caller handles UI feedback)
"""

import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from config import (
    XLSX_SHEET_TITLE,
    XLSX_HEADER_COLOR,
    XLSX_META_BG_COLOR,
    XLSX_META_FG_COLOR,
    XLSX_BODY_COLOR_ODD,
    XLSX_BODY_COLOR_EVEN,
    XLSX_BODY_FG_COLOR,
    XLSX_GRID_COLOR,
    XLSX_COL_WIDTHS,
    MODEL_A,
    MODEL_B,
    NOISE_PCT,
)

# Human-readable column headers for the spreadsheet
_XLSX_HEADERS = [
    "Sample",
    "CFU",
    "log10(CFU)",
    "Predicted log10(IBC)",
    "Predicted IBC",
]


def export_xlsx(path, dataset, noise_enabled):
    """
    Write *dataset* to an .xlsx file at *path*.

    Parameters
    ----------
    path          : str  — file system path (must end with .xlsx)
    dataset       : list of rows  [[sample, cfu, log_cfu, log_ibc, ibc], ...]
    noise_enabled : bool — recorded in the meta header row
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = XLSX_SHEET_TITLE

    _write_meta_row(ws, noise_enabled)
    _write_header_row(ws)
    _write_data_rows(ws, dataset)
    _apply_column_widths(ws)

    ws.freeze_panes = "A3"
    wb.save(path)


# ── Private helpers ───────────────────────────────────────────────────────────

def _thin_border():
    side = Side(border_style="thin", color=XLSX_GRID_COLOR)
    return Border(left=side, right=side, top=side, bottom=side)


def _write_meta_row(ws, noise_enabled):
    """Row 1: merged cell with model equation and noise status."""
    col_count = len(_XLSX_HEADERS)
    ws.merge_cells(start_row=1, start_column=1,
                   end_row=1,   end_column=col_count)
    cell = ws.cell(row=1, column=1)
    noise_txt = "ON ±{:.0f}%".format(NOISE_PCT * 100) if noise_enabled else "OFF"
    cell.value = (
        "BactoScan CFU/IBC Dataset  |  "
        "Model: log10(IBC) = {a} × log10(CFU) + {b}  |  "
        "Noise: {n}".format(a=MODEL_A, b=MODEL_B, n=noise_txt)
    )
    cell.font      = Font(bold=True, color=XLSX_META_FG_COLOR, size=11)
    cell.fill      = PatternFill("solid", fgColor=XLSX_META_BG_COLOR)
    cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 22


def _write_header_row(ws):
    """Row 2: column headers with blue background."""
    hdr_font   = Font(bold=True, color="FFFFFF", size=11)
    hdr_fill   = PatternFill("solid", fgColor=XLSX_HEADER_COLOR)
    hdr_align  = Alignment(horizontal="center", vertical="center")
    border     = _thin_border()

    for col_i, label in enumerate(_XLSX_HEADERS, start=1):
        cell = ws.cell(row=2, column=col_i, value=label)
        cell.font      = hdr_font
        cell.fill      = hdr_fill
        cell.alignment = hdr_align
        cell.border    = border
    ws.row_dimensions[2].height = 20


def _write_data_rows(ws, dataset):
    """Rows 3+: alternating-colour data cells."""
    body_font = Font(color=XLSX_BODY_FG_COLOR, size=10)
    num_align = Alignment(horizontal="center")
    border    = _thin_border()

    fill_odd  = PatternFill("solid", fgColor=XLSX_BODY_COLOR_ODD)
    fill_even = PatternFill("solid", fgColor=XLSX_BODY_COLOR_EVEN)

    for row_offset, row_data in enumerate(dataset):
        xlsx_row = row_offset + 3
        fill = fill_odd if (xlsx_row % 2 == 1) else fill_even

        for col_i, value in enumerate(row_data, start=1):
            cell = ws.cell(row=xlsx_row, column=col_i, value=value)
            cell.font      = body_font
            cell.fill      = fill
            cell.alignment = num_align
            cell.border    = border


def _apply_column_widths(ws):
    for i, width in enumerate(XLSX_COL_WIDTHS, start=1):
        ws.column_dimensions[get_column_letter(i)].width = width
