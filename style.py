# -*- coding: utf-8 -*-

def apply_modern_style(app):
    qss = """
    QWidget { font-family: Segoe UI; font-size: 11pt; }
    QMainWindow { background: #f6f7fb; }
    QLabel { color: #111827; }

    QLineEdit, QTextEdit, QComboBox, QDateEdit, QSpinBox {
        background: white;
        border: 1px solid #d1d5db;
        border-radius: 10px;
        padding: 8px;
    }
    QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QDateEdit:focus, QSpinBox:focus {
        border: 1px solid #2563eb;
    }

    QPushButton {
        background: #2563eb;
        color: white;
        border: none;
        border-radius: 12px;
        padding: 10px 14px;
        font-weight: 600;
    }
    QPushButton:hover { background: #1d4ed8; }
    QPushButton:pressed { background: #1e40af; }

    QPushButton#secondary { background: #111827; }
    QPushButton#secondary:hover { background: #0b1220; }

    QPushButton#ghost {
        background: transparent;
        color: #111827;
        border: 1px solid #d1d5db;
    }
    QPushButton#ghost:hover {
        background: #eef2ff;
        border: 1px solid #c7d2fe;
    }

    QPushButton#danger {
        background: #dc2626;
        color: white;
        border: none;
        border-radius: 12px;
        padding: 10px 14px;
        font-weight: 700;
    }
    QPushButton#danger:hover { background: #b91c1c; }
    QPushButton#danger:pressed { background: #991b1b; }

    QTabWidget::pane {
        border: 0px;
        background: white;
        border-radius: 14px;
        padding: 8px;
    }
    QTabBar::tab {
        background: #e5e7eb;
        color: #111827;
        padding: 10px 14px;
        border-top-left-radius: 12px;
        border-top-right-radius: 12px;
        margin-right: 6px;
        font-weight: 600;
    }
    QTabBar::tab:selected { background: white; }

    QHeaderView::section {
        background: #111827;
        color: white;
        padding: 8px;
        border: none;
        font-weight: 700;
    }
    QTableWidget {
        background: white;
        border: 1px solid #e5e7eb;
        border-radius: 14px;
        gridline-color: #e5e7eb;
        selection-background-color: #dbeafe;
    }
    QTableWidget::item { padding: 6px; }
    """
    app.setStyleSheet(qss)
