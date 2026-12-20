# -*- coding: utf-8 -*-
"""Генератор полноценного оформленного DOCX-пособия (чистый Python + OOXML, без сторонних зависимостей)."""
import os
import sys
import zipfile
import xml.sax.saxutils as sx
from datetime import datetime

BASE = "/Users/aibook/.gemini/antigravity/scratch/rostehnadzor-study-site"
DIAG = os.path.join(BASE, "diagrams")
OUT_DOCX = os.path.join(BASE, "Учебное_пособие_СКУ_Ростехнадзор.docx")
sys.path.insert(0, BASE)

from data_docs import (
    META, FUNCTIONAL_AREAS, DOCUMENTS, COMPARISONS,
    PRIKAZ_285_SUMMARY, DEADLINES_CHEATSHEET
)
from data_glossary import GLOSSARY
from data_quiz import QUIZ

# Colors (hex without #)
NAVY = "0F2744"
BLUE = "1D5B96"
GREEN = "0E7C5B"
PURPLE = "6D28D9"
AMBER = "B76E00"
RED = "B42318"
SLATE = "33475B"
MUTED = "5E7083"
BORDER = "CBD5E1"
ZEBRA = "F4F7FB"
TINT_BLUE = "EBF3FB"
TINT_GREEN = "EAF7F2"
TINT_AMBER = "FFF7E6"
TINT_RED = "FEF2F2"
TINT_PURPLE = "F3EFFE"

FONT = "Arial"

def esc(s):
    return sx.escape(str(s) if s is not None else "")

def rpr(size_pt=10, bold=False, italic=False, color="1E293B", font=FONT):
    sz = int(size_pt * 2)
    b = "<w:b/><w:bCs/>" if bold else ""
    i = "<w:i/><w:iCs/>" if italic else ""
    return f'<w:rPr><w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}" w:eastAsia="{font}"/>{b}{i}<w:color w:val="{color}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'

def run(text, size=9.5, bold=False, italic=False, color="1E293B"):
    return f'<w:r>{rpr(size, bold, italic, color)}<w:t xml:space="preserve">{esc(text)}</w:t></w:r>'

def para(runs_or_text, align="left", before=0, after=80, line=260, keep_next=False, left_indent=0, shading=None, border_bottom=None, border_left=None, space_exact=False):
    if isinstance(runs_or_text, str):
        inner = run(runs_or_text)
    else:
        inner = "".join(runs_or_text)
    kn = "<w:keepNext/>" if keep_next else ""
    ind = f'<w:ind w:left="{left_indent}"/>' if left_indent else ""
    shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{shading}"/>' if shading else ""
    pb = []
    if border_bottom:
        col, sz, sp = border_bottom
        pb.append(f'<w:bottom w:val="single" w:sz="{sz}" w:space="{sp}" w:color="{col}"/>')
    if border_left:
        col, sz, sp = border_left
        pb.append(f'<w:left w:val="single" w:sz="{sz}" w:space="{sp}" w:color="{col}"/>')
    pb_xml = f'<w:pBdr>{"".join(pb)}</w:pBdr>' if pb else ""
    lrule = "exact" if space_exact else "auto"
    return (
        f'<w:p><w:pPr>{kn}{pb_xml}{shd}{ind}'
        f'<w:spacing w:before="{before}" w:after="{after}" w:line="{line}" w:lineRule="{lrule}"/>'
        f'<w:jc w:val="{align}"/></w:pPr>{inner}</w:p>'
    )

def page_break():
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'

def h1(text, color=NAVY, before=220):
    return para(
        [run(text, size=15.5, bold=True, color=color)],
        before=before, after=110, line=280, keep_next=True,
        border_bottom=(BLUE, 14, 4)
    )

def h2(text, color=BLUE, before=160):
    return para(
        [run(text, size=12, bold=True, color=color)],
        before=before, after=70, line=260, keep_next=True
    )

def callout(title, body_lines, border_color=BLUE, bg_color=TINT_BLUE, title_color=NAVY):
    """Оформленный блок-врезка (1-ячеечная таблица с толстой левой полосой и заливкой)."""
    ps = [para([run(title, size=9.8, bold=True, color=title_color)], before=0, after=45, line=240)]
    if isinstance(body_lines, str):
        body_lines = [body_lines]
    for idx, ln in enumerate(body_lines):
        aft = 0 if idx == len(body_lines) - 1 else 40
        ps.append(para([run(ln, size=9.2, color="1E293B")], before=0, after=aft, line=240))
    return (
        '<w:tbl><w:tblPr><w:tblW w:w="9746" w:type="dxa"/>'
        '<w:tblBorders>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{border_color}"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        '</w:tblBorders>'
        '<w:tblCellMar><w:top w:w="100" w:type="dxa"/><w:left w:w="160" w:type="dxa"/>'
        '<w:bottom w:w="100" w:type="dxa"/><w:right w:w="150" w:type="dxa"/></w:tblCellMar>'
        '</w:tblPr><w:tblGrid><w:gridCol w:w="9746"/></w:tblGrid>'
        '<w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc><w:tcPr>'
        f'<w:tcW w:w="9746" w:type="dxa"/><w:shd w:val="clear" w:color="auto" w:fill="{bg_color}"/>'
        '</w:tcPr>' + "".join(ps) + '</w:tc></w:tr></w:tbl>'
        + para([run("", size=4)], after=40, line=120)
    )

