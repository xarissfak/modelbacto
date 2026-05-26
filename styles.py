# -*- coding: utf-8 -*-
"""
styles.py
─────────
Dark theme: QSS stylesheet + Fusion QPalette.
Imported once by main.py — applied to the whole QApplication.
"""

from PyQt5.QtGui import QColor, QPalette

# ── QSS ───────────────────────────────────────────────────────────────────────
DARK_QSS = """
QMainWindow, QWidget {
    background-color: #1a1d23;
    color: #e8eaf0;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
}

/* ── Labels ── */
QLabel#titleLabel {
    font-size: 20px;
    font-weight: bold;
    color: #4fc3f7;
    padding: 6px 0px;
}
QLabel#subtitleLabel {
    font-size: 11px;
    color: #78909c;
    padding: 0px 0px 8px 0px;
}
QLabel#sectionLabel {
    font-size: 12px;
    font-weight: bold;
    color: #90caf9;
    padding: 4px 0px 2px 0px;
}
QLabel {
    color: #cfd8dc;
}
QLabel#statusLabel {
    color: #78909c;
    font-size: 11px;
    padding: 2px 0px;
}
QLabel#statsLabel {
    color: #4fc3f7;
    font-size: 12px;
    font-weight: bold;
    padding: 2px 6px;
}

/* ── Input ── */
QLineEdit {
    background-color: #252830;
    border: 1px solid #37474f;
    border-radius: 5px;
    padding: 6px 10px;
    color: #e8eaf0;
    selection-background-color: #1565c0;
    font-size: 13px;
}
QLineEdit:focus  { border: 1px solid #4fc3f7; background-color: #2a2e38; }
QLineEdit:hover  { border: 1px solid #546e7a; }

/* ── Buttons ── */
QPushButton#generateBtn {
    background-color: #1565c0;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 9px 22px;
    font-size: 13px;
    font-weight: bold;
    min-width: 120px;
}
QPushButton#generateBtn:hover    { background-color: #1976d2; }
QPushButton#generateBtn:pressed  { background-color: #0d47a1; }
QPushButton#generateBtn:disabled { background-color: #263238; color: #546e7a; }

QPushButton#exportBtn {
    background-color: #2e7d32;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 9px 22px;
    font-size: 13px;
    font-weight: bold;
    min-width: 120px;
}
QPushButton#exportBtn:hover    { background-color: #388e3c; }
QPushButton#exportBtn:pressed  { background-color: #1b5e20; }
QPushButton#exportBtn:disabled {
    background-color: #1a1d23;
    color: #37474f;
    border: 1px solid #263238;
}

QPushButton#clearBtn {
    background-color: #37474f;
    color: #cfd8dc;
    border: none;
    border-radius: 6px;
    padding: 9px 18px;
    font-size: 13px;
    min-width: 80px;
}
QPushButton#clearBtn:hover    { background-color: #455a64; }
QPushButton#clearBtn:pressed  { background-color: #263238; }
QPushButton#clearBtn:disabled { background-color: #1a1d23; color: #37474f; }

/* ── Checkbox ── */
QCheckBox {
    color: #b0bec5;
    spacing: 8px;
    font-size: 13px;
    padding: 4px 0px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #546e7a;
    border-radius: 3px;
    background-color: #252830;
}
QCheckBox::indicator:checked { background-color: #1565c0; border: 1px solid #1976d2; }
QCheckBox::indicator:hover   { border: 1px solid #78909c; }

/* ── Progress bar ── */
QProgressBar {
    background-color: #252830;
    border: 1px solid #37474f;
    border-radius: 5px;
    text-align: center;
    color: #90caf9;
    font-size: 11px;
    height: 18px;
}
QProgressBar::chunk {
    background-color: qlineargradient(
        x1:0, y1:0, x2:1, y2:0,
        stop:0 #1565c0, stop:1 #4fc3f7
    );
    border-radius: 4px;
}

/* ── Table ── */
QTableWidget {
    background-color: #1e2128;
    alternate-background-color: #22262e;
    gridline-color: #2d3240;
    border: 1px solid #2d3240;
    border-radius: 4px;
    selection-background-color: #1565c0;
    selection-color: #ffffff;
    font-size: 12px;
}
QTableWidget::item {
    padding: 5px 8px;
    border: none;
    color: #cfd8dc;
}
QTableWidget::item:selected { background-color: #1565c0; color: #ffffff; }

QHeaderView::section {
    background-color: #252830;
    color: #90caf9;
    padding: 7px 8px;
    border: none;
    border-right: 1px solid #2d3240;
    border-bottom: 1px solid #2d3240;
    font-weight: bold;
    font-size: 12px;
}

/* ── Scrollbars ── */
QScrollBar:vertical {
    background: #1a1d23; width: 10px; margin: 0px;
}
QScrollBar::handle:vertical {
    background: #37474f; border-radius: 5px; min-height: 20px;
}
QScrollBar::handle:vertical:hover { background: #546e7a; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }

QScrollBar:horizontal {
    background: #1a1d23; height: 10px;
}
QScrollBar::handle:horizontal {
    background: #37474f; border-radius: 5px; min-width: 20px;
}
QScrollBar::handle:horizontal:hover { background: #546e7a; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0px; }

/* ── Frames ── */
QFrame#separatorLine {
    background-color: #2d3240;
    max-height: 1px;
    border: none;
}
QFrame#cardFrame {
    background-color: #1e2128;
    border: 1px solid #2d3240;
    border-radius: 8px;
    padding: 4px;
}

QPushButton#exportCsvBtn {
    background-color: #6a1b9a;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 9px 22px;
    font-size: 13px;
    font-weight: bold;
    min-width: 120px;
}
QPushButton#exportCsvBtn:hover    { background-color: #7b1fa2; }
QPushButton#exportCsvBtn:pressed  { background-color: #4a148c; }
QPushButton#exportCsvBtn:disabled {
    background-color: #1a1d23;
    color: #37474f;
    border: 1px solid #263238;
}

/* ── MessageBox ── */
QMessageBox               { background-color: #1a1d23; color: #e8eaf0; }
QMessageBox QLabel        { color: #e8eaf0; }
QMessageBox QPushButton {
    background-color: #1565c0; color: #ffffff;
    border: none; border-radius: 5px;
    padding: 6px 18px; min-width: 70px;
}
QMessageBox QPushButton:hover { background-color: #1976d2; }
"""


def build_dark_palette():
    """Return a dark QPalette for the Fusion style engine."""
    p = QPalette()
    p.setColor(QPalette.Window,          QColor(26, 29, 35))
    p.setColor(QPalette.WindowText,      QColor(232, 234, 240))
    p.setColor(QPalette.Base,            QColor(30, 33, 40))
    p.setColor(QPalette.AlternateBase,   QColor(34, 38, 46))
    p.setColor(QPalette.ToolTipBase,     QColor(50, 55, 70))
    p.setColor(QPalette.ToolTipText,     QColor(232, 234, 240))
    p.setColor(QPalette.Text,            QColor(207, 216, 220))
    p.setColor(QPalette.Button,          QColor(37, 40, 48))
    p.setColor(QPalette.ButtonText,      QColor(232, 234, 240))
    p.setColor(QPalette.BrightText,      QColor(255, 255, 255))
    p.setColor(QPalette.Link,            QColor(79, 195, 247))
    p.setColor(QPalette.Highlight,       QColor(21, 101, 192))
    p.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
    return p