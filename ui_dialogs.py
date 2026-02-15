# -*- coding: utf-8 -*-
from datetime import date
from dataclasses import dataclass

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit, QPushButton,
    QMessageBox, QComboBox, QSpinBox, QTextEdit, QDateEdit
)

from i18n import TR

CATEGORIES = ["BUREAUTIQUE", "TECHNIQUE", "B.C.H"]
MAGASINS = [("1", "1"), ("2", "2")]  # stored values


@dataclass
class Session:
    user_id: int
    code: str
    cin: str
    is_admin: int


class CreateAdminDialog(QDialog):
    def __init__(self, db, lang="fr"):
        super().__init__()
        self.db = db
        self.lang = lang
        self.setWindowTitle(TR[self.lang]["create_admin_title"])
        self.setModal(True)

        layout = QVBoxLayout()
        form = QFormLayout()
        self.code = QLineEdit()
        self.cin = QLineEdit()
        form.addRow(TR[self.lang]["admin_code_hint"], self.code)
        form.addRow(TR[self.lang]["cin"], self.cin)
        layout.addLayout(form)

        btns = QHBoxLayout()
        self.btn_create = QPushButton(TR[self.lang]["create_admin_btn"])
        self.btn_cancel = QPushButton(TR[self.lang]["cancel"])
        btns.addWidget(self.btn_create)
        btns.addWidget(self.btn_cancel)
        layout.addLayout(btns)
        self.setLayout(layout)

        self.btn_cancel.clicked.connect(self.reject)
        self.btn_create.clicked.connect(self.on_create)

    def on_create(self):
        code = self.code.text().strip()
        cin = self.cin.text().strip()
        if not code or not cin:
            QMessageBox.warning(self, "!", "Code/CIN obligatoire")
            return
        try:
            self.db.create_admin(code, cin)
            QMessageBox.information(self, "OK", TR[self.lang]["admin_created"])
            self.accept()
        except Exception:
            QMessageBox.warning(self, "!", "Code/CIN déjà utilisé")


class AddProductDialog(QDialog):
    def __init__(self, db, lang="fr"):
        super().__init__()
        self.db = db
        self.lang = lang
        self.setWindowTitle(TR[self.lang]["add_product"])
        self.setModal(True)

        layout = QVBoxLayout()
        form = QFormLayout()

        self.name_fr = QLineEdit()

        self.category = QComboBox()
        for c in CATEGORIES:
            self.category.addItem(c, userData=c)

        self.unit = QComboBox()
        # display labels
        self.unit.addItem(f"{TR[self.lang]['magasin_1']} | 1", userData="1")
        self.unit.addItem(f"{TR[self.lang]['magasin_2']} | 2", userData="2")

        self.init_qty = QSpinBox()
        self.init_qty.setRange(0, 10**9)

        form.addRow(TR[self.lang]["product_name_fr"], self.name_fr)
        form.addRow(TR[self.lang]["category"], self.category)
        form.addRow(TR[self.lang]["unit"], self.unit)
        form.addRow("Quantité initiale | الكمية الابتدائية", self.init_qty)

        layout.addLayout(form)

        btns = QHBoxLayout()
        self.btn_save = QPushButton(TR[self.lang]["save"])
        self.btn_cancel = QPushButton(TR[self.lang]["cancel"])
        btns.addWidget(self.btn_save)
        btns.addWidget(self.btn_cancel)
        layout.addLayout(btns)

        self.setLayout(layout)

        self.btn_cancel.clicked.connect(self.reject)
        self.btn_save.clicked.connect(self.on_save)

    def on_save(self):
        fr = self.name_fr.text().strip()
        if not fr:
            QMessageBox.warning(self, "!", "Nom (FR) obligatoire")
            return
        self.db.add_product(
            fr,
            self.category.currentData(),
            self.unit.currentData(),
            self.init_qty.value()
        )
        QMessageBox.information(self, "OK", TR[self.lang]["saved"])
        self.accept()


