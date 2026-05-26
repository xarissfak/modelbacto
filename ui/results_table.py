# -*- coding: utf-8 -*-
"""
ui/results_table.py
───────────────────
ResultsTable — QTableWidget wrapper.

Responsibilities
─────────────────
  • Column setup & sizing
  • Populating rows from a dataset
  • Cell colour-coding by IBC value
  • Clearing

The widget knows nothing about workers, files, or the main window.
"""

from PyQt5.QtWidgets import (
    QTableWidget, QTableWidgetItem, QHeaderView, QSizePolicy,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor

from config import (
    TABLE_COLUMNS,
    IBC_LOW_COLOUR, IBC_MID_COLOUR, IBC_HIGH_COLOUR,
    IBC_LOW_THRESHOLD, IBC_HIGH_THRESHOLD,
)

# Column index constants (mirrors TABLE_COLUMNS order)
COL_SAMPLE   = 0
COL_CFU      = 1
COL_LOG_CFU  = 2
COL_LOG_IBC  = 3
COL_IBC      = 4


class ResultsTable(QTableWidget):

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_columns()
        self._setup_appearance()

    # ── Setup ─────────────────────────────────────────────────────────────────
    def _setup_columns(self):
        self.setColumnCount(len(TABLE_COLUMNS))
        headers = [col[1] for col in TABLE_COLUMNS]
        self.setHorizontalHeaderLabels(headers)

        for idx, _label, width, _align in TABLE_COLUMNS:
            self.setColumnWidth(idx, width)

        # Last column stretches to fill remaining space
        self.horizontalHeader().setStretchLastSection(True)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)

    def _setup_appearance(self):
        self.setAlternatingRowColors(True)
        self.setEditTriggers(QTableWidget.NoEditTriggers)
        self.setSelectionBehavior(QTableWidget.SelectRows)
        self.verticalHeader().setVisible(False)
        self.setShowGrid(True)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    # ── Public API ────────────────────────────────────────────────────────────
    def populate(self, dataset):
        """
        Fill the table with *dataset*.

        Parameters
        ----------
        dataset : list of [sample, cfu, log_cfu, log_ibc, ibc]
        """
        self.setRowCount(0)
        self.setRowCount(len(dataset))

        for row_idx, row_data in enumerate(dataset):
            for col_idx, value in enumerate(row_data):
                item = self._make_item(col_idx, value)
                self.setItem(row_idx, col_idx, item)

    def clear_data(self):
        self.setRowCount(0)

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _make_item(self, col_idx, value):
        text = self._format_value(col_idx, value)
        item = QTableWidgetItem(text)
        item.setTextAlignment(Qt.AlignCenter)

        if col_idx == COL_IBC:
            item.setForeground(QColor(self._ibc_colour(value)))

        return item

    @staticmethod
    def _format_value(col_idx, value):
        if col_idx in (COL_LOG_CFU, COL_LOG_IBC):
            return "{:.6f}".format(value)
        if col_idx in (COL_CFU, COL_IBC):
            return "{:,}".format(value)
        return str(value)

    @staticmethod
    def _ibc_colour(ibc_value):
        if ibc_value < IBC_LOW_THRESHOLD:
            return IBC_LOW_COLOUR
        if ibc_value < IBC_HIGH_THRESHOLD:
            return IBC_MID_COLOUR
        return IBC_HIGH_COLOUR
