# -*- coding: utf-8 -*-
"""
config.py
─────────
Κεντρικές σταθερές, παράμετροι μοντέλου και ρυθμίσεις εφαρμογής.
Αλλάζεις εδώ — αλλάζει παντού.
"""

# ── Application ───────────────────────────────────────────────────────────────
APP_NAME    = "BactoScan CFU/IBC Simulator"
APP_VERSION = "1.0.0"
WINDOW_W    = 960
WINDOW_H    = 680

# ── Regression model: log10(IBC) = A * log10(CFU) + B ────────────────────────
MODEL_A = 1.12842656
MODEL_B = 0.515855527

# ── CFU generation range ─────────────────────────────────────────────────────
CFU_MIN = 15
CFU_MAX = 135

# ── Biological noise ─────────────────────────────────────────────────────────
NOISE_PCT = 0.05      # ±5 %

# ── Sample limits ─────────────────────────────────────────────────────────────
SAMPLES_MIN = 1
SAMPLES_MAX = 1_000

# ── Table column definitions ─────────────────────────────────────────────────
# (index, header label, default width px, alignment)
TABLE_COLUMNS = [
    (0, "Sample",                   70,  "center"),
    (1, "CFU",                      90,  "center"),
    (2, "log\u2081\u2080(CFU)",    120,  "center"),
    (3, "Predicted log\u2081\u2080(IBC)", 190, "center"),
    (4, "Predicted IBC",           130,  "center"),
]

# ── IBC colour thresholds (for table cell colouring) ─────────────────────────
IBC_LOW_COLOUR  = "#a5d6a7"   # green   — IBC < LOW_THRESHOLD
IBC_MID_COLOUR  = "#fff176"   # yellow  — IBC < HIGH_THRESHOLD
IBC_HIGH_COLOUR = "#ef9a9a"   # red     — IBC >= HIGH_THRESHOLD
IBC_LOW_THRESHOLD  = 50_000
IBC_HIGH_THRESHOLD = 200_000

# ── CSV export — BactoScan FC format ─────────────────────────────────────────
CSV_DEFAULT_NAME        = "BactoScan_Dataset.CSV"
CSV_DELIMITER           = ";"
CSV_EMPTY_COLS          = 10       # number of extra semicolons in blank/header lines

# Default job settings (overridden by ExportSettingsDialog)
CSV_DEFAULT_JOB_NAME    = "Simulation"
CSV_DEFAULT_JOB_TYPE    = "NORMAL"          # "NORMAL" | "BLANK"
CSV_DEFAULT_START_INW   = 1                 # starting #inWS counter
CSV_DEFAULT_START_TIME  = "08:00:00"        # HH:MM:SS
CSV_DEFAULT_INTERVAL_S  = 72               # seconds between measurements
CSV_DEFAULT_DATE_FMT    = "%d/%m/%Y"       # as it appears in the real file

# Simulation extras
CSV_DEFAULT_NOBOTTLE      = False
CSV_DEFAULT_NOBOTTLE_FREQ = 5              # insert NOBOTTLE every N samples
CSV_DEFAULT_EMPTY_ENTRY   = False          # "Low Volume" EMPTY rows
CSV_DEFAULT_DISCARDED     = False          # **** discarded measurement rows
CSV_DEFAULT_INCLUDE_MEAN  = True           # MEAN row at end (BLANK jobs only)

# ── Excel export ──────────────────────────────────────────────────────────────
XLSX_DEFAULT_NAME   = "BactoScan_Dataset.xlsx"
XLSX_SHEET_TITLE    = "BactoScan Dataset"
XLSX_HEADER_COLOR   = "1565C0"
XLSX_META_BG_COLOR  = "0D1117"
XLSX_META_FG_COLOR  = "4FC3F7"
XLSX_BODY_COLOR_ODD  = "1E2128"
XLSX_BODY_COLOR_EVEN = "22262E"
XLSX_BODY_FG_COLOR   = "CFD8DC"
XLSX_GRID_COLOR      = "2D3240"
XLSX_COL_WIDTHS      = [10, 12, 16, 24, 16]   # one per column