class EditProductDialog(QDialog):
    def __init__(self, db, pid: int, lang="fr"):
        super().__init__()
        self.db = db
        self.pid = pid
        self.lang = lang
        self.setWindowTitle(TR[self.lang]["edit_product"])
        self.setModal(True)

        p = self.db.get_product(pid)
        if not p:
            QMessageBox.warning(self, "!", "Produit introuvable")
            self.reject()
            return

        _pid, name_fr, cat, unit, curq = p

        layout = QVBoxLayout()
        form = QFormLayout()

        self.name_fr = QLineEdit(name_fr or "")

        self.category = QComboBox()
        for c in CATEGORIES:
            self.category.addItem(c, userData=c)
        if (cat or "").strip() in CATEGORIES:
            self.category.setCurrentIndex(CATEGORIES.index((cat or "").strip()))
        else:
            self.category.setCurrentIndex(0)

        self.unit = QComboBox()
        self.unit.addItem(f"{TR[self.lang]['magasin_1']} | 1", userData="1")
        self.unit.addItem(f"{TR[self.lang]['magasin_2']} | 2", userData="2")
        u = str(unit or "").strip()
        self.unit.setCurrentIndex(0 if u == "1" else 1 if u == "2" else 0)

        self.qty = QSpinBox()
        self.qty.setRange(0, 10**9)
        self.qty.setValue(int(curq))

        form.addRow(TR[self.lang]["product_name_fr"], self.name_fr)
        form.addRow(TR[self.lang]["category"], self.category)
        form.addRow(TR[self.lang]["unit"], self.unit)
        form.addRow(TR[self.lang]["qty_current"], self.qty)
        layout.addLayout(form)

        btns = QHBoxLayout()
        self.btn_save = QPushButton(TR[self.lang]["save"])
        self.btn_cancel = QPushButton(TR[self.lang]["cancel"])
        btns.addWidget(self.btn_save)
        btns.addWidget(self.btn_cancel)
        layout.addLayout(btns)

        self.setLayout(layout)
        self.btn_cancel.clicked.connect(self.reject)
        self.btn_save.clicked.connect(self.on_save)

    def on_save(self):
        fr = self.name_fr.text().strip()
        if not fr:
            QMessageBox.warning(self, "!", "Nom (FR) obligatoire")
            return

        self.db.update_product(
            self.pid,
            fr,
            self.category.currentData(),
            self.unit.currentData(),
            self.qty.value()
        )
        QMessageBox.information(self, "OK", TR[self.lang]["updated"])
        self.accept()


class MovementDialog(QDialog):
    def __init__(self, db, user_id: int, lang="fr", mtype="IN"):
        super().__init__()
        self.db = db
        self.user_id = user_id
        self.lang = lang
        self.mtype = mtype

        self.setWindowTitle(TR[self.lang]["movement_in"] if mtype == "IN" else TR[self.lang]["movement_out"])
        self.setModal(True)

        layout = QVBoxLayout()
        form = QFormLayout()

        self.product_combo = QComboBox()
        self.products = self.db.list_products()
        for p in self.products:
            pid, name_fr, cat, unit, curq = p
            self.product_combo.addItem(name_fr, userData=pid)

        self.qty = QSpinBox()
        self.qty.setRange(1, 10**9)

        self.mdate = QDateEdit()
        self.mdate.setCalendarPopup(True)
        self.mdate.setDate(QDate.currentDate())

        self.note = QTextEdit()
        self.note.setFixedHeight(70)

        form.addRow(TR[self.lang]["select_product"], self.product_combo)
        form.addRow(TR[self.lang]["qty"], self.qty)
        form.addRow(TR[self.lang]["date"], self.mdate)
        form.addRow(TR[self.lang]["note"], self.note)
        layout.addLayout(form)

        btns = QHBoxLayout()
        self.btn_save = QPushButton(TR[self.lang]["save"])
        self.btn_cancel = QPushButton(TR[self.lang]["cancel"])
        btns.addWidget(self.btn_save)
        btns.addWidget(self.btn_cancel)
        layout.addLayout(btns)

        self.setLayout(layout)
        self.btn_cancel.clicked.connect(self.reject)
        self.btn_save.clicked.connect(self.on_save)

    def on_save(self):
        if self.product_combo.count() == 0:
            QMessageBox.warning(self, "!", TR[self.lang]["no_products"])
            return
        pid = self.product_combo.currentData()
        qty = self.qty.value()
        mdate = self.mdate.date().toString("yyyy-MM-dd")
        note = self.note.toPlainText()

        ok, err = self.db.add_movement(pid, self.user_id, self.mtype, qty, mdate, note)
        if not ok and err == "NOT_ENOUGH":
            QMessageBox.warning(self, "!", TR[self.lang]["not_enough"])
            return

        QMessageBox.information(self, "OK", TR[self.lang]["saved"])
        self.accept()
