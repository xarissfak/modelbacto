# -*- coding: utf-8 -*-
"""
worker.py
─────────
QThread-based background worker για τη δημιουργία του dataset.
Δεν ξέρει τίποτα για το GUI — επικοινωνεί μόνο μέσω signals.

Signals emitted
───────────────
  progress(int)      0–100
  finished(list)     list of rows  [[sample, cfu, log_cfu, log_ibc, ibc], ...]
  error(str)         error message
"""

import math
import random

from PyQt5.QtCore import QThread, pyqtSignal

from config import (
    MODEL_A, MODEL_B,
    CFU_MIN, CFU_MAX,
    NOISE_PCT,
)


class GeneratorWorker(QThread):

    progress = pyqtSignal(int)    # 0-100
    finished = pyqtSignal(list)   # complete dataset
    error    = pyqtSignal(str)

    def __init__(self, n_samples, add_noise, parent=None):
        super().__init__(parent)
        self.n_samples = n_samples
        self.add_noise = add_noise
        self._abort    = False

    # ── Public API ────────────────────────────────────────────────────────────
    def abort(self):
        """Signal the worker to stop at the next iteration."""
        self._abort = True

    # ── Thread entry point ────────────────────────────────────────────────────
    def run(self):
        try:
            results = []
            n = self.n_samples

            for i in range(n):
                if self._abort:
                    return

                row = self._compute_row(i + 1)
                results.append(row)
                self.progress.emit(int(((i + 1) / n) * 100))

            self.finished.emit(results)

        except Exception as exc:
            self.error.emit(str(exc))

    # ── Pipeline ──────────────────────────────────────────────────────────────
    def _compute_row(self, sample_number):
        """
        Execute the full CFU → IBC regression pipeline for one sample.

        Returns
        -------
        [sample_number, cfu, log_cfu, pred_log_ibc, pred_ibc]
        """
        cfu         = random.randint(CFU_MIN, CFU_MAX)
        log_cfu     = math.log10(cfu)
        pred_log_ibc = MODEL_A * log_cfu + MODEL_B
        pred_ibc_raw = 10 ** pred_log_ibc

        if self.add_noise:
            noise        = 1.0 + random.uniform(-NOISE_PCT, NOISE_PCT)
            pred_ibc_raw = pred_ibc_raw * noise

        pred_ibc = max(1, round(pred_ibc_raw))

        return [
            sample_number,
            cfu,
            round(log_cfu,      6),
            round(pred_log_ibc, 6),
            pred_ibc,
        ]
