# -*- coding: utf-8 -*-
"""
csv_exporter.py
───────────────
Παράγει CSV αρχείο στη δομή BactoScan FC:

  Job name: <name>;;;;;;;;;;
  Collection date: <dd/mm/yy>;;;;;;;;;;
  Job type: <NORMAL|BLANK>;;;;;;;;;;
  ;;;;;;;;;;
  #inWS;#inJob;#Sub;IBC;CFU;Date;Time;Remark;Remark;Type;SubType
  ;;;;;;;;;;
  <inWS>;<inJob>;<sub>;<IBC>;<CFU>;<date>;<time>;;;<type>;VALUE
  ...
  [optional: NOBOTTLE / EMPTY / DISCARDED rows]
  [optional: MEAN row for BLANK jobs]
  ;;;;;;;;;;

Public API
──────────
  export_csv(path, dataset, settings) -> None
    settings: dict από ExportSettingsDialog.get_settings()

  preview_rows(dataset, settings) -> list[str]
    Επιστρέφει τις γραμμές ως list (χωρίς I/O) — χρήσιμο για preview.

Καμία εξάρτηση από PyQt5.
"""

import os
import random
import datetime

from config import (
    CSV_DELIMITER,
    CSV_EMPTY_COLS,
    CSV_DEFAULT_DATE_FMT,
)

# ── internal constants ────────────────────────────────────────────────────────
_SEP       = CSV_DELIMITER
_BLANK_ROW = _SEP * CSV_EMPTY_COLS          # ";;;;;;;;;;;"
_COLUMNS   = "#inWS;#inJob;#Sub;IBC;CFU;Date;Time;Remark;Remark;Type;SubType"


# ─────────────────────────────────────────────────────────────────────────────
# Public
# ─────────────────────────────────────────────────────────────────────────────

def export_csv(path, dataset, settings):
    """
    Write BactoScan-format CSV to *path*.

    Parameters
    ----------
    path     : str
    dataset  : list of [sample, cfu, log_cfu, log_ibc, ibc]
    settings : dict — see ExportSettingsDialog.get_settings()
    """
    lines = preview_rows(dataset, settings)
    # BactoScan uses Windows line endings
    with open(path, "w", newline="\r\n", encoding="utf-8") as fh:
        for line in lines:
            fh.write(line + "\n")


def preview_rows(dataset, settings):
    """
    Return all CSV lines as a list of strings (no I/O).
    Used by the preview panel in the settings dialog.
    """
    builder = _CsvBuilder(dataset, settings)
    return builder.build()


# ─────────────────────────────────────────────────────────────────────────────
# Internal builder
# ─────────────────────────────────────────────────────────────────────────────