def table(headers, rows, col_widths, header_color=NAVY, font_size=8.6, bold_first=False, zebra=True):
    total_w = sum(col_widths)
    grid = "".join(f'<w:gridCol w:w="{w}"/>' for w in col_widths)
    xml = [
        f'<w:tbl><w:tblPr><w:tblW w:w="{total_w}" w:type="dxa"/>'
        '<w:tblBorders>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{header_color}"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="{header_color}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        '</w:tblBorders>'
        '<w:tblCellMar><w:top w:w="70" w:type="dxa"/><w:left w:w="100" w:type="dxa"/>'
        '<w:bottom w:w="70" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar>'
        f'</w:tblPr><w:tblGrid>{grid}</w:tblGrid>'
    ]
    # Header row
    hcells = []
    for htxt, w in zip(headers, col_widths):
        hcells.append(
            f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>'
            f'<w:shd w:val="clear" w:color="auto" w:fill="{header_color}"/>'
            '<w:vAlign w:val="center"/></w:tcPr>'
            + para([run(htxt, size=font_size, bold=True, color="FFFFFF")], before=0, after=0, line=220)
            + '</w:tc>'
        )
    xml.append('<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>' + "".join(hcells) + '</w:tr>')
    # Data rows
    for r_idx, row in enumerate(rows):
        fill = ZEBRA if (zebra and r_idx % 2 == 1) else "FFFFFF"
        cells = []
        for c_idx, (val, w) in enumerate(zip(row, col_widths)):
            is_b = bold_first and c_idx == 0
            cells.append(
                f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>'
                f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/>'
                '<w:vAlign w:val="top"/></w:tcPr>'
                + para([run(str(val), size=font_size, bold=is_b, color=NAVY if is_b else "1E293B")], before=0, after=0, line=220)
                + '</w:tc>'
            )
        xml.append('<w:tr><w:trPr><w:cantSplit/></w:trPr>' + "".join(cells) + '</w:tr>')
    xml.append('</w:tbl>' + para([run("", size=4)], after=50, line=120))
    return "".join(xml)

def bullet(text, lead=None, size=9.2, color="1E293B"):
    runs = [run("•  ", size=size, bold=True, color=BLUE)]
    if lead:
        runs.append(run(lead + " ", size=size, bold=True, color=NAVY))
    runs.append(run(text, size=size, color=color))
    return para(runs, before=0, after=42, line=235, left_indent=240)

def doc_card(doc, accent_color):
    """Оформленная карточка нормативного документа в DOCX."""
    if doc["status"] == "repealed":
        bcol, bg = RED, TINT_RED
        tag = "УТРАТИЛО СИЛУ (АРХИВ)"
    elif doc["status"] == "transitional":
        bcol, bg = AMBER, TINT_AMBER
        tag = "ПЕРЕХОДНЫЙ АКТ"
    elif doc["status"] == "warning":
        bcol, bg = AMBER, TINT_AMBER
        tag = "ОБРАЗЕЦ ДРУГОГО УПРАВЛЕНИЯ"
    elif doc["source"] == "added":
        bcol, bg = "0369A1", "F0F9FF"
        tag = "ДОБАВЛЕНО НАМИ"
    else:
        bcol, bg = GREEN, TINT_GREEN
        tag = "ИЗ АРХИВА ПОЛЬЗОВАТЕЛЯ"

    src_note = f"Файл архива: {doc['source_file']}" if doc["source_file"] else "Источник: дополнительно включённый НПА для раскрытия функционала"
    ps = [
        para([
            run(doc["short_name"] + "   ", size=11, bold=True, color=NAVY),
            run(f"[{tag}]", size=8.3, bold=True, color=bcol),
        ], before=0, after=30, line=230),
        para([run(doc["full_name"], size=9.0, italic=True, color=SLATE)], before=0, after=40, line=225),
        para([run(src_note + f"  ·  Статус: {doc['status_label']}  ·  Проверено: {doc['verified']}", size=8.0, color=MUTED)], before=0, after=55, line=210),
        para([run("Роль в работе: ", size=9.0, bold=True, color=NAVY), run(doc["role"], size=9.0, color="1E293B")], before=0, after=45, line=230),
    ]
    for kp in doc["key_points"]:
        ps.append(para([run("▪ ", size=8.5, bold=True, color=bcol), run(kp, size=8.8, color="1E293B")], before=0, after=28, line=225, left_indent=180))
    if doc["deadlines"]:
        ps.append(para([
            run("Ключевые сроки / параметры: ", size=8.7, bold=True, color=BLUE),
            run("; ".join(doc["deadlines"]), size=8.7, color="1E293B")
        ], before=35, after=30, line=225))
    ps.append(para([
        run("⚠ Важная оговорка / частая ошибка: ", size=8.6, bold=True, color=RED),
        run(doc["pitfall"], size=8.6, color="7A271A")
    ], before=20, after=0, line=225))

    return (
        '<w:tbl><w:tblPr><w:tblW w:w="9746" w:type="dxa"/>'
        '<w:tblBorders>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        f'<w:left w:val="single" w:sz="24" w:space="0" w:color="{bcol}"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        '</w:tblBorders>'
        '<w:tblCellMar><w:top w:w="95" w:type="dxa"/><w:left w:w="145" w:type="dxa"/>'
        '<w:bottom w:w="95" w:type="dxa"/><w:right w:w="140" w:type="dxa"/></w:tblCellMar>'
        '</w:tblPr><w:tblGrid><w:gridCol w:w="9746"/></w:tblGrid>'
        '<w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc><w:tcPr>'
        f'<w:tcW w:w="9746" w:type="dxa"/><w:shd w:val="clear" w:color="auto" w:fill="{bg}"/>'
        '</w:tcPr>' + "".join(ps) + '</w:tc></w:tr></w:tbl>'
        + para([run("", size=4)], after=65, line=120)
    )

