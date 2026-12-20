# -*- coding: utf-8 -*-
"""Генератор 5 высококачественных инфографик/схем (HTML/SVG → PNG 2x через headless Chrome)."""
import os
import subprocess
import sys

BASE = "/Users/aibook/.gemini/antigravity/scratch/rostehnadzor-study-site"
DIAG_DIR = os.path.join(BASE, "diagrams")
os.makedirs(DIAG_DIR, exist_ok=True)
sys.path.insert(0, BASE)

from data_docs import FUNCTIONAL_AREAS, DOCUMENTS, PRIKAZ_285_SUMMARY
from data_quiz import QUIZ

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS_COMMON = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: -apple-system, "SF Pro Text", "Helvetica Neue", Arial, sans-serif;
  background: #ffffff;
  color: #162436;
  padding: 28px;
}
.canvas {
  background: #ffffff;
  border: 1.5px solid #dbe3ee;
  border-radius: 16px;
  padding: 26px 30px;
}
.kicker {
  font-size: 11px; font-weight: 700; letter-spacing: 0.08em;
  text-transform: uppercase; color: #1d5b96; margin-bottom: 6px;
}
h1 { font-size: 22px; font-weight: 800; color: #0f2744; line-height: 1.25; }
.subtitle { font-size: 12.5px; color: #52657a; margin-top: 5px; margin-bottom: 18px; }
.legend { display: flex; flex-wrap: wrap; gap: 16px; margin-bottom: 18px; font-size: 11.5px; color: #33475b; }
.legend span { display: inline-flex; align-items: center; gap: 6px; }
.dot { width: 11px; height: 11px; border-radius: 3px; display: inline-block; }
.footer { margin-top: 16px; padding-top: 10px; border-top: 1px solid #e6ecf3; display: flex; justify-content: space-between; font-size: 10.5px; color: #6c7f93; }
"""

def badge_style(doc):
    if doc["status"] == "repealed":
        return "background:#fef2f2;border-color:#d92d20;color:#7a271a;", "УТР. СИЛУ", "#b42318"
    if doc["status"] == "transitional":
        return "background:#fff8eb;border-color:#d97706;color:#7c4a03;", "ПЕРЕХОДНЫЙ", "#b76e00"
    if doc["status"] == "warning":
        return "background:#fff8eb;border-color:#d97706;color:#7c4a03;", "ОБРАЗЕЦ (КАВК. УПР.)", "#b76e00"
    if doc["source"] == "added":
        return "background:#f0f9ff;border-color:#0284c7;color:#0c4a6e;", "ДОБАВЛЕН НАМИ", "#0369a1"
    return "background:#f4f8f6;border-color:#0e7c5b;color:#0a4d39;", "ИЗ АРХИВА", "#0e7c5b"

def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def make_diagram_1():
    """Главная схема связей: функционал → полные наименования всех НПА."""
    cols = ["0", "A", "B", "C", "D"]
    col_cards = []
    for cid in cols:
        area = next(a for a in FUNCTIONAL_AREAS if a["id"] == cid)
        docs = [d for d in DOCUMENTS if d["block"] == cid]
        items_html = []
        for d in docs:
            st, tag, tcol = badge_style(d)
            items_html.append(f"""
            <div class="doc-card" style="{st}">
              <div class="doc-top">
                <span class="doc-short">{esc(d['short_name'])}</span>
                <span class="doc-tag" style="background:{tcol};">{tag}</span>
              </div>
              <div class="doc-full">{esc(d['full_name'])}</div>
            </div>""")
        col_cards.append(f"""
        <div class="col">
          <div class="col-head" style="background:{area['color']};">
            <div class="col-code">{esc(area['code'])}</div>
            <div class="col-title">{esc(area['short'])}</div>
            <div class="col-cnt">{len(docs)} док.</div>
          </div>
          <div class="col-body">{''.join(items_html)}</div>
        </div>""")

    html = f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><style>
    {CSS_COMMON}
    body {{ width: 1700px; padding: 20px; }}
    .hub {{
      margin: 0 auto 0; max-width: 1120px;
      background: linear-gradient(135deg, #0f2744 0%, #1d5b96 100%);
      color: #fff; border-radius: 14px; padding: 16px 24px; text-align: center;
      box-shadow: 0 6px 18px rgba(15,39,68,0.14);
    }}
    .hub-k {{ font-size: 11px; letter-spacing: .09em; text-transform: uppercase; opacity: .82; font-weight: 700; }}
    .hub-t {{ font-size: 19px; font-weight: 800; margin-top: 4px; }}
    .hub-s {{ font-size: 12px; opacity: .9; margin-top: 5px; }}
    .tree-svg {{ width: 100%; height: 48px; display: block; }}
    .grid {{ display: grid; grid-template-columns: 1.08fr 0.92fr 1.08fr 1.08fr 0.86fr; gap: 12px; align-items: start; }}
    .col {{ border: 1.2px solid #d5dfec; border-radius: 12px; overflow: hidden; background: #f8fafd; }}
    .col-head {{ color: #fff; padding: 10px 12px; position: relative; }}
    .col-code {{ font-size: 10.5px; font-weight: 700; opacity: .88; text-transform: uppercase; letter-spacing: .06em; }}
    .col-title {{ font-size: 14px; font-weight: 800; margin-top: 2px; }}
    .col-cnt {{ position: absolute; right: 10px; top: 10px; font-size: 10px; font-weight: 700; background: rgba(255,255,255,.22); padding: 2px 7px; border-radius: 99px; }}
    .col-body {{ padding: 8px; display: flex; flex-direction: column; gap: 7px; }}
    .doc-card {{ border: 1px solid; border-left-width: 4px; border-radius: 8px; padding: 7px 9px; }}
    .doc-top {{ display: flex; justify-content: space-between; align-items: center; gap: 6px; margin-bottom: 3px; }}
    .doc-short {{ font-size: 11px; font-weight: 800; }}
    .doc-tag {{ font-size: 8.2px; font-weight: 700; color: #fff; padding: 1.5px 5px; border-radius: 4px; white-space: nowrap; letter-spacing: .03em; }}
    .doc-full {{ font-size: 9.2px; line-height: 1.32; color: #26384d; }}
    .cross {{ margin-top: 14px; background: #f1f5fa; border: 1px dashed #93abc7; border-radius: 10px; padding: 9px 14px; font-size: 10.5px; color: #1e3a5f; display: flex; flex-wrap: wrap; gap: 18px; }}
    .cross b {{ color: #0f2744; }}
    </style></head><body>
    <div class="canvas">
      <div class="kicker">Рисунок 1 · Главная архитектурная схема связей нормативной базы</div>
      <h1>Структура связей: функционал главного специалиста-эксперта СКУ Ростехнадзора → полные наименования НПА</h1>
      <div class="subtitle">Объединяет все 16 предоставленных документов (15 DOCX + 1 PDF) и 15 дополнительно включённых нормативных правовых актов (всего 31 позиция)</div>
      <div class="legend">
        <span><i class="dot" style="background:#0e7c5b;"></i>Из архива пользователя (действует / справочно)</span>
        <span><i class="dot" style="background:#0369a1;"></i>Добавлен нами для раскрытия функционала</span>
        <span><i class="dot" style="background:#b76e00;"></i>Переходный / образец другого управления</span>
        <span><i class="dot" style="background:#b42318;"></i>Положение утратило силу (архив)</span>
      </div>
      <div class="hub">
        <div class="hub-k">Северо-Кавказское управление Ростехнадзора · Краснодар, ул. Ставропольская, 4 · Приказ № 203</div>
        <div class="hub-t">Главный специалист-эксперт (категория «специалисты», старшая группа)</div>
        <div class="hub-s">3 ключевые функции: (А) Рассмотрение обращений · (Б) ГИС и ЕРВК · (В) Госуслуга по аттестации (ПБ, ГТС, электроэнергетика)</div>
      </div>
      <svg class="tree-svg" viewBox="0 0 1640 48" preserveAspectRatio="none">
        <line x1="820" y1="0" x2="820" y2="20" stroke="#1d5b96" stroke-width="2.5"/>
        <line x1="170" y1="20" x2="1485" y2="20" stroke="#1d5b96" stroke-width="2.5"/>
        <line x1="170" y1="20" x2="170" y2="48" stroke="#1e3a5f" stroke-width="2.5"/>
        <line x1="505" y1="20" x2="505" y2="48" stroke="#0e7c5b" stroke-width="2.5"/>
        <line x1="830" y1="20" x2="830" y2="48" stroke="#1d5b96" stroke-width="2.5"/>
        <line x1="1180" y1="20" x2="1180" y2="48" stroke="#7c3aed" stroke-width="2.5"/>
        <line x1="1485" y1="20" x2="1485" y2="48" stroke="#b76e00" stroke-width="2.5"/>
        <circle cx="820" cy="20" r="4" fill="#1d5b96"/>
      </svg>
      <div class="grid">{''.join(col_cards)}</div>
      <div class="cross">
        <span><b>Сквозные связи между блоками:</b></span>
        <span>• Приказ № 271 (Блок 0) → разд. XII работает в <b>Блоке А</b>, разд. IX регулирует ЦА ↔ ТО</span>
        <span>• 116-ФЗ (Блок Б) → ст. 14.1 служит базой промбезопасности в <b>Блоке В</b> и идентификации в <b>Блоке Г</b></span>
        <span>• 248-ФЗ (Блок Б) → гл. 9 (досудебное обжалование) отделяется от 59-ФЗ в <b>Блоке А</b></span>
        <span>• ПП РФ № 1363 (Блок Б) → заменил на практике Приказ № 140 (<b>Блок Г</b>) с 01.03.2026</span>
      </div>
      <div class="footer">
        <span>Актуальность проверки нормативной базы: 19 декабря 2026 г.</span>
        <span>Учебное пособие · Северо-Кавказское управление Ростехнадзора</span>
      </div>
    </div></body></html>"""
    return html, 1700, 1180

def make_diagram_2():
    """Дашборд метрик: документы по блокам, статусы, 100 областей № 285, 60 вопросов."""
    blocks = ["0", "A", "B", "C", "D"]
    labels = {"0": "Блок 0\nОбщие", "A": "Блок А\nОбращения", "B": "Блок Б\nГИС/ЕРВК", "C": "Блок В\nАттестация", "D": "Блок Г\nПерех."}
    user_cnt = [sum(1 for d in DOCUMENTS if d["block"]==b and d["source"]=="user") for b in blocks]
    add_cnt = [sum(1 for d in DOCUMENTS if d["block"]==b and d["source"]=="added") for b in blocks]
    q_cnt = [sum(1 for q in QUIZ if q["block"]==b) for b in blocks]

    # Stacked bar SVG for documents
    max_d = max(u+a for u, a in zip(user_cnt, add_cnt))
    bars_svg = []
    for i, b in enumerate(blocks):
        x = 55 + i * 82
        hu = user_cnt[i] / max_d * 145
        ha = add_cnt[i] / max_d * 145
        yu = 175 - hu
        ya = yu - ha
        bars_svg.append(f'<rect x="{x}" y="{yu:.1f}" width="46" height="{hu:.1f}" rx="3" fill="#0e7c5b"/>')
        if ha > 0:
            bars_svg.append(f'<rect x="{x}" y="{ya:.1f}" width="46" height="{ha:.1f}" rx="3" fill="#0284c7"/>')
        bars_svg.append(f'<text x="{x+23}" y="{ya-6:.1f}" text-anchor="middle" font-size="12" font-weight="800" fill="#0f2744">{user_cnt[i]+add_cnt[i]}</text>')
        if user_cnt[i] >= 1:
            bars_svg.append(f'<text x="{x+23}" y="{yu+hu/2+4:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#fff">{user_cnt[i]}</text>')
        if add_cnt[i] >= 1:
            bars_svg.append(f'<text x="{x+23}" y="{ya+ha/2+4:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#fff">{add_cnt[i]}</text>')
        l1, l2 = labels[b].split("\n")
        bars_svg.append(f'<text x="{x+23}" y="194" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1e3a5f">{l1}</text>')
        bars_svg.append(f'<text x="{x+23}" y="207" text-anchor="middle" font-size="9.5" fill="#52657a">{l2}</text>')

    # Horizontal bar for Prikaz 285 groups
    p_rows = []
    for i, item in enumerate(PRIKAZ_285_SUMMARY):
        w = item["count"] / 19 * 250
        col = "#7c3aed" if item["group"] in ("В",) else ("#0284c7" if item["group"]=="Г" else ("#0f2744" if item["group"]=="А" else "#1d5b96"))
        short_lbl = item["group"] + " — " + item["name"][:34] + ("…" if len(item["name"])>34 else "")
        p_rows.append(f"""
        <div class="hbar-row">
          <div class="hbar-lbl">{esc(short_lbl)}</div>
          <div class="hbar-track"><div class="hbar-fill" style="width:{w:.1f}px;background:{col};"></div></div>
          <div class="hbar-val">{item['count']}</div>
        </div>""")

    # Quiz bars
    q_svg = []
    q_colors = ["#1e3a5f", "#0e7c5b", "#1d5b96", "#7c3aed", "#b76e00"]
    for i, b in enumerate(blocks):
        x = 45 + i * 84
        h = q_cnt[i] / 16 * 125
        y = 148 - h
        q_svg.append(f'<rect x="{x}" y="{y:.1f}" width="48" height="{h:.1f}" rx="4" fill="{q_colors[i]}"/>')
        q_svg.append(f'<text x="{x+24}" y="{y-6:.1f}" text-anchor="middle" font-size="12" font-weight="800" fill="#0f2744">{q_cnt[i]}</text>')
        l1, l2 = labels[b].split("\n")
        q_svg.append(f'<text x="{x+24}" y="167" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1e3a5f">{l1}</text>')
        q_svg.append(f'<text x="{x+24}" y="180" text-anchor="middle" font-size="9.5" fill="#52657a">{l2}</text>')

    html = f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><style>
    {CSS_COMMON}
    body {{ width: 1200px; padding: 20px; }}
    .kpi-row {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; margin-bottom: 18px; }}
    .kpi {{ background: #f4f7fb; border: 1px solid #d7e2ef; border-radius: 12px; padding: 12px 14px; border-top: 4px solid #1d5b96; }}
    .kpi-v {{ font-size: 26px; font-weight: 800; color: #0f2744; line-height: 1.1; }}
    .kpi-l {{ font-size: 11px; color: #52657a; margin-top: 4px; font-weight: 600; }}
    .cols {{ display: grid; grid-template-columns: 1fr 1.15fr; gap: 16px; }}
    .card {{ border: 1px solid #dce5f0; border-radius: 12px; padding: 14px 16px; background: #fff; }}
    .card h2 {{ font-size: 13.5px; font-weight: 800; color: #0f2744; margin-bottom: 4px; }}
    .card .cap {{ font-size: 10.5px; color: #64748b; margin-bottom: 10px; }}
    .left-stack {{ display: flex; flex-direction: column; gap: 14px; }}
    .hbar-row {{ display: grid; grid-template-columns: 245px 252px 26px; align-items: center; gap: 8px; margin-bottom: 6.5px; font-size: 10px; }}
    .hbar-lbl {{ color: #243b53; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
    .hbar-track {{ height: 12px; background: #edf2f7; border-radius: 4px; overflow: hidden; }}
    .hbar-fill {{ height: 100%; border-radius: 4px; }}
    .hbar-val {{ text-align: right; font-weight: 800; color: #0f2744; }}
    .sum-pill {{ margin-top: 10px; background: #f3effe; border: 1px solid #d5c5fc; color: #4c1d95; padding: 8px 10px; border-radius: 8px; font-size: 10.5px; font-weight: 700; display:flex; justify-content: space-between; }}
    </style></head><body>
    <div class="canvas">
      <div class="kicker">Рисунок 2 · Количественные метрики учебного пособия</div>
      <h1>Дашборд нормативной базы, областей аттестации и тестового банка</h1>
      <div class="subtitle">Сводка по предоставленным документам, добавленным НПА, структуре Приказа № 285 и распределению 60 экзаменационных вопросов</div>
      <div class="kpi-row">
        <div class="kpi" style="border-top-color:#0e7c5b;"><div class="kpi-v">16</div><div class="kpi-l">Документов из архива (15 DOCX + 1 PDF)</div></div>
        <div class="kpi" style="border-top-color:#0284c7;"><div class="kpi-v">15</div><div class="kpi-l">Добавленных нами НПА (пробелы закрыты)</div></div>
        <div class="kpi" style="border-top-color:#7c3aed;"><div class="kpi-v">100</div><div class="kpi-l">Областей аттестации (Приказ № 285)</div></div>
        <div class="kpi" style="border-top-color:#b76e00;"><div class="kpi-v">73</div><div class="kpi-l">Термина в словаре с пояснениями</div></div>
        <div class="kpi" style="border-top-color:#1d5b96;"><div class="kpi-v">60</div><div class="kpi-l">Тестовых вопросов (А/Б/В/Г = 15/15/15/15)</div></div>
      </div>
      <div class="cols">
        <div class="left-stack">
          <div class="card">
            <h2>Документы по функциональным блокам (всего 31)</h2>
            <div class="cap"><span style="color:#0e7c5b;font-weight:700;">■ Из архива (16)</span> &nbsp;&nbsp; <span style="color:#0284c7;font-weight:700;">■ Добавлены нами (15)</span></div>
            <svg width="470" height="218" viewBox="0 0 470 218">
              <line x1="34" y1="175" x2="455" y2="175" stroke="#cbd5e1" stroke-width="1.5"/>
              <line x1="34" y1="30" x2="34" y2="175" stroke="#cbd5e1" stroke-width="1"/>
              {''.join(bars_svg)}
            </svg>
          </div>
          <div class="card">
            <h2>Тестовые вопросы по блокам (всего 60)</h2>
            <div class="cap">Включая 19 вопросов по добавленным НПА и 28 вопросов-«ловушек» на разграничения</div>
            <svg width="470" height="190" viewBox="0 0 470 190">
              <line x1="28" y1="148" x2="455" y2="148" stroke="#cbd5e1" stroke-width="1.5"/>
              {''.join(q_svg)}
            </svg>
          </div>
        </div>
        <div class="card">
          <h2>Распределение 100 позиций Приказа Ростехнадзора № 285</h2>
          <div class="cap">Проверено по полному тексту PDF (срок действия: 01.09.2024 – 01.09.2030)</div>
          {''.join(p_rows)}
          <div class="sum-pill">
            <span>А (общие): 1 &nbsp;|&nbsp; Б (отраслевые ПБ): 89</span>
            <span>В (ГТС): 5 &nbsp;|&nbsp; Г (электроэнерг.): 5</span>
          </div>
        </div>
      </div>
      <div class="footer">
        <span>Источник: нормативные материалы СКУ Ростехнадзора и PDF Приказа № 285</span>
        <span>Актуальность: 19 декабря 2026 г.</span>
      </div>
    </div></body></html>"""
    return html, 1200, 880

def make_diagram_3():
    """Три параллельные шкалы сроков: 59-ФЗ, Приказ № 459, 248-ФЗ."""
    def lane(title, color, bg, note, steps):
        nodes = []
        n = len(steps)
        for i, (num, top, sub) in enumerate(steps):
            arr = '<div class="arr">→</div>' if i < n-1 else ''
            nodes.append(f"""
            <div class="step" style="border-top:4px solid {color};">
              <div class="step-num" style="color:{color};">{esc(num)}</div>
              <div class="step-top">{esc(top)}</div>
              <div class="step-sub">{esc(sub)}</div>
            </div>{arr}""")
        return f"""
        <div class="lane" style="background:{bg};border-color:{color}44;">
          <div class="lane-h"><b style="color:{color};">{esc(title)}</b><span>{esc(note)}</span></div>
          <div class="steps">{''.join(nodes)}</div>
        </div>"""

    l1 = lane("1. ОБРАЩЕНИЯ ГРАЖДАН (ФЗ № 59-ФЗ + разд. XII Регламента № 271)", "#0e7c5b", "#f1f9f6",
              "«Дни» — календарные! При пересылке ЦА↔ТО первичная дата регистрации сохраняется.",
              [
                  ("День 0", "Поступление", "Официальный канал / ПОС (ЕПГУ с ЕСИА)"),
                  ("до 3 дн.", "Регистрация", "Ст. 8(2) 59-ФЗ; отсчёт срока от неё"),
                  ("до 7 дн.", "Переадресация", "Или копии в др. органы + уведомление"),
                  ("15 дн.", "Межвед. запрос", "Срок ответа др. органа (ст. 10 ч. 2)"),
                  ("до 30 дн.", "Ответ заявителю", "Общий срок по существу (п. 12.5)"),
                  ("до +30 дн.", "Продление", "Только искл. случай! Не автомат. 60 дн.")
              ])
    l2 = lane("2. ГОСУСЛУГА ПО АТТЕСТАЦИИ (Приказ № 459 + ПП РФ № 13 + НК РФ гл. 25.3)", "#7c3aed", "#f7f3ff",
              "Общий срок услуги — не более 30 календарных дней. Пошлина: 2 000 ₽ за выписку.",
              [
                  ("3 р.д.", "Проверка и ГИС ГМП", "Документы + факт оплаты пошлины"),
                  ("до 5 р.д.", "Допуск / отказ", "Уведомление заявителю (дата, место)"),
                  ("20 / 20 / 18", "Тестирование ЕПТ", "20 вопр., 20 мин., ≥18 верных (ТАК)"),
                  ("3 р.д.", "Протокол ТАК", "Исправления в протоколе запрещены"),
                  ("до 10 р.д.", "Выписка и реестр", "Отправка / запись в реестр аттест."),
                  ("15 р.д.", "Не забрали лично", "Выписка направляется почтой")
              ])
    l3 = lane("3. КОНТРОЛЬ, ЕРВК И ОБЖАЛОВАНИЕ (ФЗ № 248-ФЗ + ПП РФ № 861 / № 1082)", "#1d5b96", "#f1f6fc",
              "Не путать с 30-дневным сроком 59-ФЗ! Обжалование по гл. 9 248-ФЗ идёт отдельно.",
              [
                  ("5 дн.", "Обновление ЕРВК", "После вступления нового акта (УКЭП)"),
                  ("до 1 р.д.", "Инсп. визит", "Краткий, обычно без уведомления"),
                  ("до 10 р.д.", "Проверка", "Документарная или выездная"),
                  ("10 р.д.", "Жалоба на предп.", "Со дня получения предписания"),
                  ("30 к.д.", "Жалоба на реш.", "С момента, когда лицо узнало"),
                  ("15 / 5 р.д.", "Рассмотрение", "Обычная — 15 р.д.; риск — 5 р.д.")
              ])

    html = f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><style>
    {CSS_COMMON}
    body {{ width: 1200px; padding: 20px; }}
    .lane {{ border: 1.5px solid; border-radius: 12px; padding: 14px 16px; margin-bottom: 14px; }}
    .lane-h {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 11px; font-size: 12.5px; gap: 12px; }}
    .lane-h span {{ font-size: 10.5px; color: #475569; font-weight: 500; }}
    .steps {{ display: flex; align-items: stretch; gap: 6px; }}
    .step {{ flex: 1; background: #fff; border: 1px solid #d9e2ec; border-radius: 9px; padding: 10px 9px; text-align: center; }}
    .step-num {{ font-size: 17px; font-weight: 800; line-height: 1.1; }}
    .step-top {{ font-size: 11px; font-weight: 700; color: #0f2744; margin-top: 5px; }}
    .step-sub {{ font-size: 9.2px; color: #52657a; margin-top: 3px; line-height: 1.28; }}
    .arr {{ display: flex; align-items: center; color: #94a3b8; font-weight: 800; font-size: 16px; }}
    .note-box {{ background: #fff8eb; border: 1px solid #f5c976; border-left: 5px solid #d97706; border-radius: 8px; padding: 9px 14px; font-size: 11px; color: #6e4100; }}
    </style></head><body>
    <div class="canvas">
      <div class="kicker">Рисунок 3 · Визуальная памятка по ключевым срокам</div>
      <h1>Три шкалы контрольных сроков главного специалиста-эксперта</h1>
      <div class="subtitle">Все базовые сроки по обращениям, государственной услуге аттестации и контрольно-надзорному блоку с ЕРВК</div>
      {l1}{l2}{l3}
      <div class="note-box">
        <b>Дополнительно запомните:</b> запрос информации по 8-ФЗ — 30 дн. (отсрочка до +15 дн., уведомление за 7 дн.); отчёт о производственном контроле на ОПО — до <b>1 апреля</b> ежегодно; внесение ЭПБ/декларации в реестр — <b>3 р.д.</b> (электронно) / <b>5 р.д.</b> (бумага); штраф по ст. 5.59 КоАП РФ — <b>5 000 – 10 000 ₽</b>.
      </div>
      <div class="footer">
        <span>Сокращения: дн. — календарные дни (если не оговорено иное), р.д. — рабочие дни, к.д. — календарные дни</span>
        <span>Актуальность: 19 декабря 2026 г.</span>
      </div>
    </div></body></html>"""
    return html, 1200, 760

def make_diagram_4():
    """Триада ГРОПО ↔ ЕРВК ↔ ЕРКНМ + сравнение 4 класса ОПО vs 6 категорий риска."""
    html = f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><style>
    {CSS_COMMON}
    body {{ width: 1200px; padding: 20px; }}
    .triad {{ display: grid; grid-template-columns: 1fr 44px 1fr 44px 1fr; align-items: stretch; gap: 6px; margin-bottom: 18px; }}
    .sys {{ border-radius: 12px; padding: 14px 16px; border: 1.5px solid; }}
    .sys-h {{ font-size: 17px; font-weight: 800; }}
    .sys-q {{ font-size: 11px; font-weight: 700; margin: 5px 0 8px; padding: 3px 8px; border-radius: 6px; display: inline-block; }}
    .sys ul {{ padding-left: 16px; font-size: 10.6px; line-height: 1.45; color: #243b53; }}
    .sys-ft {{ margin-top: 8px; font-size: 9.8px; font-weight: 700; opacity: .88; border-top: 1px solid rgba(0,0,0,.09); padding-top: 6px; }}
    .t-arr {{ display: flex; align-items: center; justify-content: center; font-size: 24px; font-weight: 800; color: #64748b; }}
    .cmp {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
    .cmp-box {{ border: 1.5px solid #dce5f0; border-radius: 12px; padding: 14px 16px; background: #fbfcfe; }}
    .cmp-box h2 {{ font-size: 14px; font-weight: 800; color: #0f2744; margin-bottom: 3px; }}
    .cmp-box .sub {{ font-size: 10.5px; color: #52657a; margin-bottom: 10px; }}
    .lvl {{ display: flex; align-items: center; justify-content: space-between; padding: 7px 11px; border-radius: 7px; margin-bottom: 6px; font-size: 11px; color: #fff; font-weight: 700; }}
    .lvl span:last-child {{ font-weight: 500; font-size: 10px; opacity: .94; }}
    .warn-strip {{ margin-top: 14px; background: #fef2f2; border: 1px solid #fecaca; border-left: 5px solid #b42318; border-radius: 8px; padding: 9px 14px; font-size: 11px; color: #7a271a; }}
    .roles {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 14px; }}
    .role {{ background: #f1f5fa; border: 1px solid #d5e0ec; border-radius: 8px; padding: 9px 12px; font-size: 10.5px; }}
    .role b {{ color: #0f2744; display: block; margin-bottom: 2px; font-size: 11px; }}
    </style></head><body>
    <div class="canvas">
      <div class="kicker">Рисунок 4 · Архитектура информационных систем (Блок Б)</div>
      <h1>Триада реестров: ГРОПО ↔ ЕРВК ↔ ЕРКНМ и две разные шкалы опасности</h1>
      <div class="subtitle">Чёткое разграничение систем информатизации и недопустимость подмены класса опасности ОПО категорией риска</div>
      <div class="triad">
        <div class="sys" style="background:#f0fdf4;border-color:#0e7c5b;">
          <div class="sys-h" style="color:#0a5c44;">ГРОПО</div>
          <div class="sys-q" style="background:#d1fae5;color:#065f46;">«Какие ОПО зарегистрированы?»</div>
          <ul>
            <li>Регистрационный номер и наименование ОПО</li>
            <li>Признаки опасности (прил. 1 к 116-ФЗ)</li>
            <li>Класс опасности ОПО (I–IV, прил. 2)</li>
            <li>Сведения об эксплуатирующей организации</li>
          </ul>
          <div class="sys-ft" style="color:#0a5c44;">Основа: 116-ФЗ · ПП РФ № 1363 (с 01.03.2026)</div>
        </div>
        <div class="t-arr">⇄</div>
        <div class="sys" style="background:#eff6ff;border-color:#1d5b96;">
          <div class="sys-h" style="color:#1e3a5f;">ЕРВК</div>
          <div class="sys-q" style="background:#dbeafe;color:#1e40af;">«Какой контроль и объекты?»</div>
          <ul>
            <li>Паспорт видов контроля и органов надзора</li>
            <li>Обязательные требования и проверочные листы</li>
            <li>Объекты контроля (неизменяемый ID)</li>
            <li>Категория риска (юрсила — ст. 24 248-ФЗ!)</li>
          </ul>
          <div class="sys-ft" style="color:#1e3a5f;">Основа: 248-ФЗ (ст. 17–18, 24) · ПП РФ № 861</div>
        </div>
        <div class="t-arr">⇄</div>
        <div class="sys" style="background:#f5f3ff;border-color:#7c3aed;">
          <div class="sys-h" style="color:#5b21b6;">ЕРКНМ</div>
          <div class="sys-q" style="background:#ede9fe;color:#5b21b6;">«Какое мероприятие проведено?»</div>
          <ul>
            <li>Конкретные проверки и профвизиты</li>
            <li>Предостережения, решения, акты, предписания</li>
            <li>Согласования с прокуратурой</li>
            <li>Удаление запрещено — только смена статуса</li>
          </ul>
          <div class="sys-ft" style="color:#5b21b6;">Основа: 248-ФЗ (ст. 19) · ПП РФ № 604</div>
        </div>
      </div>

      <div class="cmp">
        <div class="cmp-box">
          <h2>4 класса опасности ОПО (ФЗ № 116-ФЗ)</h2>
          <div class="sub">Характеризуют сам ОПО · Периодичность проверок по ПП РФ № 1082</div>
          <div class="lvl" style="background:#991b1b;"><span>I класс — чрезвычайно высокая</span><span>1×/год + постоянный надзор (добросов.: 1×/2 г.)</span></div>
          <div class="lvl" style="background:#c2410c;"><span>II класс — высокая</span><span>1×/год (добросов.: 1×/2 г.) + СУПБ</span></div>
          <div class="lvl" style="background:#b76e00;"><span>III класс — средняя</span><span>1×/3 года (добросов.: 1×/4 г.)</span></div>
          <div class="lvl" style="background:#0e7c5b;"><span>IV класс — низкая</span><span>Плановые выездные НЕ проводятся</span></div>
        </div>
        <div class="cmp-box">
          <h2>6 категорий риска (ФЗ № 248-ФЗ)</h2>
          <div class="sub">Характеризуют объект контроля · Юридически действуют после внесения в ЕРВК</div>
          <div class="lvl" style="background:#7f1d1d;"><span>1. Чрезвычайно высокий</span><span>1–2 план. мер./год</span></div>
          <div class="lvl" style="background:#b91c1c;"><span>2. Высокий</span><span>1 мер./2 г. или 1 обяз. профвизит/год</span></div>
          <div class="lvl" style="background:#d97706;"><span>3. Значительный</span><span>Обяз. профвизиты по спец. правилам</span></div>
          <div class="lvl" style="background:#ca8a04;"><span>4. Средний</span><span>По положению о виде контроля</span></div>
          <div class="lvl" style="background:#2563eb;"><span>5. Умеренный</span><span>По положению о виде контроля</span></div>
          <div class="lvl" style="background:#0e7c5b;"><span>6. Низкий</span><span>По умолчанию, если не отнесён в ЕРВК</span></div>
        </div>
      </div>
      <div class="roles">
        <div class="role"><b>Ростехнадзор (контрольный орган)</b>Вносит и актуализирует сведения, отвечает за полноту и достоверность, подписывает УКЭП.</div>
        <div class="role"><b>Минэкономразвития России (оператор)</b>Оператор ЕРВК, проверка отдельных сведений и методическое сопровождение.</div>
        <div class="role"><b>Минцифры России (техобеспечение)</b>Работа сайта, личных кабинетов, защита данных и межсистемная интеграция (0 ₽ за просмотр).</div>
      </div>
      <div class="warn-strip">
        <b>Важнейшее правило:</b> ОПО I класса опасности НЕ равно автоматически «чрезвычайно высокому риску» без применения критериев конкретного вида контроля! Индикатор риска ≠ доказательство нарушения.
      </div>
      <div class="footer">
        <span>Сопутствующие законы защиты данных: ФЗ № 149-ФЗ и ФЗ № 152-ФЗ (персональные учётные записи, ПДн)</span>
        <span>Актуальность: 19 декабря 2026 г.</span>
      </div>
    </div></body></html>"""
    return html, 1200, 790

def make_diagram_5():
    """Пирамида нормативной базы аттестации + распределение комиссий и пошлин."""
    html = f"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><style>
    {CSS_COMMON}
    body {{ width: 1200px; padding: 20px; }}
    .wrap {{ display: grid; grid-template-columns: 1.25fr 0.9fr; gap: 18px; }}
    .tier {{ border-radius: 10px; padding: 10px 14px; margin: 0 auto 8px; color: #fff; display: flex; justify-content: space-between; align-items: center; gap: 12px; }}
    .tier-l {{ font-size: 12.5px; font-weight: 800; }}
    .tier-r {{ font-size: 10px; opacity: .94; text-align: right; line-height: 1.3; }}
    .side-card {{ border: 1.5px solid #dce5f0; border-radius: 12px; padding: 13px 15px; background: #f8fafd; margin-bottom: 12px; }}
    .side-card h3 {{ font-size: 13px; font-weight: 800; color: #0f2744; margin-bottom: 8px; }}
    .fee-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }}
    .fee {{ background: #fff; border: 1px solid #d5c5fc; border-radius: 8px; padding: 9px 10px; text-align: center; }}
    .fee-v {{ font-size: 19px; font-weight: 800; color: #5b21b6; }}
    .fee-l {{ font-size: 9.8px; color: #33475b; margin-top: 2px; line-height: 1.25; }}
    .comm {{ background: #fff; border: 1px solid #d6e0ec; border-left: 4px solid #7c3aed; border-radius: 7px; padding: 7px 10px; margin-bottom: 7px; font-size: 10.5px; }}
    .comm b {{ color: #0f2744; }}
    .old-badge {{ margin-top: 8px; background: #fef2f2; border: 1px solid #fecaca; color: #7a271a; padding: 6px 9px; border-radius: 7px; font-size: 9.8px; font-weight: 600; }}
    .ept-bar {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }}
    .ept-item {{ background: #fff; border: 1px solid #cbd5e1; border-radius: 8px; padding: 8px; text-align: center; }}
    .ept-item b {{ display: block; font-size: 18px; color: #1d5b96; }}
    .ept-item span {{ font-size: 9.5px; color: #52657a; }}
    </style></head><body>
    <div class="canvas">
      <div class="kicker">Рисунок 5 · Нормативная система аттестации (Блок В)</div>
      <h1>Пирамида НПА аттестации: от федеральных законов до госпошлины</h1>
      <div class="subtitle">Каждый акт отвечает на свой вопрос — вместе они образуют единую процедуру госуслуги СКУ Ростехнадзора</div>
      <div class="wrap">
        <div style="padding-top:4px;">
          <div class="tier" style="width:90%;background:#0f2744;">
            <div class="tier-l">1. ФЗ №&nbsp;116-ФЗ · ФЗ №&nbsp;117-ФЗ · ФЗ №&nbsp;35-ФЗ</div>
            <div class="tier-r"><b>КТО и ПОЧЕМУ?</b><br/>ст. 14.1 (ОПО) · ст. 9.1 (ГТС) · ст. 28.1 (энергетика)</div>
          </div>
          <div class="tier" style="width:92%;background:#1e40af;">
            <div class="tier-l">2. Постановление Правительства РФ №&nbsp;13</div>
            <div class="tier-r"><b>КОГО и КАК?</b><br/>До 01.09.2029 · категории, ДПО, ЕПТ (взамен ПП №&nbsp;1365)</div>
          </div>
          <div class="tier" style="width:94%;background:#1d5b96;">
            <div class="tier-l">3. Приказ Ростехнадзора № 285 (PDF)</div>
            <div class="tier-r"><b>ПО КАКОЙ ОБЛАСТИ?</b><br/>100 кодов: А (1), Б (89), В (5), Г (5) · до 01.09.2030</div>
          </div>
          <div class="tier" style="width:96%;background:#5b21b6;">
            <div class="tier-l">4. Приказ Ростехнадзора № 256</div>
            <div class="tier-r"><b>КАК РАБОТАЕТ КОМИССИЯ?</b><br/>ЦАК, ТАК, комиссии орг., кворум 4/6, протокол</div>
          </div>
          <div class="tier" style="width:98%;background:#7c3aed;">
            <div class="tier-l">5. Приказ Ростехнадзора № 459 (Адмрегламент)</div>
            <div class="tier-r"><b>КАК ОКАЗАТЬ ГОСУСЛУГУ?</b><br/>Документы, ГИС ГМП, сроки 3→5→3→10 р.д., выписка</div>
          </div>
          <div class="tier" style="width:100%;background:#0e7c5b;">
            <div class="tier-l">6. НК РФ, глава 25.3 (ред. ФЗ № 176-ФЗ)</div>
            <div class="tier-r"><b>КАКУЮ ПОШЛИНУ ВЗИМАТЬ?</b><br/>пп. 72 п. 1 ст. 333.33 + п. 35 Приказа № 459</div>
          </div>
          <div class="old-badge">
            <b>Важно не перепутать:</b> с 01.03.2027 вступают в силу изменения по ФЗ № 94-ФЗ (сварка) и ПП РФ № 1182 (в ПП № 13). Приказ № 314 от 07.09.2026 касается деклараций ПБ и НЕ заменяет Приказ № 459!
          </div>
        </div>
        <div>
          <div class="side-card">
            <h3>Актуальные госпошлины (с 01.01.2025)</h3>
            <div class="fee-grid">
              <div class="fee"><div class="fee-v">2 000 ₽</div><div class="fee-l">Выдача / направление выписки из протокола ТАК</div></div>
              <div class="fee"><div class="fee-v">500 ₽</div><div class="fee-l">Изменение документа (перемена ФИО)</div></div>
              <div class="fee"><div class="fee-v">2 000 ₽</div><div class="fee-l">Выдача дубликата (при утрате)</div></div>
              <div class="fee"><div class="fee-v">650 ₽</div><div class="fee-l">Продление / возобновление (если предусм.)</div></div>
            </div>
            <div class="old-badge" style="margin-top:9px;">Устаревшие ставки <b>1 300 ₽</b> и <b>350 ₽</b> не применять! Неудача на тесте сама по себе не возвращает пошлину.</div>
          </div>
          <div class="side-card">
            <h3>Три вида комиссий (Приказ № 256)</h3>
            <div class="comm"><b>ТАК</b> (6 чел., кворум ≥ 4) — основная аттестация в СКУ Ростехнадзора.</div>
            <div class="comm"><b>ЦАК</b> (6 чел., кворум ≥ 4) — рассмотрение апелляций на решения ТАК.</div>
            <div class="comm"><b>Комиссия организации</b> — члены сами проходят аттестацию в ТАК.</div>
            <div class="ept-bar" style="margin-top:8px;">
              <div class="ept-item"><b>20</b><span>вопросов в ЕПТ</span></div>
              <div class="ept-item"><b>20 мин</b><span>на 1 область</span></div>
              <div class="ept-item"><b>≥ 18</b><span>проходной (90%)</span></div>
            </div>
          </div>
        </div>
      </div>
      <div class="footer">
        <span>Подтверждение факта аттестации — запись в реестре аттестованных лиц (не удостоверение ДПО)</span>
        <span>Актуальность: 19 декабря 2026 г.</span>
      </div>
    </div></body></html>"""
    return html, 1200, 740

DIAGRAMS = [
    ("diagram_01_structure", make_diagram_1),
    ("diagram_02_metrics_overview", make_diagram_2),
    ("diagram_03_deadlines_timeline", make_diagram_3),
    ("diagram_04_ervk_opo_erknm", make_diagram_4),
    ("diagram_05_attestation_stack", make_diagram_5),
]

for name, builder in DIAGRAMS:
    html, w, h = builder()
    html_path = os.path.join(DIAG_DIR, f"{name}.html")
    png_path = os.path.join(DIAG_DIR, f"{name}.png")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--user-data-dir=/tmp/chrome-headless-diag",
        "--hide-scrollbars",
        "--force-device-scale-factor=2",
        f"--window-size={w},{h}",
        f"--screenshot={png_path}",
        f"file://{html_path}"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if os.path.exists(png_path) and os.path.getsize(png_path) > 5000:
        print(f"OK {name}.png ({os.path.getsize(png_path)} bytes)")
    else:
        print(f"FAIL {name}: rc={res.returncode} stderr={res.stderr[:300]}")