class _CsvBuilder:

    def __init__(self, dataset, settings):
        self._ds  = dataset
        self._cfg = settings

        # ── resolve settings with safe fallbacks ──────────────────────────
        self._job_name   = settings.get("job_name",   "Simulation")
        self._job_type   = settings.get("job_type",   "NORMAL").upper()
        self._start_inws = int(settings.get("start_inws", 1))
        self._date_str   = settings.get("collection_date", "")   # dd/mm/yyyy
        self._meas_date  = settings.get("measurement_date", "")  # same format
        self._start_time = settings.get("start_time",  "08:00:00")
        self._interval   = int(settings.get("interval_s", 72))

        self._nobottle      = bool(settings.get("nobottle",      False))
        self._nobottle_freq = max(1, int(settings.get("nobottle_freq", 5)))
        self._empty_entry   = bool(settings.get("empty_entry",   False))
        self._discarded     = bool(settings.get("discarded",     False))
        self._include_mean  = bool(settings.get("include_mean",  True))

        # Parse start time
        try:
            h, m, s = [int(x) for x in self._start_time.split(":")]
        except Exception:
            h, m, s = 8, 0, 0
        self._time_cursor = datetime.timedelta(hours=h, minutes=m, seconds=s)

    # ── Build ─────────────────────────────────────────────────────────────────

    def build(self):
        rows = []
        rows += self._header_block()
        rows += self._data_block()
        rows.append(_BLANK_ROW)
        return rows

    # ── Header block ──────────────────────────────────────────────────────────

    def _header_block(self):
        # Collection date shown as dd/mm/yy (two-digit year) in original
        col_date = self._short_date(self._date_str)
        return [
            "Job name: {}{}".format(self._job_name, _SEP * CSV_EMPTY_COLS),
            "Collection date: {}{}".format(col_date, _SEP * CSV_EMPTY_COLS),
            "Job type: {}{}".format(self._job_type, _SEP * CSV_EMPTY_COLS),
            _BLANK_ROW,
            _COLUMNS,
            _BLANK_ROW,
        ]

    # ── Data block ────────────────────────────────────────────────────────────

    def _data_block(self):
        rows      = []
        inws      = self._start_inws
        in_job    = 0
        ibc_vals  = []   # for MEAN calculation

        for idx, row_data in enumerate(self._ds):
            _sample, cfu, _logcfu, _logIBC, ibc = row_data

            # ── optional NOBOTTLE before this measurement ──
            if self._nobottle and (idx > 0) and (idx % self._nobottle_freq == 0):
                rows.append(self._nobottle_row(inws))
                inws += 1
                self._tick()

            # ── optional DISCARDED ──
            if self._discarded and idx > 0 and (idx % (self._nobottle_freq * 3) == 0):
                rows.append(self._discarded_row(inws, in_job + 1))
                inws += 1
                self._tick()

            # ── normal VALUE row ──
            in_job += 1
            t_str = self._current_time_str()
            d_str = self._meas_date or self._date_str

            rows.append(self._value_row(
                inws, in_job, sub=1,
                ibc=ibc, cfu=cfu,
                date=d_str, time=t_str,
                job_type=self._job_type,
            ))
            ibc_vals.append(ibc)
            inws += 1
            self._tick()

            # ── optional Low Volume / EMPTY ──
            if self._empty_entry and (idx + 1) % (self._nobottle_freq * 2) == 0:
                rows.append(self._empty_row(inws, in_job + 1, d_str, self._current_time_str()))
                inws += 1
                self._tick()

        # ── MEAN row (BLANK jobs) ─────────────────────────────────────────────
        if self._job_type == "BLANK" and self._include_mean and ibc_vals:
            mean_ibc = int(round(sum(ibc_vals) / len(ibc_vals)))
            rows.append(self._mean_row(mean_ibc, len(ibc_vals), self._meas_date or self._date_str))

        return rows

    # ── Row factories ─────────────────────────────────────────────────────────

    @staticmethod
    def _value_row(inws, in_job, sub, ibc, cfu, date, time, job_type):
        # #inWS;#inJob;#Sub;IBC;CFU;Date;Time;Remark;Remark;Type;SubType
        return _SEP.join([
            str(inws), str(in_job), str(sub),
            str(ibc), str(cfu),
            date, time,
            "", "",
            job_type, "VALUE",
        ])

    @staticmethod
    def _nobottle_row(inws):
        return _SEP.join([
            str(inws), "", "", "", "",
            "", "",              # date/time left blank — filled below
            "", "No bottle",
            "NOBOTTLE", "VALUE",
        ])

    @staticmethod
    def _discarded_row(inws, in_job):
        return _SEP.join([
            str(inws), str(in_job), "1",
            "*****", "*****",
            "", "",
            "", "The BactoScan FC has discarded the measurement",
            "NORMAL", "VALUE",
        ])

    @staticmethod
    def _empty_row(inws, in_job, date, time):
        return _SEP.join([
            str(inws), str(in_job), "1",
            "", "",
            date, time,
            "", "Low Volume",
            "NORMAL", "EMPTY",
        ])

    @staticmethod
    def _mean_row(mean_ibc, n_samples, date):
        remark = "{} subsample(s) included in calculation".format(n_samples)
        return _SEP.join([
            "", "", "",
            str(mean_ibc), "8",
            date, "",
            "", remark,
            "BLANK", "MEAN",
        ])

    # ── Time helpers ──────────────────────────────────────────────────────────

    def _current_time_str(self):
        total_s = int(self._time_cursor.total_seconds())
        h = total_s // 3600
        m = (total_s % 3600) // 60
        s = total_s % 60
        return "{:02d}:{:02d}:{:02d}".format(h, m, s)

    def _tick(self):
        self._time_cursor += datetime.timedelta(seconds=self._interval)

    # ── Date helpers ──────────────────────────────────────────────────────────

    @staticmethod
    def _short_date(date_str):
        """Convert dd/mm/yyyy → dd/mm/yy (two-digit year, as in original)."""
        try:
            parts = date_str.split("/")
            if len(parts) == 3 and len(parts[2]) == 4:
                return "{}/{}/{}".format(parts[0], parts[1], parts[2][2:])
        except Exception:
            pass
        return date_str
