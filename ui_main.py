# -*- coding: utf-8 -*-
from datetime import date
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView, QTabWidget, QComboBox
)

from i18n import TR
from ui_dialogs import AddProductDialog, EditProductDialog, MovementDialog
from reports import export_excel, export_pdf, get_report_folder


class MainWindow(QMainWindow):
    def __init__(self, db, session, lang="fr"):
        super().__init__()
        self.db = db
        self.session = session
        self.lang = lang

        self.setWindowTitle(TR[self.lang]["app_title"])
        self.resize(980, 620)

        root = QWidget()
        self.setCentralWidget(root)
        main = QVBoxLayout()
        root.setLayout(main)

        # Top bar
        top = QHBoxLayout()
        self.lbl_user = QLabel(f"{TR[self.lang]['code']}: {session.code} | {TR[self.lang]['cin']}: {session.cin} | Admin: {('Oui' if session.is_admin else 'Non')}")
        top.addWidget(self.lbl_user)
        top.addStretch(1)

        self.btn_lang = QPushButton(TR[self.lang]["ar"] if self.lang == "fr" else TR[self.lang]["fr"])
        self.btn_refresh = QPushButton(TR[self.lang]["refresh"])
        self.btn_logout = QPushButton(TR[self.lang]["logout"])

        self.btn_lang.setObjectName("ghost")
        self.btn_refresh.setObjectName("ghost")
        self.btn_logout.setObjectName("secondary")

        top.addWidget(self.btn_lang)
        top.addWidget(self.btn_refresh)
        top.addWidget(self.btn_logout)
        main.addLayout(top)

        # Tabs
        self.tabs = QTabWidget()
        main.addWidget(self.tabs)

        # --- Produits
        tab_prod = QWidget()
        prod_layout = QVBoxLayout()
        tab_prod.setLayout(prod_layout)

        btns = QHBoxLayout()
        self.btn_edit_product = QPushButton(self.tr("edit_product"))
        self.btn_edit_product.setObjectName("ghost")
        self.btn_add_product = QPushButton(self.tr("add_product"))
        self.btn_in = QPushButton(self.tr("movement_in"))
        self.btn_out = QPushButton(self.tr("movement_out"))
        self.btn_delete_product = QPushButton(self.tr("delete_product"))
        self.btn_delete_product.setObjectName("danger")

        btns.addWidget(self.btn_edit_product)
        btns.addWidget(self.btn_add_product)
        btns.addWidget(self.btn_in)
        btns.addWidget(self.btn_out)
        btns.addWidget(self.btn_delete_product)
        btns.addStretch(1)
        prod_layout.addLayout(btns)

        # Search
        search_row = QHBoxLayout()
        self.in_search = QLineEdit()
        self.in_search.setPlaceholderText(self.tr("search"))
        self.in_search.setObjectName("ghost")
        search_row.addWidget(self.in_search)
        prod_layout.addLayout(search_row)

        # Filtre magasin
        mag_row = QHBoxLayout()
        self.cmb_magasin = QComboBox()
        self.cmb_magasin.addItem(f"{self.tr('all')}", userData="")
        self.cmb_magasin.addItem(f"{self.tr('magasin_1')} | 1", userData="1")
        self.cmb_magasin.addItem(f"{self.tr('magasin_2')} | 2", userData="2")
        mag_row.addWidget(self.cmb_magasin)
        mag_row.addStretch(1)
        prod_layout.addLayout(mag_row)

        # Table produits (Sans ID visible) + PID hidden
        self.table_products = QTableWidget(0, 6)
        self.table_products.setHorizontalHeaderLabels([
            self.tr("product_name_fr"),
            self.tr("category"),
            self.tr("unit"),
            self.tr("qty_current"),
            self.tr("status"),
            "",  # PID hidden
        ])
        self.table_products.setColumnHidden(5, True)

        hdr = self.table_products.horizontalHeader()
        hdr.setSectionResizeMode(QHeaderView.Interactive)
        hdr.setSectionResizeMode(0, QHeaderView.Stretch)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.table_products.setWordWrap(False)

        prod_layout.addWidget(self.table_products)

        # --- Historique
        tab_hist = QWidget()
        hist_layout = QVBoxLayout()
        tab_hist.setLayout(hist_layout)

        hist_top = QHBoxLayout()
        self.btn_clear_history = QPushButton(self.tr("clear_history"))
        self.btn_clear_history.setObjectName("danger")
        hist_top.addWidget(self.btn_clear_history)
        hist_top.addStretch(1)
        hist_layout.addLayout(hist_top)

        self.table_hist = QTableWidget(0, 7)
        self.table_hist.setHorizontalHeaderLabels([
            "ID",
            self.tr("date"),
            self.tr("type"),
            self.tr("qty"),
            self.tr("note"),
            self.tr("product_name_fr"),
            self.tr("user"),
        ])
        self.table_hist.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        hist_layout.addWidget(self.table_hist)

        # --- Rapports
        tab_rep = QWidget()
        rep_layout = QVBoxLayout()
        tab_rep.setLayout(rep_layout)

        rep_form = QHBoxLayout()
        self.month = QComboBox()
        for m in range(1, 13):
            self.month.addItem(str(m), userData=m)

        self.year = QComboBox()
        y_now = date.today().year
        for y in range(y_now - 5, y_now + 1):
            self.year.addItem(str(y), userData=y)
        self.year.setCurrentText(str(y_now))
        self.month.setCurrentText(str(date.today().month))

        rep_form.addWidget(QLabel(self.tr("report_month")))
        rep_form.addWidget(self.month)
        rep_form.addWidget(QLabel(self.tr("report_year")))
        rep_form.addWidget(self.year)

        self.btn_xlsx = QPushButton(self.tr("export_excel"))
        self.btn_pdf = QPushButton(self.tr("export_pdf"))
        rep_form.addStretch(1)
        rep_form.addWidget(self.btn_xlsx)
        rep_form.addWidget(self.btn_pdf)
        rep_layout.addLayout(rep_form)

        self.lbl_rep_hint = QLabel("Rapport = Historique du mois choisi (IN/OUT) | التقرير = سجل حركات الشهر المختار")
        rep_layout.addWidget(self.lbl_rep_hint)

        self.tabs.addTab(tab_prod, self.tr("products"))
        self.tabs.addTab(tab_hist, self.tr("history"))
        self.tabs.addTab(tab_rep, self.tr("reports"))

        # events
        self.btn_refresh.clicked.connect(self.refresh_all)
        self.btn_add_product.clicked.connect(self.add_product)
        self.btn_edit_product.clicked.connect(self.edit_product)
        self.btn_delete_product.clicked.connect(self.delete_product)
        self.btn_in.clicked.connect(lambda: self.movement("IN"))
        self.btn_out.clicked.connect(lambda: self.movement("OUT"))

        self.btn_clear_history.clicked.connect(self.clear_history_menu)
        self.in_search.textChanged.connect(self.filter_products)
        self.cmb_magasin.currentIndexChanged.connect(self.filter_products)

        self.btn_xlsx.clicked.connect(self.export_month_excel)
        self.btn_pdf.clicked.connect(self.export_month_pdf)

        self.btn_lang.clicked.connect(self.toggle_lang)
        self.btn_logout.clicked.connect(self.logout)

        self.refresh_all()

    def tr(self, key):
        return TR[self.lang][key]

    def _current_pid(self):
        row = self.table_products.currentRow()
        if row < 0:
            return None
        item = self.table_products.item(row, 5)
        if not item:
            return None
        txt = (item.text() or "").strip()
        return int(txt) if txt.isdigit() else None

    def refresh_all(self):
        self.load_products()
        self.load_history()
        self.filter_products()

    def load_products(self):
        data = self.db.list_products()
        self.table_products.setRowCount(0)

        for pid, name_fr, cat, unit, curq in data:
            r = self.table_products.rowCount()
            self.table_products.insertRow(r)

            unit_txt = str(unit or "").strip()
            if self.lang == "ar":
                unit_label = self.tr("magasin_1") if unit_txt == "1" else self.tr("magasin_2") if unit_txt == "2" else unit_txt
            else:
                unit_label = "Magasin 1" if unit_txt == "1" else "Magasin 2" if unit_txt == "2" else unit_txt

            self.table_products.setItem(r, 0, QTableWidgetItem(str(name_fr)))
            self.table_products.setItem(r, 1, QTableWidgetItem(str(cat)))

            mag_item = QTableWidgetItem(str(unit_label))
            mag_item.setData(Qt.UserRole, unit_txt)  # "1" / "2"
            self.table_products.setItem(r, 2, mag_item)

            self.table_products.setItem(r, 3, QTableWidgetItem(str(curq)))
            self.table_products.setItem(r, 4, QTableWidgetItem(self.tr("ok")))
            self.table_products.setItem(r, 5, QTableWidgetItem(str(pid)))  # hidden PID

    def load_history(self):
        rows = self.db.list_movements()
        self.table_hist.setRowCount(0)
        for mid, mdate, mtype, qty, note, name_fr, ucode, ucin in rows:
            r = self.table_hist.rowCount()
            self.table_hist.insertRow(r)
            user_label = f"{ucode}"
            values = [mid, mdate, mtype, qty, note or "", name_fr, user_label]
            for c, v in enumerate(values):
                self.table_hist.setItem(r, c, QTableWidgetItem(str(v)))

    def filter_products(self):
        q = (self.in_search.text() or "").strip().lower()
        mag = self.cmb_magasin.currentData()  # "" أو "1" أو "2"

        for r in range(self.table_products.rowCount()):
            name_item = self.table_products.item(r, 0)
            cat_item  = self.table_products.item(r, 1)
            mag_item  = self.table_products.item(r, 2)

            text = " ".join([
                (name_item.text() if name_item else ""),
                (cat_item.text() if cat_item else ""),
                (mag_item.text() if mag_item else ""),
            ]).lower()

            mag_ok = True
            if mag in ("1", "2"):
                raw_mag = (mag_item.data(Qt.UserRole) if mag_item else "")
                mag_ok = (str(raw_mag) == mag)

            search_ok = (q == "") or (q in text)
            self.table_products.setRowHidden(r, not (mag_ok and search_ok))

    def add_product(self):
        if not self.session.is_admin:
            QMessageBox.warning(self, "!", self.tr("only_admin"))
            return
        dlg = AddProductDialog(self.db, self.lang)
        if dlg.exec():
            self.refresh_all()

    def edit_product(self):
        if not self.session.is_admin:
            QMessageBox.warning(self, "!", self.tr("only_admin"))
            return
        pid = self._current_pid()
        if not pid:
            QMessageBox.warning(self, "!", self.tr("select_first"))
            return
        dlg = EditProductDialog(self.db, pid, self.lang)
        if dlg.exec():
            self.refresh_all()

    def delete_product(self):
        if not self.session.is_admin:
            QMessageBox.warning(self, "!", self.tr("only_admin"))
            return
        pid = self._current_pid()
        if not pid:
            QMessageBox.warning(self, "!", self.tr("select_first"))
            return
        res = QMessageBox.question(self, self.tr("confirm"), self.tr("delete_confirm"))
        if res != QMessageBox.Yes:
            return
        self.db.delete_product(pid)
        QMessageBox.information(self, "OK", self.tr("saved"))
        self.refresh_all()

    def movement(self, mtype):
        if len(self.db.list_products()) == 0:
            QMessageBox.warning(self, "!", self.tr("no_products"))
            return
        dlg = MovementDialog(self.db, self.session.user_id, self.lang, mtype=mtype)
        if dlg.exec():
            self.refresh_all()

    def clear_history_menu(self):
        if not self.session.is_admin:
            QMessageBox.warning(self, "!", self.tr("only_admin"))
            return

        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Warning)
        msg.setWindowTitle(self.tr("confirm"))
        msg.setText(self.tr("clear_confirm"))
        btn_all = msg.addButton(self.tr("clear_all"), QMessageBox.DestructiveRole)
        btn_month = msg.addButton(self.tr("clear_month"), QMessageBox.ActionRole)
        btn_cancel = msg.addButton(self.tr("cancel"), QMessageBox.RejectRole)
        msg.exec()

        clicked = msg.clickedButton()
        if clicked == btn_cancel:
            return

        res2 = QMessageBox.question(self, self.tr("confirm"), self.tr("clear_confirm"))
        if res2 != QMessageBox.Yes:
            return

        if clicked == btn_all:
            self.db.clear_movements_all()
        else:
            y = int(self.year.currentData())
            m = int(self.month.currentData())
            from_d, to_d = self.db.month_range(y, m)
            self.db.clear_movements_range(from_d, to_d)

        QMessageBox.information(self, "OK", self.tr("done"))
        self.refresh_all()

    def export_month_excel(self):
        y = int(self.year.currentData())
        m = int(self.month.currentData())
        from_d, to_d = self.db.month_range(y, m)
        rows = self.db.list_movements(from_d, to_d)

        report_rows = []
        for (mid, mdate, mtype, qty, note, name_fr, ucode, ucin) in rows:
            report_rows.append((mdate, mtype, qty, note or "", name_fr, ucode))

        title = f"Rapport {m}/{y} | تقرير {m}/{y}"
        headers = ["Date", "Type", "Qté", "Note", "Produit(FR)", "Utilisateur"]

        folder = get_report_folder()
        filename = f"{folder}/rapport_{y}_{m}.xlsx"

        export_excel(filename, title, report_rows, headers)
        QMessageBox.information(self, "OK", f"{self.tr('report_done')}\n{filename}")

    def export_month_pdf(self):
        y = int(self.year.currentData())
        m = int(self.month.currentData())
        from_d, to_d = self.db.month_range(y, m)
        rows = self.db.list_movements(from_d, to_d)

        report_rows = []
        for (mid, mdate, mtype, qty, note, name_fr, ucode, ucin) in rows:
            report_rows.append((mdate, mtype, qty, note or "", name_fr, ucode))

        title = f"Rapport {m}/{y} | تقرير {m}/{y}"
        headers = ["Date", "Type", "Qté", "Note", "Produit(FR)", "Utilisateur"]

        folder = get_report_folder()
        filename = f"{folder}/rapport_{y}_{m}.pdf"

        export_pdf(filename, title, headers, report_rows)
        QMessageBox.information(self, "OK", f"{self.tr('report_done')}\n{filename}")

    def toggle_lang(self):
        self.lang = "ar" if self.lang == "fr" else "fr"
        self.setLayoutDirection(Qt.RightToLeft if self.lang == "ar" else Qt.LeftToRight)

        self.btn_lang.setText(TR[self.lang]["ar"] if self.lang == "fr" else TR[self.lang]["fr"])
        self.btn_refresh.setText(self.tr("refresh"))
        self.btn_logout.setText(self.tr("logout"))
        self.btn_add_product.setText(self.tr("add_product"))
        self.btn_edit_product.setText(self.tr("edit_product"))
        self.btn_delete_product.setText(self.tr("delete_product"))
        self.btn_in.setText(self.tr("movement_in"))
        self.btn_out.setText(self.tr("movement_out"))
        self.btn_clear_history.setText(self.tr("clear_history"))
        self.btn_xlsx.setText(self.tr("export_excel"))
        self.btn_pdf.setText(self.tr("export_pdf"))
        self.in_search.setPlaceholderText(self.tr("search"))

        # update labels
        self.tabs.setTabText(0, self.tr("products"))
        self.tabs.setTabText(1, self.tr("history"))
        self.tabs.setTabText(2, self.tr("reports"))

        self.table_products.setHorizontalHeaderLabels([
            self.tr("product_name_fr"),
            self.tr("category"),
            self.tr("unit"),
            self.tr("qty_current"),
            self.tr("status"),
            "",
        ])
        self.table_products.setColumnHidden(5, True)

        self.table_hist.setHorizontalHeaderLabels([
            "ID",
            self.tr("date"),
            self.tr("type"),
            self.tr("qty"),
            self.tr("note"),
            self.tr("product_name_fr"),
            self.tr("user"),
        ])

        # update magasin filter labels
        current = self.cmb_magasin.currentData()
        self.cmb_magasin.blockSignals(True)
        self.cmb_magasin.clear()
        self.cmb_magasin.addItem(f"{self.tr('all')}", userData="")
        self.cmb_magasin.addItem(f"{self.tr('magasin_1')} | 1", userData="1")
        self.cmb_magasin.addItem(f"{self.tr('magasin_2')} | 2", userData="2")
        # restore selection
        idx = 0 if current == "" else 1 if current == "1" else 2
        self.cmb_magasin.setCurrentIndex(idx)
        self.cmb_magasin.blockSignals(False)

        self.refresh_all()

    def logout(self):
        res = QMessageBox.question(self, self.tr("confirm"), self.tr("sure_logout"))
        if res == QMessageBox.Yes:
            self.close()