def image_block(rid, doc_pr_id, name, width_px, height_px, max_width_cm, caption):
    # 1 cm = 360000 EMU
    ratio = height_px / width_px
    cx = int(max_width_cm * 360000)
    cy = int(cx * ratio)
    pic = (
        f'<w:p><w:pPr><w:jc w:val="center"/><w:keepNext/><w:spacing w:before="80" w:after="45"/></w:pPr>'
        f'<w:r><w:drawing>'
        f'<wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/>'
        f'<wp:effectExtent l="0" t="0" r="0" b="0"/>'
        f'<wp:docPr id="{doc_pr_id}" name="{esc(name)}"/>'
        f'<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        f'<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        f'<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:nvPicPr><pic:cNvPr id="{doc_pr_id}" name="{esc(name)}"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
        f'</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
    )
    cap = para([run(caption, size=8.5, italic=True, color=MUTED)], align="center", before=0, after=110, line=220)
    return pic + cap

def sect_pr(landscape=False, title_pg=False, link_hf=True):
    if landscape:
        pgsz = '<w:pgSz w:w="16838" w:h="11906" w:orient="landscape"/>'
        mar = '<w:pgMar w:top="720" w:right="720" w:bottom="720" w:left="720" w:header="360" w:footer="360" w:gutter="0"/>'
    else:
        pgsz = '<w:pgSz w:w="11906" w:h="16838"/>'
        mar = '<w:pgMar w:top="920" w:right="1080" w:bottom="880" w:left="1080" w:header="440" w:footer="440" w:gutter="0"/>'
    hf = '<w:headerReference w:type="default" r:id="rIdHdr"/><w:footerReference w:type="default" r:id="rIdFtr"/>' if link_hf else ''
    tp = '<w:titlePg/>' if title_pg else ''
    return f'<w:sectPr>{hf}{pgsz}{mar}{tp}</w:sectPr>'

