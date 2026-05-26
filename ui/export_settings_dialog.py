# -*- coding: utf-8 -*-
"""
ui/export_settings_dialog.py
-----------------------------
ExportSettingsDialog -- QDialog with tabs for all CSV export settings.

Tabs
----
  1. Job        -- Job name, type, dates, inWS start
  2. Timing     -- Start time, interval
  3. Simulation -- NOBOTTLE, Empty, Discarded, MEAN
  4. Preview    -- live plaintext preview of the generated CSV

Public API
----------
  dialog = ExportSettingsDialog(dataset, parent)
  if dialog.exec_() == QDialog.Accepted:
      settings = dialog.get_settings()   # plain dict
"""

import datetime
import traceback

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QCheckBox,
    QComboBox, QSpinBox, QTabWidget, QWidget,
    QPlainTextEdit, QDialogButtonBox, QFrame,
    QSizePolicy, QTimeEdit, QMessageBox,
)
from PyQt5.QtCore import Qt, QTime
from PyQt5.QtGui import QFont

from config import (
    CSV_DEFAULT_JOB_NAME,
    CSV_DEFAULT_JOB_TYPE,
    CSV_DEFAULT_START_INW,
    CSV_DEFAULT_START_TIME,
    CSV_DEFAULT_INTERVAL_S,
    CSV_DEFAULT_NOBOTTLE,
    CSV_DEFAULT_NOBOTTLE_FREQ,
    CSV_DEFAULT_EMPTY_ENTRY,
    CSV_DEFAULT_DISCARDED,
    CSV_DEFAULT_INCLUDE_MEAN,
)


