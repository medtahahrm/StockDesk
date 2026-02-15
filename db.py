# -*- coding: utf-8 -*-
import sqlite3
from datetime import datetime, date, timedelta

DB_FILE = "stockdesk.db"


class DB:
    def __init__(self, path=DB_FILE):
        self.path = path
        self.conn = sqlite3.connect(self.path)
        self.conn.execute("PRAGMA foreign_keys = ON;")
        self.init_schema()

    def init_schema(self):
        cur = self.conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            cin TEXT UNIQUE NOT NULL,
            is_admin INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        );
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name_fr TEXT NOT NULL,
            category TEXT,
            unit TEXT,
            current_qty INTEGER NOT NULL DEFAULT 0,
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL
        );
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS movements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            mtype TEXT NOT NULL CHECK(mtype IN ('IN','OUT')),
            qty INTEGER NOT NULL CHECK(qty > 0),
            mdate TEXT NOT NULL,
            note TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(product_id) REFERENCES products(id),
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
        """)
        self.conn.commit()

    # ---- users
    def has_users(self):
        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM users;")
        return cur.fetchone()[0] > 0

    def create_admin(self, code, cin):
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO users(code, cin, is_admin, created_at) VALUES(?,?,1,?)",
            (code.strip(), cin.strip(), datetime.now().isoformat(timespec="seconds"))
        )
        self.conn.commit()

    def login(self, code, cin):
        cur = self.conn.cursor()
        cur.execute(
            "SELECT id, code, cin, is_admin FROM users WHERE code=? AND cin=?",
            (code.strip(), cin.strip())
        )
        return cur.fetchone()

    # ---- products
    def list_products(self):
        cur = self.conn.cursor()
        cur.execute("""
            SELECT id, name_fr, category, unit, current_qty
            FROM products
            WHERE is_active=1
            ORDER BY id DESC;
        """)
        return cur.fetchall()

    def get_product(self, pid):
        cur = self.conn.cursor()
        cur.execute("""
            SELECT id, name_fr, category, unit, current_qty
            FROM products
            WHERE id=? AND is_active=1
        """, (pid,))
        return cur.fetchone()

    def add_product(self, name_fr, category, unit, initial_qty):
        cur = self.conn.cursor()
        cur.execute("""
            INSERT INTO products(name_fr, category, unit, current_qty, created_at)
            VALUES(?,?,?,?,?)
        """, (
            name_fr.strip(),
            (category or "").strip(),
            (unit or "").strip(),
            int(initial_qty),
            datetime.now().isoformat(timespec="seconds")
        ))
        self.conn.commit()

    def update_product(self, pid, name_fr, category, unit, current_qty):
        cur = self.conn.cursor()
        cur.execute("""
            UPDATE products
            SET name_fr=?, category=?, unit=?, current_qty=?
            WHERE id=? AND is_active=1
        """, (
            name_fr.strip(),
            (category or "").strip(),
            (unit or "").strip(),
            int(current_qty),
            int(pid)
        ))
        self.conn.commit()

    def delete_product(self, pid):
        # soft delete
        cur = self.conn.cursor()
        cur.execute("UPDATE products SET is_active=0 WHERE id=?", (int(pid),))
        self.conn.commit()

    # ---- movements
    def add_movement(self, product_id, user_id, mtype, qty, mdate, note):
        product = self.get_product(product_id)
        if not product:
            raise ValueError("Produit introuvable")

        _, _name_fr, _cat, _unit, current_qty = product
        current_qty = int(current_qty)
        qty = int(qty)

        if mtype == "OUT" and qty > current_qty:
            return False, "NOT_ENOUGH"

        new_qty = current_qty + qty if mtype == "IN" else current_qty - qty

        cur = self.conn.cursor()
        cur.execute("""
            INSERT INTO movements(product_id, user_id, mtype, qty, mdate, note, created_at)
            VALUES(?,?,?,?,?,?,?)
        """, (
            int(product_id), int(user_id), mtype, qty,
            mdate, (note or "").strip(),
            datetime.now().isoformat(timespec="seconds")
        ))
        cur.execute("UPDATE products SET current_qty=? WHERE id=?", (new_qty, int(product_id)))
        self.conn.commit()
        return True, None

    def list_movements(self, from_date=None, to_date=None):
        cur = self.conn.cursor()
        q = """
            SELECT m.id, m.mdate, m.mtype, m.qty, m.note,
                   p.name_fr,
                   u.code, u.cin
            FROM movements m
            JOIN products p ON p.id=m.product_id
            JOIN users u ON u.id=m.user_id
        """
        params = []
        if from_date and to_date:
            q += " WHERE m.mdate >= ? AND m.mdate <= ?"
            params += [from_date, to_date]
        q += " ORDER BY m.id DESC;"
        cur.execute(q, params)
        return cur.fetchall()

    def clear_movements_all(self):
        cur = self.conn.cursor()
        cur.execute("DELETE FROM movements;")
        self.conn.commit()

    def clear_movements_range(self, from_date, to_date):
        cur = self.conn.cursor()
        cur.execute("DELETE FROM movements WHERE mdate >= ? AND mdate <= ?", (from_date, to_date))
        self.conn.commit()

    def month_range(self, year, month):
        from_d = date(year, month, 1)
        next_month = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
        last_day = next_month - timedelta(days=1)
        return from_d.isoformat(), last_day.isoformat()