def build_body():
    out = []

    # ================== ТИТУЛЬНЫЙ ЛИСТ ==================
    out.append(para([run("", size=10)], after=400))
    # Top navy banner table
    banner = (
        '<w:tbl><w:tblPr><w:tblW w:w="9746" w:type="dxa"/>'
        '<w:tblBorders><w:top w:val="none"/><w:left w:val="single" w:sz="48" w:space="0" w:color="1D5B96"/>'
        '<w:bottom w:val="none"/><w:right w:val="none"/></w:tblBorders>'
        '<w:tblCellMar><w:top w:w="360" w:type="dxa"/><w:left w:w="300" w:type="dxa"/>'
        '<w:bottom w:w="360" w:type="dxa"/><w:right w:w="260" w:type="dxa"/></w:tblCellMar></w:tblPr>'
        '<w:tblGrid><w:gridCol w:w="9746"/></w:tblGrid>'
        '<w:tr><w:tc><w:tcPr><w:tcW w:w="9746" w:type="dxa"/><w:shd w:val="clear" w:color="auto" w:fill="0F2744"/></w:tcPr>'
        + para([run("СЕВЕРО-КАВКАЗСКОЕ УПРАВЛЕНИЕ РОСТЕХНАДЗОРА", size=10.5, bold=True, color="93C5FD")], after=120, line=240)
        + para([run("УЧЕБНО-МЕТОДИЧЕСКОЕ ПОСОБИЕ И ПРОВЕРОЧНЫЙ ТЕСТ", size=24, bold=True, color="FFFFFF")], after=140, line=340)
        + para([run("Нормативно-правовая база деятельности главного специалиста-эксперта: обращения, ГИС и ЕРВК, государственная услуга по аттестации (промышленная безопасность, ГТС, электроэнергетика)", size=12, color="DCE7F5")], after=0, line=290)
        + '</w:tc></w:tr></w:tbl>'
    )
    out.append(banner)
    out.append(para([run("", size=10)], after=420))

    # KPI strip on cover
    cover_kpis = [
        ("16 документов", "предоставлено в архиве\n(15 DOCX + 1 PDF)"),
        ("15 новых НПА", "добавлено нами для\nполного раскрытия функций"),
        ("5 схем и таблиц", "включая полную карту\nсвязей всех 31 акта"),
        ("73 термина", "понятный словарь\nс разграничениями"),
        ("60 вопросов", "тест + ключи и разбор\n(А/Б/В/Г = 15/15/15/15)")
    ]
    cw = [1949, 1949, 1949, 1949, 1950]
    kcells = []
    for (big, small), w in zip(cover_kpis, cw):
        kcells.append(
            f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>'
            '<w:shd w:val="clear" w:color="auto" w:fill="F4F7FB"/></w:tcPr>'
            + para([run(big, size=11.5, bold=True, color=NAVY)], align="center", before=20, after=35, line=240)
            + para([run(small, size=8.0, color=MUTED)], align="center", before=0, after=20, line=210)
            + '</w:tc>'
        )
    out.append(
        '<w:tbl><w:tblPr><w:tblW w:w="9746" w:type="dxa"/>'
        '<w:tblBorders>'
        f'<w:top w:val="single" w:sz="16" w:space="0" w:color="{BLUE}"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{BORDER}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{BORDER}"/>'
        '</w:tblBorders><w:tblCellMar><w:top w:w="110" w:type="dxa"/><w:left w:w="70" w:type="dxa"/>'
        '<w:bottom w:w="110" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tblCellMar></w:tblPr>'
        '<w:tblGrid>' + "".join(f'<w:gridCol w:w="{w}"/>' for w in cw) + '</w:tblGrid>'
        '<w:tr>' + "".join(kcells) + '</w:tr></w:tbl>'
    )

    out.append(para([run("", size=10)], after=480))
    out.append(table(
        ["Параметр издания", "Сведения"],
        [
            ["Орган", META["org"]],
            ["Местонахождение Управления", META["address"]],
            ["Территориальная компетенция", META["territory"]],
            ["Должностной профиль", "Главный специалист-эксперт (категория «специалисты», старшая группа)"],
            ["Дата актуализации обзора", META["verified_date"]],
            ["Интерактивная версия", "Одновременно создан автономный веб-сайт для обучения и прохождения тестов с мгновенной проверкой, режимом экзамена ЕПТ (20/20/18), карточками терминов и калькулятором госпошлины"],
        ],
        [3000, 6746], header_color=NAVY, font_size=9.2, bold_first=True
    ))
    out.append(para([run("", size=10)], after=280))
    out.append(callout(
        "Отказ от подмены официальных источников",
        META["note"],
        border_color=AMBER, bg_color=TINT_AMBER, title_color="7C4A03"
    ))
    out.append(page_break())

    # ================== РАЗДЕЛ 1: ВВЕДЕНИЕ И МЕТРИКИ ==================
    out.append(h1("Раздел 1. Навигация по пособию, структура и ключевые метрики", before=0))
    out.append(para([run(
        "Настоящее пособие структурировано строго под должностной функционал главного специалиста-эксперта Северо-Кавказского управления Ростехнадзора. "
        "Оно объединяет все 16 документов из переданного архива и восполняет пробелы пятнадцатью дополнительно включёнными нормативными правовыми актами, без которых невозможно юридически полно раскрыть рассмотрение обращений, работу в ЕРВК и оказание государственной услуги по аттестации.",
        size=9.6
    )], after=90, line=250))

    out.append(h2("1.1. Оглавление (структура пособия)"))
    out.append(table(
        ["Раздел", "Содержание", "Назначение"],
        [
            ["Раздел 1", "Навигация, метрики и оглавление (Рисунок 2)", "Общая картина объёма, состава и баланса базы"],
            ["Раздел 2", "Главная схема связей всех 31 документа (Рисунок 1, альбомный лист)", "Наглядная привязка каждого НПА к вашему функционалу"],
            ["Раздел 3", "Блок 0. Общеобразовательные документы госслужбы и Ростехнадзора", "ПП № 401, Приказ № 203, структура СКУ, 79-ФЗ, ДР, № 271 + 273-ФЗ, Указ № 885"],
            ["Раздел 4", "Блок А. Функция 1 — Рассмотрение обращений", "59-ФЗ + 8-ФЗ, ПП № 2334 (ПОС), КоАП ст. 5.59/5.39/5.63"],
            ["Раздел 5", "Блок Б. Функция 2 — ГИС и ЕРВК (Рисунок 4)", "248-ФЗ, руководство ЕРВК, 116-ФЗ + ПП № 604, № 861, № 1082, № 1363, 149/152-ФЗ"],
            ["Раздел 6", "Блок В. Функция 3 — Госуслуга по аттестации (Рисунок 5)", "ПП № 13, Приказ № 285 (100 поз.), конспект + 117-ФЗ, 35-ФЗ, № 256, № 459, НК РФ гл. 25.3"],
            ["Раздел 7", "Блок Г. Исторические, переходные акты и смежный маршрут ОПО", "ПП № 1365, Приказ № 140, маршрут ОПО → лицензия, правки 01.03.2027"],
            ["Раздел 8", "Сводная таблица и шкалы ключевых сроков (Рисунок 3)", "Быстрая рабочая памятка на каждый день"],
            ["Раздел 9", "Полный словарь терминов (73 термина)", "Понятные определения всех терминов и аббревиатур"],
            ["Раздел 10", "Итоговый проверочный тест (60 вопросов, А–Г)", "Проверка знаний по всем блокам и добавленным НПА"],
            ["Раздел 11", "Правильные ответы и правовые пояснения", "Таблица-ключ и обоснование каждого правильного варианта"],
        ],
        [1200, 4846, 3700], header_color=NAVY, font_size=8.5, bold_first=True
    ))

    out.append(callout(
        "Главные правовые находки при аудите вашего архива (обязательно прочитайте!)",
        [
            "1. Должностной регламент из архива относится к КАВКАЗСКОМУ управлению (г. Пятигорск, приказ № 251 от 28.06.2016) и правовому отделу («госуслуги не оказывает»). Ваше управление — СЕВЕРО-КАВКАЗСКОЕ (г. Краснодар, ул. Ставропольская, 4, приказ № 203 от 09.06.2026).",
            "2. Положение об аттестации, утверждённое ПП РФ от 25.10.2019 № 1365, утратило силу с 01.09.2023. Действует ПП РФ от 13.01.2023 № 13.",
            "3. Приказ Ростехнадзора № 140 (регистрация ОПО) с 01.03.2026 применяется лишь к переходным заявлениям; для новых заявлений действует ПП РФ от 03.09.2025 № 1363.",
            "4. Прежний перечень областей аттестации (Приказ № 334) заменён с 01.09.2024 Приказом № 285 (100 позиций, до 01.09.2030).",
            "5. Госпошлина за выдачу/направление выписки из протокола ТАК с 01.01.2025 составляет 2 000 ₽ (а не устаревшие 1 300 ₽!).",
            "6. Будущие правки с датой вступления в силу 01.03.2027 (ФЗ № 94-ФЗ, ПП РФ № 1182, основная часть ПП РФ № 790) нельзя применять до наступления этой даты!"
        ],
        border_color=RED, bg_color=TINT_RED, title_color=RED
    ))

    out.append(image_block(
        "rIdImg2", 2, "diagram_02_metrics_overview.png",
        2400, 1760, 17.0,
        "Рисунок 2. Количественные метрики нормативной базы, структуры 100 областей аттестации (Приказ № 285) и распределения 60 тестовых вопросов."
    ))

    # End portrait section 1, switch to landscape for diagram 1!
    out.append(para([run("", size=1)], before=0, after=0, line=100))
    out.append(f'<w:p><w:pPr>{sect_pr(landscape=False, title_pg=True, link_hf=True)}</w:pPr></w:p>')

    # ================== РАЗДЕЛ 2: ГЛАВНАЯ СХЕМА СВЯЗЕЙ (АЛЬБОМНЫЙ ЛИСТ) ==================
    out.append(para([
        run("Раздел 2. Главная схема связей: функционал → полные наименования всех НПА", size=14, bold=True, color=NAVY)
    ], before=0, after=50, line=260, keep_next=True, border_bottom=(BLUE, 12, 3)))
    out.append(image_block(
        "rIdImg1", 1, "diagram_01_structure.png",
        3400, 2360, 25.0,
        "Рисунок 1. Полная структура связей между функционалом главного специалиста-эксперта СКУ Ростехнадзора и всеми 31 нормативным правовым актом (с полными наименованиями и статусом)."
    ))
    # Switch back to portrait for Sections 3–11!
    out.append(f'<w:p><w:pPr>{sect_pr(landscape=True, title_pg=False, link_hf=True)}</w:pPr></w:p>')

    # ================== РАЗДЕЛЫ 3–7: БЛОКИ ДОКУМЕНТОВ ==================
    section_titles = {
        "0": "Раздел 3. Блок 0 — Общеобразовательные документы госслужбы и Ростехнадзора",
        "A": "Раздел 4. Блок А — Функция 1: Рассмотрение обращений граждан, органов власти и организаций",
        "B": "Раздел 5. Блок Б — Функция 2: Работа с ГИС, системами информатизации и ЕРВК",
        "C": "Раздел 6. Блок В — Функция 3: Государственная услуга по аттестации (ПБ, ГТС, электроэнергетика)",
        "D": "Раздел 7. Блок Г — Исторические, переходные акты и смежный маршрут ОПО → лицензия",
    }

    for idx_b, area in enumerate(FUNCTIONAL_AREAS):
        bid = area["id"]
        if idx_b > 0:
            out.append(page_break())
        out.append(h1(section_titles[bid], color=NAVY, before=0))
        out.append(callout(
            f"Содержание функционала ({area['code']})",
            [area["duty"], area["summary"]],
            border_color=area["color"].lstrip("#"),
            bg_color=area["bg"].lstrip("#"),
            title_color=area["color"].lstrip("#")
        ))

        if bid == "0":
            c = COMPARISONS["sku_vs_kavkaz"]
            out.append(h2(c["title"], color=AMBER))
            out.append(table(c["headers"], c["rows"], [2300, 3723, 3723], header_color=AMBER, font_size=8.4, bold_first=True))

        if bid == "A":
            c = COMPARISONS["incoming_modes"]
            out.append(h2(c["title"], color=GREEN))
            out.append(table(c["headers"], c["rows"], [2500, 2900, 1500, 2846], header_color=GREEN, font_size=8.3, bold_first=True))

        if bid == "B":
            out.append(image_block(
                "rIdImg4", 4, "diagram_04_ervk_opo_erknm.png",
                2440, 1720, 17.0,
                "Рисунок 4. Триада информационных систем (ГРОПО ↔ ЕРВК ↔ ЕРКНМ) и сравнение 4 классов опасности ОПО с 6 категориями риска."
            ))
            c1 = COMPARISONS["three_registries"]
            out.append(h2(c1["title"], color=BLUE))
            out.append(table(c1["headers"], c1["rows"], [1300, 2400, 3746, 2300], header_color=BLUE, font_size=8.3, bold_first=True))
            c2 = COMPARISONS["class_vs_risk"]
            out.append(h2(c2["title"], color=BLUE))
            out.append(table(c2["headers"], c2["rows"], [2200, 3773, 3773], header_color=NAVY, font_size=8.3, bold_first=True))

        if bid == "C":
            out.append(image_block(
                "rIdImg5", 5, "diagram_05_attestation_stack.png",
                2400, 1480, 17.0,
                "Рисунок 5. Пирамида нормативных актов аттестации, три вида комиссий (Приказ № 256) и актуальные госпошлины (с 01.01.2025)."
            ))
            c = COMPARISONS["three_attestation_laws"]
            out.append(h2(c["title"], color=PURPLE))
            out.append(table(c["headers"], c["rows"], [2146, 2550, 2500, 2550], header_color=PURPLE, font_size=8.1, bold_first=True))

        docs_here = [d for d in DOCUMENTS if d["block"] == bid]
        out.append(h2(f"Карточки документов блока ({len(docs_here)} поз.)", color=area["color"].lstrip("#")))
        for d in docs_here:
            out.append(doc_card(d, area["color"].lstrip("#")))

        if bid == "C":
            out.append(h2("Полная структура 100 позиций Приказа Ростехнадзора № 285 (по PDF из архива)", color=PURPLE))
            p_rows = [[x["group"], x["name"], str(x["count"]), x["range"], x["examples"]] for x in PRIKAZ_285_SUMMARY]
            p_rows.append(["ИТОГО", "Все области аттестации (действует с 01.09.2024 до 01.09.2030)", "100", "пп. 1–100", "90 промбез. + 5 ГТС + 5 электроэнерг."])
            out.append(table(
                ["Группа", "Раздел Перечня", "Поз.", "Пункты", "Примеры шифров"],
                p_rows, [850, 3200, 650, 1050, 3996], header_color=PURPLE, font_size=8.0, bold_first=True
            ))

        if bid == "D":
            out.append(callout(
                "Памятка по будущим изменениям с 1 марта 2027 года (НЕ применять до даты вступления!)",
                [
                    "• ФЗ от 09.04.2026 № 94-ФЗ — изменения в п. 1 ст. 14.1 116-ФЗ (готовность сварочного производства/работ и границы общей аттестации).",
                    "• ПП РФ от 17.09.2026 № 1182 — изменения в Положение об аттестации, утверждённое ПП РФ № 13.",
                    "• ПП РФ от 26.06.2026 № 790 — основная часть изменений в Положение о Ростехнадзоре (ПП РФ № 401)."
                ],
                border_color=AMBER, bg_color=TINT_AMBER, title_color="7C4A03"
            ))

    # ================== РАЗДЕЛ 8: СРОКИ И МЕТРИКИ ==================
    out.append(page_break())
    out.append(h1("Раздел 8. Сводная памятка по контрольным срокам, ставкам и цифрам", before=0))
    out.append(image_block(
        "rIdImg3", 3, "diagram_03_deadlines_timeline.png",
        2400, 1520, 17.0,
        "Рисунок 3. Три параллельные шкалы контрольных сроков: обращения (59-ФЗ), госуслуга аттестации (Приказ № 459) и контроль/ЕРВК (248-ФЗ)."
    ))
    block_names = {"A": "Блок А", "B": "Блок Б", "C": "Блок В"}
    d_rows = [[block_names.get(x["block"], x["block"]), x["label"], x["value"], x["basis"], x["note"]] for x in DEADLINES_CHEATSHEET]
    out.append(table(
        ["Блок", "Показатель / действие", "Срок / значение", "Нормативная основа", "Пояснение"],
        d_rows, [800, 2900, 1300, 2246, 2500], header_color=NAVY, font_size=8.0, bold_first=True
    ))

    # ================== РАЗДЕЛ 9: СЛОВАРЬ ТЕРМИНОВ ==================
    out.append(page_break())
    out.append(h1(f"Раздел 9. Словарь терминов и понятий ({len(GLOSSARY)} позиций)", before=0))
    out.append(para([run(
        "Ниже простым языком раскрыты все ключевые термины, аббревиатуры и правовые категории, встречающиеся в предоставленных документах и добавленных нормативных актах, сгруппированные по функциональным блокам.",
        size=9.3, color=SLATE
    )], after=90))
    for area in FUNCTIONAL_AREAS:
        items = [(t, d) for (t, cat, d) in GLOSSARY if cat == area["id"]]
        if not items:
            continue
        out.append(h2(f"{area['code']}. {area['short']} ({len(items)} терм.)", color=area["color"].lstrip("#")))
        out.append(table(
            ["Термин / аббревиатура", "Понятное объяснение"],
            [[t, d] for t, d in items],
            [2900, 6846], header_color=area["color"].lstrip("#"), font_size=8.3, bold_first=True
        ))

    # ================== РАЗДЕЛ 10: ИТОГОВЫЙ ТЕСТ (60 ВОПРОСОВ) ==================
    out.append(page_break())
    out.append(h1("Раздел 10. Итоговый проверочный тест (60 вопросов)", before=0))
    out.append(callout(
        "Инструкция по прохождению теста",
        [
            "• В каждом вопросе ровно ОДИН правильный ответ (буквы А, Б, В, Г распределены строго равномерно: по 15 правильных ответов на каждую букву).",
            "• Тест охватывает все 5 блоков: Блок 0 (вопросы 1–12), Блок А (13–24), Блок Б (25–38), Блок В (39–54), Блок Г (55–60).",
            "• Метки: [ДОБ. НПА] — вопрос по дополнительно включённому нами документу (19 вопр.); [ЛОВУШКА] — вопрос на типичное разграничение или ошибку (28 вопр.).",
            "• Ориентир сдачи (по аналогии с ПП РФ № 13): не менее 90% верных ответов (54 из 60). Правильные ответы с пояснениями даны в Разделе 11!"
        ],
        border_color=BLUE, bg_color=TINT_BLUE, title_color=NAVY
    ))

    letters = ["А", "Б", "В", "Г"]
    cur_block = None
    for q in QUIZ:
        if q["block"] != cur_block:
            cur_block = q["block"]
            area = next(a for a in FUNCTIONAL_AREAS if a["id"] == cur_block)
            cnt_b = sum(1 for x in QUIZ if x["block"] == cur_block)
            out.append(h2(f"{area['code']}. {area['title']} ({cnt_b} вопр.)", color=area["color"].lstrip("#"), before=150))
        tags = []
        if q["added_doc"]:
            tags.append("[ДОБ. НПА]")
        if q["trap"]:
            tags.append("[ЛОВУШКА]")
        tag_str = ("  " + " ".join(tags)) if tags else ""
        # Wrap question + 4 options in a single cantSplit borderless mini-table so a question never splits across pages!
        qps = [para([
            run(f"Вопрос {q['id']}. ", size=9.4, bold=True, color=NAVY),
            run(q["q"], size=9.4, bold=True, color="1E293B"),
            run(tag_str, size=8.0, bold=True, color=AMBER if tags else MUTED)
        ], before=0, after=38, line=230)]
        for idx_o, opt in enumerate(q["options"]):
            qps.append(para([
                run(f"{letters[idx_o]}) ", size=9.0, bold=True, color=BLUE),
                run(opt, size=9.0, color="1E293B")
            ], before=0, after=22, line=220, left_indent=240))
        out.append(
            '<w:tbl><w:tblPr><w:tblW w:w="9746" w:type="dxa"/>'
            '<w:tblBorders><w:top w:val="none"/><w:left w:val="single" w:sz="8" w:space="0" w:color="DCE5F0"/>'
            '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="E8EEF5"/><w:right w:val="none"/></w:tblBorders>'
            '<w:tblCellMar><w:top w:w="65" w:type="dxa"/><w:left w:w="130" w:type="dxa"/>'
            '<w:bottom w:w="65" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr>'
            '<w:tblGrid><w:gridCol w:w="9746"/></w:tblGrid>'
            '<w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc><w:tcPr><w:tcW w:w="9746" w:type="dxa"/></w:tcPr>'
            + "".join(qps) + '</w:tc></w:tr></w:tbl>'
            + para([run("", size=3)], after=30, line=100)
        )

    # ================== РАЗДЕЛ 11: ОТВЕТЫ И ПОЯСНЕНИЯ ==================
    out.append(page_break())
    out.append(h1("Раздел 11. Правильные ответы и подробные пояснения к тесту", before=0))
    out.append(h2("11.1. Сводная таблица-ключ (вопросы 1–60)"))
    key_rows = []
    for i in range(0, 60, 10):
        chunk = QUIZ[i:i+10]
        key_rows.append([f"{q['id']}: {letters[q['answer']]}" for q in chunk])
    out.append(table(
        [f"К{i+1}" for i in range(10)],
        key_rows, [975]*6 + [974]*4, header_color=GREEN, font_size=8.6
    ))

    out.append(h2("11.2. Полный разбор каждого вопроса со ссылкой на НПА"))
    exp_rows = []
    for q in QUIZ:
        exp_rows.append([
            str(q["id"]),
            letters[q["answer"]],
            q["options"][q["answer"]],
            f"{q['exp']} (Норма: {q['ref']})"
        ])
    out.append(table(
        ["№", "Отв.", "Правильный вариант", "Пояснение и нормативная ссылка"],
        exp_rows, [520, 580, 3100, 5546], header_color=NAVY, font_size=7.9, bold_first=True
    ))

    out.append(callout(
        "Заключение",
        "Для регулярного самоконтроля откройте интерактивный сайт-тренажёр (файл index.html в той же папке): в нём доступны мгновенная проверка ответов, симулятор экзамена ЕПТ (20 вопросов / 20 минут / проходной балл 18 из 20), автоматический сбор допущенных ошибок, поиск по словарю из 73 терминов, интерактивная схема связей и калькулятор госпошлины.",
        border_color=GREEN, bg_color=TINT_GREEN, title_color=GREEN
    ))

    # Final portrait section properties
    out.append(sect_pr(landscape=False, title_pg=False, link_hf=True))
    return "".join(out)

