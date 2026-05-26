# -*- coding: utf-8 -*-
"""
ui/main_window.py
─────────────────
MainWindow — κεντρικό παράθυρο της εφαρμογής.

Ρόλος: orchestration μόνο.
  • Δημιουργεί και συνδέει τα sub-widgets
  • Εκκινεί/σταματά τον GeneratorWorker
  • Ενημερώνει status bar και stats
  • Καλεί τον exporter

Δεν περιέχει pipeline logic, export logic, ή styling.
"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QProgressBar, QFrame, QFileDialog, QMessageBox,
    QSizePolicy, QDialog,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from config import (
    APP_NAME, APP_VERSION,
    WINDOW_W, WINDOW_H,
    MODEL_A, MODEL_B,
    XLSX_DEFAULT_NAME,
    CSV_DEFAULT_NAME,
)
from worker import GeneratorWorker
from exporter import export_xlsx
from csv_exporter import export_csv
from ui.controls import ControlsCard
from ui.results_table import ResultsTable
from ui.export_settings_dialog import ExportSettingsDialog


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self._dataset = []
        self._worker  = None
        self._build_ui()
        self.setWindowTitle("{name}  v{ver}".format(
            name=APP_NAME, ver=APP_VERSION
        ))
        self.resize(WINDOW_W, WINDOW_H)
        self._center_on_screen()

    # ── Layout ────────────────────────────────────────────────────────────────
    def _build_ui(self):
        root_widget = QWidget()
        self.setCentralWidget(root_widget)

        layout = QVBoxLayout(root_widget)
        layout.setContentsMargins(18, 14, 18, 12)
        layout.setSpacing(10)

        layout.addWidget(self._make_header())
        layout.addWidget(self._make_separator())

        # Controls card
        self._controls = ControlsCard()
        self._controls.generate_requested.connect(self._on_generate)
        self._controls.export_requested.connect(self._on_export)
        self._controls.export_csv_requested.connect(self._on_export_csv)
        self._controls.clear_requested.connect(self._on_clear)
        layout.addWidget(self._controls)

        # Progress bar
        self._progress = QProgressBar()
        self._progress.setRange(0, 100)
        self._progress.setValue(0)
        self._progress.setFixedHeight(18)
        layout.addWidget(self._progress)

        # Results table
        self._table = ResultsTable()
        layout.addWidget(self._table)

        # Status row
        layout.addLayout(self._make_status_row())

    def _make_header(self):
        wrapper = QWidget()
        vb = QVBoxLayout(wrapper)
        vb.setContentsMargins(0, 0, 0, 0)
        vb.setSpacing(2)

        title = QLabel("BactoScan  CFU / IBC  Dataset  Simulator")
        title.setObjectName("titleLabel")
        vb.addWidget(title)

        subtitle = QLabel(
            "Linear regression:  "
            "log\u2081\u2080(IBC) = {a} \u00d7 log\u2081\u2080(CFU) + {b}".format(
                a=MODEL_A, b=MODEL_B
            )
        )
        subtitle.setObjectName("subtitleLabel")
        vb.addWidget(subtitle)
        return wrapper

    def _make_separator(self):
        line = QFrame()
        line.setObjectName("separatorLine")
        line.setFrameShape(QFrame.HLine)
        return line

    def _make_status_row(self):
        row = QHBoxLayout()

        self._lbl_status = QLabel("Ready.")
        self._lbl_status.setObjectName("statusLabel")
        row.addWidget(self._lbl_status)
        row.addStretch()

        self._lbl_stats = QLabel("")
        self._lbl_stats.setObjectName("statsLabel")
        row.addWidget(self._lbl_stats)
        return row

    # ── Worker management ─────────────────────────────────────────────────────
    def _on_generate(self, n_samples, add_noise):
        # Validate (ControlsCard already guards range, but double-check)
        if n_samples < 1:
            return

        self._abort_worker()
        self._reset_for_generation()

        self._worker = GeneratorWorker(n_samples, add_noise, self)
        self._worker.progress.connect(self._progress.setValue)
        self._worker.finished.connect(self._on_generation_finished)
        self._worker.error.connect(self._on_generation_error)
        self._worker.start()

        self._controls.set_busy(True)
        self._lbl_status.setText(
            "Generating {} samples…".format(n_samples)
        )

    def _abort_worker(self):
        if self._worker and self._worker.isRunning():
            self._worker.abort()
            self._worker.wait()

    def _reset_for_generation(self):
        self._dataset = []
        self._table.clear_data()
        self._progress.setValue(0)
        self._lbl_stats.setText("")

    # ── Worker callbacks ──────────────────────────────────────────────────────
    def _on_generation_finished(self, dataset):
        self._dataset = dataset
        self._table.populate(dataset)
        self._progress.setValue(100)
        self._controls.set_done(has_data=True)

        n       = len(dataset)
        avg_cfu = sum(r[1] for r in dataset) / n if n else 0
        avg_ibc = sum(r[4] for r in dataset) / n if n else 0
        self._lbl_stats.setText(
            "Samples: {n}   |   Avg CFU: {cfu:,.0f}   |   Avg IBC: {ibc:,.0f}".format(
                n=n, cfu=avg_cfu, ibc=avg_ibc
            )
        )
        noise_tag = "  [noise ON]" if self._controls.noise_enabled else ""
        self._lbl_status.setText(
            "Done — {} rows generated.{}".format(n, noise_tag)
        )

    def _on_generation_error(self, message):
        self._controls.set_done(has_data=False)
        self._lbl_status.setText("Error: " + message)
        QMessageBox.critical(self, "Generation Error", message)

    # ── Clear ─────────────────────────────────────────────────────────────────
    def _on_clear(self):
        self._table.clear_data()
        self._dataset = []
        self._progress.setValue(0)
        self._controls.set_done(has_data=False)
        self._lbl_status.setText("Cleared.")
        self._lbl_stats.setText("")

    # ── Export Excel ──────────────────────────────────────────────────────────
    def _on_export(self):
        if not self._dataset:
            QMessageBox.information(self, "No Data", "Generate a dataset first.")
            return

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export to Excel",
            XLSX_DEFAULT_NAME,
            "Excel Files (*.xlsx)"
        )
        if not path:
            return

        try:
            export_xlsx(path, self._dataset, self._controls.noise_enabled)
            self._lbl_status.setText("Exported \u2192 " + path)
            QMessageBox.information(
                self, "Export Successful",
                "Dataset saved to:\n{}".format(path)
            )
        except Exception as exc:
            QMessageBox.critical(self, "Export Error", str(exc))

    # ── Export CSV (BactoScan FC format) ─────────────────────────────────────
    def _on_export_csv(self):
        try:
            self._do_export_csv()
        except Exception as exc:
            import traceback
            QMessageBox.critical(
                self, "CSV Export Error",
                traceback.format_exc()
            )

    def _do_export_csv(self):
        if not self._dataset:
            QMessageBox.information(self, "No Data", "Generate a dataset first.")
            return

        dlg = ExportSettingsDialog(self._dataset, self)
        result = dlg.exec_()
        if result != QDialog.Accepted:
            return

        settings = dlg.get_settings()

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Export to BactoScan CSV",
            CSV_DEFAULT_NAME,
            "CSV Files (*.CSV *.csv)"
        )
        if not path:
            return

        export_csv(path, self._dataset, settings)
        self._lbl_status.setText("CSV Exported -> " + path)
        QMessageBox.information(
            self, "CSV Export Successful",
            "BactoScan CSV saved to:\n{}".format(path)
        )

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _center_on_screen(self):
        from PyQt5.QtWidgets import QApplication
        geo = QApplication.primaryScreen().availableGeometry()
        self.move(
            (geo.width()  - self.width())  // 2,
            (geo.height() - self.height()) // 2,
        )

    def closeEvent(self, event):
        self._abort_worker()
        event.accept()