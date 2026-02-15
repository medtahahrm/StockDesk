# -*- coding: utf-8 -*-
import os
import sys
from dataclasses import dataclass

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QFormLayout
)

from db import DB, DB_FILE
from i18n import TR
from style import apply_modern_style
from ui_dialogs import CreateAdminDialog, Session
from ui_main import MainWindow


def resource_path(relative_path: str) -> str:
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)

ICON_FILE = resource_path(os.path.join("resources", "logo.ico"))


class LoginWindow(QMainWindow):
    def __init__(self, db: DB):
        super().__init__()
        self.db = db
        self.lang = "fr"

        self.setWindowTitle(TR[self.lang]["app_title"])
        self.resize(520, 280)

        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout()
        root.setLayout(layout)

        # Top
        top = QHBoxLayout()
        self.lbl_title = QLabel(TR[self.lang]["login_title"])
        f = QFont()
        f.setPointSize(14)
        self.lbl_title.setFont(f)
        top.addWidget(self.lbl_title)

        top.addStretch(1)
        self.btn_lang = QPushButton(TR[self.lang]["ar"])
        self.btn_lang.setObjectName("ghost")
        top.addWidget(self.btn_lang)
        layout.addLayout(top)

        form = QFormLayout()
        self.in_code = QLineEdit()
        self.in_cin = QLineEdit()
        form.addRow(TR[self.lang]["code"], self.in_code)
        form.addRow(TR[self.lang]["cin"], self.in_cin)
        layout.addLayout(form)

        btns = QHBoxLayout()
        self.btn_login = QPushButton(TR[self.lang]["login"])
        self.btn_login.setObjectName("secondary")
        btns.addWidget(self.btn_login)
        layout.addLayout(btns)

        self.btn_lang.clicked.connect(self.toggle_lang)
        self.btn_login.clicked.connect(self.on_login)

        # first time admin
        if not self.db.has_users():
            dlg = CreateAdminDialog(self.db, self.lang)
            dlg.exec()

    def toggle_lang(self):
        self.lang = "ar" if self.lang == "fr" else "fr"
        self.setLayoutDirection(Qt.RightToLeft if self.lang == "ar" else Qt.LeftToRight)

        self.setWindowTitle(TR[self.lang]["app_title"])
        self.lbl_title.setText(TR[self.lang]["login_title"])
        self.btn_lang.setText(TR[self.lang]["ar"] if self.lang == "fr" else TR[self.lang]["fr"])
        self.btn_login.setText(TR[self.lang]["login"])

    def on_login(self):
        code = self.in_code.text().strip()
        cin = self.in_cin.text().strip()
        row = self.db.login(code, cin)
        if not row:
            QMessageBox.warning(self, "!", TR[self.lang]["wrong_login"])
            return

        user_id, ucode, ucin, is_admin = row
        session = Session(user_id=user_id, code=ucode, cin=ucin, is_admin=is_admin)

        self.main = MainWindow(self.db, session, lang=self.lang)
        self.main.setLayoutDirection(Qt.RightToLeft if self.lang == "ar" else Qt.LeftToRight)
        self.main.show()
        self.close()


def main():
    app = QApplication([])
    apply_modern_style(app)

    # icon
    try:
        if os.path.exists(ICON_FILE):
            app.setWindowIcon(QIcon(ICON_FILE))
    except Exception:
        pass

    db = DB(DB_FILE)
    w = LoginWindow(db)
    w.show()
    app.exec()


if __name__ == "__main__":
    main()