def build_docx():
    now_iso = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="png" ContentType="image/png"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>
  <Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
  <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
</Types>"""

    root_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
</Relationships>"""

    doc_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
  <Relationship Id="rIdHdr" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>
  <Relationship Id="rIdFtr" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>
  <Relationship Id="rIdImg1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image1.png"/>
  <Relationship Id="rIdImg2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image2.png"/>
  <Relationship Id="rIdImg3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image3.png"/>
  <Relationship Id="rIdImg4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image4.png"/>
  <Relationship Id="rIdImg5" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image5.png"/>
</Relationships>"""

    styles_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault><w:rPr>
      <w:rFonts w:ascii="{FONT}" w:hAnsi="{FONT}" w:cs="{FONT}" w:eastAsia="{FONT}"/>
      <w:sz w:val="19"/><w:szCs w:val="19"/><w:color w:val="1E293B"/><w:lang w:val="ru-RU"/>
    </w:rPr></w:rPrDefault>
    <w:pPrDefault><w:pPr><w:spacing w:after="60" w:line="240" w:lineRule="auto"/></w:pPr></w:pPrDefault>
  </w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>
</w:styles>"""

    header_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:p><w:pPr><w:pBdr><w:bottom w:val="single" w:sz="4" w:space="3" w:color="CBD5E1"/></w:pBdr>
  <w:jc w:val="right"/><w:spacing w:after="40"/></w:pPr>
  {run("Северо-Кавказское управление Ростехнадзора  ·  Учебное пособие и тест (19.12.2026)", size=7.8, color="64748B")}
  </w:p>
