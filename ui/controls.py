# -*- coding: utf-8 -*-
"""
ui/controls.py
──────────────
ControlsCard — το widget με τα controls του χρήστη:
  • input για αριθμό samples
  • checkbox για noise
  • κουμπιά Generate / Export / Clear

Εκθέτει μόνο signals και ένα απλό property API —
δεν ξέρει τίποτα για το worker ή το export.
"""

from PyQt5.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QCheckBox, QSizePolicy,
)
from PyQt5.QtGui import QIntValidator
from PyQt5.QtCore import pyqtSignal

from config import SAMPLES_MIN, SAMPLES_MAX


class ControlsCard(QFrame):
    """
    Signals
    -------
    generate_requested(int, bool)   — (n_samples, add_noise)
    export_requested()
    clear_requested()
    """

    generate_requested   = pyqtSignal(int, bool)
    export_requested     = pyqtSignal()          # Excel
    export_csv_requested = pyqtSignal()          # CSV
    clear_requested      = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("cardFrame")
        self._build()

    # ── Layout ────────────────────────────────────────────────────────────────
    def _build(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(16)

        # label + input
        lbl = QLabel("Number of samples:")
        lbl.setFixedWidth(155)
        layout.addWidget(lbl)

        self._input = QLineEdit()
        self._input.setPlaceholderText("{} – {}".format(SAMPLES_MIN, SAMPLES_MAX))
        self._input.setFixedWidth(100)
        self._input.setValidator(
            QIntValidator(SAMPLES_MIN, SAMPLES_MAX, self)
        )
        self._input.setText("100")
        self._input.returnPressed.connect(self._on_generate_clicked)
        layout.addWidget(self._input)

        # noise checkbox
        self._chk_noise = QCheckBox(
            "Add realistic noise  (\u00b15% biological variation)"
        )
        layout.addWidget(self._chk_noise)

        layout.addStretch()

        # ── buttons ──
        self._btn_generate = QPushButton("\u2699  Generate")
        self._btn_generate.setObjectName("generateBtn")
        self._btn_generate.clicked.connect(self._on_generate_clicked)
        layout.addWidget(self._btn_generate)

        self._btn_export = QPushButton("\u2b07  Export Excel")
        self._btn_export.setObjectName("exportBtn")
        self._btn_export.setEnabled(False)
        self._btn_export.clicked.connect(self.export_requested.emit)
        layout.addWidget(self._btn_export)

        self._btn_csv = QPushButton("\U0001f4c4  Export CSV")
        self._btn_csv.setObjectName("exportCsvBtn")
        self._btn_csv.setEnabled(False)
        self._btn_csv.clicked.connect(self.export_csv_requested.emit)
        layout.addWidget(self._btn_csv)

        self._btn_clear = QPushButton("\u2715  Clear")
        self._btn_clear.setObjectName("clearBtn")
        self._btn_clear.setEnabled(False)
        self._btn_clear.clicked.connect(self.clear_requested.emit)
        layout.addWidget(self._btn_clear)

    # ── Slots ─────────────────────────────────────────────────────────────────
    def _on_generate_clicked(self):
        text = self._input.text().strip()
        if not text:
            return
        n = int(text)
        if SAMPLES_MIN <= n <= SAMPLES_MAX:
            self.generate_requested.emit(n, self._chk_noise.isChecked())

    # ── Public API ────────────────────────────────────────────────────────────
    @property
    def noise_enabled(self):
        return self._chk_noise.isChecked()

    def set_busy(self, busy):
        """Lock/unlock interactive controls during generation."""
        self._btn_generate.setEnabled(not busy)
        self._btn_export.setEnabled(False)
        self._btn_csv.setEnabled(False)
        self._btn_clear.setEnabled(False)
        self._input.setEnabled(not busy)
        self._chk_noise.setEnabled(not busy)

    def set_done(self, has_data):
        """Re-enable buttons after generation finishes."""
        self._btn_generate.setEnabled(True)
        self._btn_export.setEnabled(has_data)
        self._btn_csv.setEnabled(has_data)
        self._btn_clear.setEnabled(has_data)
        self._input.setEnabled(True)
        self._chk_noise.setEnabled(True)

    def validate_input(self):
        """
        Returns (ok, n_samples, error_message).
        Called by the parent before emitting generate_requested.
        """
        text = self._input.text().strip()
        if not text:
            return False, 0, "Please enter a number of samples."
        n = int(text)
        if not (SAMPLES_MIN <= n <= SAMPLES_MAX):
            return False, 0, "Number of samples must be between {} and {}.".format(
                SAMPLES_MIN, SAMPLES_MAX
            )
        return True, n, ""