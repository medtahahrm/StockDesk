# -*- coding: utf-8 -*-
import os
import sys
import re
from datetime import datetime

import arabic_reshaper
from bidi.algorithm import get_display

from openpyxl import Workbook

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


AR_FONT_PATHS = [
    r"C:\Windows\Fonts\tahoma.ttf",
    r"C:\Windows\Fonts\arial.ttf",
    r"C:\Windows\Fonts\arialuni.ttf",
]

def resource_path(relative_path: str) -> str:
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)

LOGO_FILE = resource_path(os.path.join("resources", "logo.png"))

def get_report_folder():
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    folder = os.path.join(desktop, "rapport_genere")
    os.makedirs(folder, exist_ok=True)
    return folder

def export_excel(filename, title_ar_fr, rows, headers):
    wb = Workbook()
    ws = wb.active
    ws.title = "Rapport"
    ws.append([title_ar_fr])
    ws.append([])
    ws.append(headers)
    for r in rows:
        ws.append(list(r))
    wb.save(filename)

def _register_ar_font():
    for p in AR_FONT_PATHS:
        if os.path.exists(p):
            try:
                pdfmetrics.registerFont(TTFont("ARFONT", p))
                return "ARFONT"
            except Exception:
                pass
    return None

def fix_ar(text):
    if text is None:
        return ""
    s = str(text)

    def _fix_match(m):
        part = m.group(0)
        reshaped = arabic_reshaper.reshape(part)
        return get_display(reshaped)

    return re.sub(r'[\u0600-\u06FF][\u0600-\u06FF\s0-9\/\-\:]*', _fix_match, s)

def export_pdf(filename, title, headers, rows):
    font_name = _register_ar_font()
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4

    title_font = font_name if font_name else "Helvetica-Bold"
    text_font  = font_name if font_name else "Helvetica"

    margin_x = 40
    top = height - 35

    header_fr = [
        "STOCKDESK",
        "GESTION DE STOCK",
        "RAPPORT",
    ]
    header_ar = [
        "StockDesk",
        "تدبير المخزون",
        "تقرير",
    ]

    def draw_header():
        y = top

        c.setFont(text_font, 10)
        c.setFillColor(colors.HexColor("#111827"))
        for line in header_fr:
            c.drawString(margin_x, y, line)
            y -= 12

        y2 = top
        c.setFont(text_font, 11)
        for line in header_ar:
            c.drawRightString(width - margin_x, y2, fix_ar(line))
            y2 -= 12

        # Logo
        logo_w, logo_h = 55, 55
        logo_x = (width - logo_w) / 2
        logo_y = top - 42
        try:
            if os.path.exists(LOGO_FILE):
                img = ImageReader(LOGO_FILE)
                c.drawImage(img, logo_x, logo_y, width=logo_w, height=logo_h, mask="auto")
        except Exception:
            pass

        line_y = top - 85
        c.setStrokeColor(colors.HexColor("#e5e7eb"))
        c.setLineWidth(1)
        c.line(margin_x, line_y, width - margin_x, line_y)
        return line_y - 25

    def footer_page(page_num):
        c.setFont(text_font, 9)
        c.setFillColor(colors.HexColor("#6b7280"))
        footer = fix_ar(f"Imprimé le: {datetime.now().strftime('%Y-%m-%d %H:%M')}  |  Page {page_num}")
        c.drawString(margin_x, 25, footer)
        c.setFillColor(colors.black)

    page_num = 1
    y_start = draw_header()

    c.setFont(title_font, 14)
    c.setFillColor(colors.black)
    c.drawCentredString(width / 2, y_start, fix_ar(title))

    table_top_y = y_start - 30
    row_h = 20
    x0 = margin_x

    # widths must match headers count
    col_widths = [65, 40, 35, 120, 200, 70]  # Date, Type, Qté, Note, Produit(FR), Utilisateur

    def draw_row(y, cells, is_header=False):
        x = x0
        if is_header:
            c.setFillColor(colors.HexColor("#111827"))
            c.rect(x0, y - row_h, sum(col_widths), row_h, stroke=0, fill=1)
            c.setFillColor(colors.white)
            c.setFont(title_font, 10)
        else:
            c.setFillColor(colors.black)
            c.setFont(text_font, 10)

        for i, cell in enumerate(cells):
            w = col_widths[i]
            c.setStrokeColor(colors.HexColor("#e5e7eb"))
            c.rect(x, y - row_h, w, row_h, stroke=1, fill=0)

            txt = str(cell) if cell is not None else ""
            txt = txt.replace("\n", " ")
            txt = fix_ar(txt)

            max_chars = max(8, int(w / 5))
            if len(txt) > max_chars:
                txt = txt[:max_chars - 3] + "..."

            c.drawString(x + 4, y - row_h + 6, txt)
            x += w

        c.setFillColor(colors.black)

    y = table_top_y
    draw_row(y, headers, is_header=True)
    y -= row_h

    for r in rows:
        if y < 70:
            footer_page(page_num)
            c.showPage()
            page_num += 1

            y_start = draw_header()
            c.setFont(title_font, 14)
            c.setFillColor(colors.black)
            c.drawCentredString(width / 2, y_start, fix_ar(title))

            y = (y_start - 30)
            draw_row(y, headers, is_header=True)
            y -= row_h

        draw_row(y, r, is_header=False)
        y -= row_h

    footer_page(page_num)
    c.save()