class ExportSettingsDialog(QDialog):

    def __init__(self, dataset, parent=None):
        super().__init__(parent)
        self._dataset = dataset
        self.setWindowTitle("CSV Export Settings -- BactoScan FC Format")
        self.setMinimumSize(700, 540)
        self.setWindowFlags(
            self.windowFlags() & ~Qt.WindowContextHelpButtonHint
        )
        try:
            self._build_ui()
            self._refresh_preview()
        except Exception:
            traceback.print_exc()

    # -------------------------------------------------------------------------
    # UI Build
    # -------------------------------------------------------------------------

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setSpacing(10)
        root.setContentsMargins(14, 12, 14, 10)

        title = QLabel("Configure CSV Export  --  BactoScan FC Format")
        title.setObjectName("sectionLabel")
        root.addWidget(title)

        sep = QFrame()
        sep.setObjectName("separatorLine")
        sep.setFrameShape(QFrame.HLine)
        root.addWidget(sep)

        # --- Tabs (NO emoji in labels -- cp1253 safe) ---
        self._tabs = QTabWidget()
        self._tabs.addTab(self._build_tab_job(),        "  Job  ")
        self._tabs.addTab(self._build_tab_timing(),     "  Timing  ")
        self._tabs.addTab(self._build_tab_simulation(), "  Simulation  ")
        self._tabs.addTab(self._build_tab_preview(),    "  Preview  ")
        self._tabs.currentChanged.connect(self._on_tab_changed)
        root.addWidget(self._tabs)

        # --- OK / Cancel ---
        btns = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        btns.button(QDialogButtonBox.Ok).setText("Export")
        btns.button(QDialogButtonBox.Ok).setObjectName("generateBtn")
        btns.button(QDialogButtonBox.Cancel).setObjectName("clearBtn")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        root.addWidget(btns)

    # -------------------------------------------------------------------------
    # Tab 1 -- Job
    # -------------------------------------------------------------------------

    def _build_tab_job(self):
        tab = QWidget()
        grid = QGridLayout(tab)
        grid.setSpacing(12)
        grid.setContentsMargins(16, 16, 16, 16)
        grid.setColumnStretch(1, 1)

        row = 0

        grid.addWidget(self._lbl("Job name:"), row, 0)
        self._inp_job_name = QLineEdit(CSV_DEFAULT_JOB_NAME)
        self._inp_job_name.setPlaceholderText("e.g.  PAIDIS")
        self._inp_job_name.textChanged.connect(self._refresh_preview)
        grid.addWidget(self._inp_job_name, row, 1)
        row += 1

        grid.addWidget(self._lbl("Job type:"), row, 0)
        self._cmb_job_type = QComboBox()
        self._cmb_job_type.addItems(["NORMAL", "BLANK"])
        self._cmb_job_type.setCurrentText(CSV_DEFAULT_JOB_TYPE)
        self._cmb_job_type.currentTextChanged.connect(self._on_job_type_changed)
        self._cmb_job_type.currentTextChanged.connect(self._refresh_preview)
        grid.addWidget(self._cmb_job_type, row, 1)
        row += 1

        grid.addWidget(self._lbl("Collection date:"), row, 0)
        today = datetime.date.today().strftime("%d/%m/%Y")
        self._inp_col_date = QLineEdit(today)
        self._inp_col_date.setPlaceholderText("dd/mm/yyyy")
        self._inp_col_date.textChanged.connect(self._refresh_preview)
        grid.addWidget(self._inp_col_date, row, 1)
        row += 1

        grid.addWidget(self._lbl("Measurement date:"), row, 0)
        self._inp_meas_date = QLineEdit(today)
        self._inp_meas_date.setPlaceholderText(
            "dd/mm/yyyy  (date on each data row)"
        )
        self._inp_meas_date.textChanged.connect(self._refresh_preview)
        grid.addWidget(self._inp_meas_date, row, 1)
        row += 1

        grid.addWidget(self._lbl("Starting #inWS:"), row, 0)
        self._spn_inws = QSpinBox()
        self._spn_inws.setRange(1, 99999)
        self._spn_inws.setValue(CSV_DEFAULT_START_INW)
        self._spn_inws.valueChanged.connect(self._refresh_preview)
        grid.addWidget(self._spn_inws, row, 1)
        row += 1

        grid.setRowStretch(row, 1)
        return tab

    # -------------------------------------------------------------------------
    # Tab 2 -- Timing
    # -------------------------------------------------------------------------

    def _build_tab_timing(self):
        tab = QWidget()
        grid = QGridLayout(tab)
        grid.setSpacing(12)
        grid.setContentsMargins(16, 16, 16, 16)
        grid.setColumnStretch(1, 1)

        row = 0

        grid.addWidget(self._lbl("Start time:"), row, 0)
        h, m, s = [int(x) for x in CSV_DEFAULT_START_TIME.split(":")]
        self._te_start = QTimeEdit(QTime(h, m, s))
        self._te_start.setDisplayFormat("HH:mm:ss")
        self._te_start.timeChanged.connect(self._refresh_preview)
        grid.addWidget(self._te_start, row, 1)
        row += 1

        grid.addWidget(self._lbl("Interval (seconds):"), row, 0)
        self._spn_interval = QSpinBox()
        self._spn_interval.setRange(10, 3600)
        self._spn_interval.setValue(CSV_DEFAULT_INTERVAL_S)
        self._spn_interval.setSuffix("  s")
        self._spn_interval.valueChanged.connect(self._refresh_preview)
        grid.addWidget(self._spn_interval, row, 1)
        row += 1

        info = QLabel(
            "Tip: real BactoScan FC measurements are spaced ~72 s apart."
        )
        info.setObjectName("statusLabel")
        info.setWordWrap(True)
        grid.addWidget(info, row, 0, 1, 2)
        row += 1

        grid.setRowStretch(row, 1)
        return tab

    # -------------------------------------------------------------------------
    # Tab 3 -- Simulation extras
    # -------------------------------------------------------------------------

    def _build_tab_simulation(self):
        tab = QWidget()
        grid = QGridLayout(tab)
        grid.setSpacing(12)
        grid.setContentsMargins(16, 16, 16, 16)
        grid.setColumnStretch(1, 1)

        row = 0

        # NOBOTTLE
        grid.addWidget(self._lbl("NOBOTTLE rows:"), row, 0)
        self._chk_nobottle = QCheckBox("Insert every N samples")
        self._chk_nobottle.setChecked(CSV_DEFAULT_NOBOTTLE)
        self._chk_nobottle.stateChanged.connect(self._refresh_preview)
        grid.addWidget(self._chk_nobottle, row, 1)
        row += 1

        grid.addWidget(self._lbl("  frequency (N):"), row, 0)
        self._spn_nb_freq = QSpinBox()
        self._spn_nb_freq.setRange(1, 100)
        self._spn_nb_freq.setValue(CSV_DEFAULT_NOBOTTLE_FREQ)
        self._spn_nb_freq.valueChanged.connect(self._refresh_preview)
        grid.addWidget(self._spn_nb_freq, row, 1)
        row += 1

        grid.addWidget(self._separator(), row, 0, 1, 2)
        row += 1

        # EMPTY
        grid.addWidget(self._lbl("EMPTY rows:"), row, 0)
        self._chk_empty = QCheckBox("Low Volume entries")
        self._chk_empty.setChecked(CSV_DEFAULT_EMPTY_ENTRY)
        self._chk_empty.stateChanged.connect(self._refresh_preview)
        grid.addWidget(self._chk_empty, row, 1)
        row += 1

        grid.addWidget(self._separator(), row, 0, 1, 2)
        row += 1

        # Discarded
        grid.addWidget(self._lbl("DISCARDED rows:"), row, 0)
        self._chk_discarded = QCheckBox("***** discarded measurement")
        self._chk_discarded.setChecked(CSV_DEFAULT_DISCARDED)
        self._chk_discarded.stateChanged.connect(self._refresh_preview)
        grid.addWidget(self._chk_discarded, row, 1)
        row += 1

        grid.addWidget(self._separator(), row, 0, 1, 2)
        row += 1

        # MEAN row
        grid.addWidget(self._lbl("MEAN row:"), row, 0)
        self._chk_mean = QCheckBox("Append MEAN row  (BLANK jobs only)")
        self._chk_mean.setChecked(CSV_DEFAULT_INCLUDE_MEAN)
        self._chk_mean.setEnabled(CSV_DEFAULT_JOB_TYPE == "BLANK")
        self._chk_mean.stateChanged.connect(self._refresh_preview)
        grid.addWidget(self._chk_mean, row, 1)
        row += 1

        grid.setRowStretch(row, 1)
        return tab

    # -------------------------------------------------------------------------
    # Tab 4 -- Preview
    # -------------------------------------------------------------------------

    def _build_tab_preview(self):
        tab = QWidget()
        vb = QVBoxLayout(tab)
        vb.setContentsMargins(8, 8, 8, 8)

        lbl = QLabel("Live preview -- first 40 lines of the generated CSV:")
        lbl.setObjectName("statusLabel")
        vb.addWidget(lbl)

        self._preview_box = QPlainTextEdit()
        self._preview_box.setReadOnly(True)
        self._preview_box.setFont(QFont("Courier New", 9))
        self._preview_box.setLineWrapMode(QPlainTextEdit.NoWrap)
        vb.addWidget(self._preview_box)

        return tab

    # -------------------------------------------------------------------------
    # Helpers
    # -------------------------------------------------------------------------

    @staticmethod
    def _lbl(text):
        l = QLabel(text)
        l.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        return l

    @staticmethod
    def _separator():
        f = QFrame()
        f.setObjectName("separatorLine")
        f.setFrameShape(QFrame.HLine)
        return f

    def _on_job_type_changed(self, job_type):
        if hasattr(self, "_chk_mean"):
            self._chk_mean.setEnabled(job_type == "BLANK")

    # Tab index 3 = Preview
    def _on_tab_changed(self, idx):
        if idx == 3:
            self._refresh_preview()

    # -------------------------------------------------------------------------
    # Settings dict
    # -------------------------------------------------------------------------

    def get_settings(self):
        """Return all settings as a plain dict (no PyQt5 types)."""
        t = self._te_start.time()
        start_time_str = "{:02d}:{:02d}:{:02d}".format(
            t.hour(), t.minute(), t.second()
        )
        return {
            "job_name":         self._inp_job_name.text().strip() or "Simulation",
            "job_type":         self._cmb_job_type.currentText(),
            "collection_date":  self._inp_col_date.text().strip(),
            "measurement_date": self._inp_meas_date.text().strip(),
            "start_inws":       self._spn_inws.value(),
            "start_time":       start_time_str,
            "interval_s":       self._spn_interval.value(),
            "nobottle":         self._chk_nobottle.isChecked(),
            "nobottle_freq":    self._spn_nb_freq.value(),
            "empty_entry":      self._chk_empty.isChecked(),
            "discarded":        self._chk_discarded.isChecked(),
            "include_mean":     self._chk_mean.isChecked(),
        }

    # -------------------------------------------------------------------------
    # Live preview
    # -------------------------------------------------------------------------

    def _refresh_preview(self, *args):
        if not hasattr(self, "_preview_box"):
            return
        try:
            from csv_exporter import preview_rows
            settings   = self.get_settings()
            preview_ds = self._dataset[:20] if self._dataset else []
            lines      = preview_rows(preview_ds, settings)
            display    = "\n".join(lines[:40])
            if len(lines) > 40:
                display += "\n... ({} more lines)".format(len(lines) - 40)
            self._preview_box.setPlainText(display)
        except Exception:
            self._preview_box.setPlainText(
                "Preview error:\n" + traceback.format_exc()
            )