</w:hdr>"""

    footer_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:p><w:pPr><w:pBdr><w:top w:val="single" w:sz="4" w:space="3" w:color="CBD5E1"/></w:pBdr>
  <w:jc w:val="center"/><w:spacing w:before="40"/></w:pPr>
  {run("Страница ", size=8.0, color="64748B")}
  <w:r>{rpr(8.0, True, False, "1E3A5F")}<w:fldChar w:fldCharType="begin"/></w:r>
  <w:r>{rpr(8.0, True, False, "1E3A5F")}<w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>
  <w:r>{rpr(8.0, True, False, "1E3A5F")}<w:fldChar w:fldCharType="separate"/></w:r>
  <w:r>{rpr(8.0, True, False, "1E3A5F")}<w:t>1</w:t></w:r>
  <w:r>{rpr(8.0, True, False, "1E3A5F")}<w:fldChar w:fldCharType="end"/></w:r>
  {run(" из ", size=8.0, color="64748B")}
  <w:r>{rpr(8.0, True, False, "1E3A5F")}<w:fldChar w:fldCharType="begin"/></w:r>
  <w:r>{rpr(8.0, True, False, "1E3A5F")}<w:instrText xml:space="preserve"> NUMPAGES </w:instrText></w:r>
  <w:r>{rpr(8.0, True, False, "1E3A5F")}<w:fldChar w:fldCharType="separate"/></w:r>
  <w:r>{rpr(8.0, True, False, "1E3A5F")}<w:t>1</w:t></w:r>
  <w:r>{rpr(8.0, True, False, "1E3A5F")}<w:fldChar w:fldCharType="end"/></w:r>
  </w:p>
</w:ftr>"""

    core_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"
  xmlns:dc="http://purl.org/dc/elements/1.1/"
  xmlns:dcterms="http://purl.org/dc/terms/"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:title>Учебное пособие и проверочный тест — СКУ Ростехнадзора</dc:title>
  <dc:creator>Antigravity</dc:creator>
  <dc:description>Нормативная база главного специалиста-эксперта Северо-Кавказского управления Ростехнадзора, схемы, словарь (73 термина) и тест (60 вопросов с ответами).</dc:description>
  <dcterms:created xsi:type="dcterms:W3CDTF">{now_iso}</dcterms:created>
  <dcterms:modified xsi:type="dcterms:W3CDTF">{now_iso}</dcterms:modified>
</cp:coreProperties>"""

    body_xml = build_body()
    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
        'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing">'
        f'<w:body>{body_xml}</w:body></w:document>'
    )

    imgs = [
        ("word/media/image1.png", os.path.join(DIAG, "diagram_01_structure.png")),
        ("word/media/image2.png", os.path.join(DIAG, "diagram_02_metrics_overview.png")),
        ("word/media/image3.png", os.path.join(DIAG, "diagram_03_deadlines_timeline.png")),
        ("word/media/image4.png", os.path.join(DIAG, "diagram_04_ervk_opo_erknm.png")),
        ("word/media/image5.png", os.path.join(DIAG, "diagram_05_attestation_stack.png")),
    ]

    with zipfile.ZipFile(OUT_DOCX, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", root_rels)
        z.writestr("docProps/core.xml", core_xml)
        z.writestr("word/document.xml", document_xml)
        z.writestr("word/_rels/document.xml.rels", doc_rels)
        z.writestr("word/styles.xml", styles_xml)
        z.writestr("word/header1.xml", header_xml)
        z.writestr("word/footer1.xml", footer_xml)
        for arcname, fpath in imgs:
            z.write(fpath, arcname)

    # Validate XML well-formedness inside the generated DOCX
    import xml.etree.ElementTree as ET
    with zipfile.ZipFile(OUT_DOCX, "r") as z:
        for name in z.namelist():
            if name.endswith(".xml") or name.endswith(".rels"):
                ET.fromstring(z.read(name))
    print(f"SUCCESS: {OUT_DOCX} ({os.path.getsize(OUT_DOCX):,} bytes) — all XML validated!")

if __name__ == "__main__":
    build_docx()
