(() => {
  "use strict";
  const D = window.STUDY_DATA;
  const LETTERS = ["А", "Б", "В", "Г"];
  const STORAGE_KEY = "sku_rtn_study_v1";

  const DIAGRAMS = [
    { src: "diagrams/diagram_01_structure.png", title: "Рис. 1. Главная схема связей (31 НПА)", desc: "Полные наименования всех предоставленных и добавленных актов" },
    { src: "diagrams/diagram_02_metrics_overview.png", title: "Рис. 2. Дашборд метрик базы", desc: "Документы по блокам, 100 позиций Приказа № 285 и 60 вопросов" },
    { src: "diagrams/diagram_03_deadlines_timeline.png", title: "Рис. 3. Три шкалы контрольных сроков", desc: "59-ФЗ, госуслуга аттестации № 459 и 248-ФЗ / ЕРВК" },
    { src: "diagrams/diagram_04_ervk_opo_erknm.png", title: "Рис. 4. ГРОПО ↔ ЕРВК ↔ ЕРКНМ", desc: "Триада реестров и сравнение 4 классов ОПО с 6 категориями риска" },
    { src: "diagrams/diagram_05_attestation_stack.png", title: "Рис. 5. Пирамида НПА аттестации", desc: "116/117/35-ФЗ → ПП № 13 → № 285 → № 256 → № 459 → НК РФ" }
  ];

  const defaultState = {
    theme: "light",
    learnedDocs: {},
    answered: {}, // { [qId]: { ok: bool, picked: int } }
    errors: [],   // [qId]
  };

  function loadState() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return { ...defaultState };
      const parsed = JSON.parse(raw);
      return {
        theme: parsed.theme === "dark" ? "dark" : "light",
        learnedDocs: parsed.learnedDocs && typeof parsed.learnedDocs === "object" ? parsed.learnedDocs : {},
        answered: parsed.answered && typeof parsed.answered === "object" ? parsed.answered : {},
        errors: Array.isArray(parsed.errors) ? parsed.errors : []
      };
    } catch { return { ...defaultState }; }
  }

  function saveState() {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); } catch {}
  }

  let state = loadState();
  document.documentElement.setAttribute("data-theme", state.theme);

  function el(tag, attrs = {}, children = []) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k === "class") node.className = v;
      else if (k === "text") node.textContent = v;
      else if (k === "style") node.setAttribute("style", v);
      else if (k.startsWith("on") && typeof v === "function") node.addEventListener(k.slice(2), v);
      else if (v !== false && v !== null && v !== undefined) node.setAttribute(k, v === true ? "" : String(v));
    }
    for (const c of (Array.isArray(children) ? children : [children])) {
      if (c === null || c === undefined || c === false) continue;
      node.appendChild(typeof c === "string" || typeof c === "number" ? document.createTextNode(String(c)) : c);
    }
    return node;
  }

  function areaById(id) { return D.areas.find(a => a.id === id) || D.areas[0]; }
  function docById(id) { return D.docs.find(d => d.id === id); }

  function statusTag(doc) {
    if (doc.status === "repealed") return el("span", { class: "tag tag-red", text: "Утратило силу" });
    if (doc.status === "transitional") return el("span", { class: "tag tag-warn", text: "Переходный" });
    if (doc.status === "warning") return el("span", { class: "tag tag-warn", text: "Образец (Кавк. упр.)" });
    if (doc.source === "added") return el("span", { class: "tag tag-added", text: "Добавлен нами" });
    return el("span", { class: "tag tag-user", text: "Из архива" });
  }

  // ---- THEME ----
  const themeBtn = document.getElementById("themeToggle");
  function syncThemeLabel() { themeBtn.textContent = state.theme === "dark" ? "☀️ Светлая" : "🌗 Тёмная"; }
  syncThemeLabel();
  themeBtn.addEventListener("click", () => {
    state.theme = state.theme === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", state.theme);
    syncThemeLabel();
    saveState();
  });

  // ---- TABS ----
  function switchTab(tabId) {
    document.querySelectorAll(".tab-btn").forEach(b => {
      b.setAttribute("aria-selected", b.dataset.tab === tabId ? "true" : "false");
    });
    document.querySelectorAll(".view").forEach(v => v.classList.remove("active"));
    const target = document.getElementById("view-" + tabId);
    if (target) target.classList.add("active");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }
  document.querySelectorAll(".tab-btn").forEach(b => b.addEventListener("click", () => switchTab(b.dataset.tab)));
  document.querySelectorAll("[data-go-tab]").forEach(b => b.addEventListener("click", () => switchTab(b.dataset.goTab)));

  // ---- STATS ----
  function updateStats() {
    const solvedIds = Object.keys(state.answered);
    const solved = solvedIds.length;
    const correct = solvedIds.filter(id => state.answered[id]?.ok).length;
    const learned = D.docs.filter(d => state.learnedDocs[d.id]).length;
    const errs = state.errors.length;

    document.getElementById("statSolved").textContent = `${solved} / ${D.quiz.length}`;
    document.getElementById("statAcc").textContent = solved ? `${Math.round((correct / solved) * 100)}%` : "—";
    document.getElementById("statDocs").textContent = `${learned} / ${D.docs.length}`;
    document.getElementById("statErr").textContent = String(errs);
    const pct = Math.round(((solved / D.quiz.length) * 0.6 + (learned / D.docs.length) * 0.4) * 100);
    document.getElementById("overallBar").style.width = pct + "%";

    const eb = document.getElementById("errBadge");
    eb.textContent = String(errs);
    eb.hidden = errs === 0;
    document.getElementById("errCountMode").textContent = String(errs);
    document.getElementById("clearErrorsBtn").hidden = errs === 0;
  }

  document.getElementById("resetProgress").addEventListener("click", () => {
    if (!confirm("Сбросить весь сохранённый прогресс (изученные карточки, ответы и ошибки)?")) return;
    state.learnedDocs = {};
    state.answered = {};
    state.errors = [];
    saveState();
    updateStats();
    renderDocs();
  });

  // ---- MODALS ----
  function closeDialog(id) { document.getElementById(id).close(); }
  document.querySelectorAll("[data-close-dialog]").forEach(btn => {
    btn.addEventListener("click", () => closeDialog(btn.dataset.closeDialog));
  });
  document.querySelectorAll("dialog").forEach(dlg => {
    dlg.addEventListener("click", e => { if (e.target === dlg) dlg.close(); });
  });

  function openDocModal(doc) {
    const area = areaById(doc.block);
    const tags = document.getElementById("docModalTags");
    tags.replaceChildren(
      el("span", { class: "tag tag-block", text: `${area.code} · ${area.short}` }),
      statusTag(doc)
    );
    document.getElementById("docModalTitle").textContent = doc.short_name;
    const body = document.getElementById("docModalBody");
    const ul = el("ul", { style: "padding-left:18px;margin:8px 0 14px;" }, doc.key_points.map(k => el("li", { style: "margin-bottom:6px;font-size:13.8px;", text: k })));
    body.replaceChildren(
      el("p", { style: "margin:0 0 10px;color:var(--muted);font-style:italic;font-size:13px;", text: doc.full_name }),
      el("p", { style: "margin:0 0 12px;font-size:12px;color:var(--muted);", text: `${doc.source_file ? "Файл архива: " + doc.source_file : "Дополнительно включённый НПА"} · Статус: ${doc.status_label} · Проверено: ${doc.verified}` }),
      el("div", { class: "alert alert-blue", style: "margin-bottom:14px;" }, [el("strong", { text: "Роль в вашей работе" }), doc.role]),
      el("h4", { style: "margin:10px 0 4px;font-size:14.5px;", text: "Ключевые положения" }),
      ul,
      doc.deadlines?.length ? el("p", { style: "font-size:13.2px;margin:10px 0;" }, [el("strong", { text: "Сроки и ориентиры: " }), doc.deadlines.join("; ")]) : null,
      el("div", { class: "doc-pitfall", style: "font-size:13px;padding:10px 12px;margin-top:10px;" }, [el("strong", { text: "⚠ Важная оговорка / частая ошибка: " }), doc.pitfall]),
      el("div", { style: "display:flex;gap:10px;flex-wrap:wrap;margin-top:16px;" }, [
        el("button", { class: "btn btn-sm " + (state.learnedDocs[doc.id] ? "btn-green" : ""), type: "button", text: state.learnedDocs[doc.id] ? "✓ Изучено" : "Отметить изученным", onclick: (e) => {
          state.learnedDocs[doc.id] = !state.learnedDocs[doc.id];
          saveState(); updateStats(); renderDocs();
          e.currentTarget.textContent = state.learnedDocs[doc.id] ? "✓ Изучено" : "Отметить изученным";
          e.currentTarget.className = "btn btn-sm " + (state.learnedDocs[doc.id] ? "btn-green" : "");
        }}),
        el("button", { class: "btn btn-sm btn-primary", type: "button", text: `Тест по блоку (${area.code})`, onclick: () => {
          document.getElementById("docModal").close();
          launchQuiz({ mode: "learn", block: doc.block, subset: "all", count: 20, shuffle: true });
        }})
      ])
    );
    document.getElementById("docModal").showModal();
  }

  function openImgZoom(src, title) {
    document.getElementById("imgModalTitle").textContent = title;
    const im = document.getElementById("imgModalSrc");
    im.src = src; im.alt = title;
    document.getElementById("imgModal").showModal();
  }
  document.querySelectorAll("[data-zoom-img]").forEach(btn => {
    btn.addEventListener("click", () => openImgZoom(btn.dataset.zoomImg, btn.dataset.zoomTitle));
  });

  // ---- OVERVIEW ----
  function renderOverview() {
    const ag = document.getElementById("areaGrid");
    ag.replaceChildren(...D.areas.map(a => {
      const dc = D.docs.filter(d => d.block === a.id).length;
      const qc = D.quiz.filter(q => q.block === a.id).length;
      return el("div", { class: "area-card", style: `--accent:${a.color}` }, [
        el("div", { class: "area-code", text: a.code }),
        el("div", { class: "area-title", text: a.short }),
        el("div", { class: "area-text", text: a.summary }),
        el("div", { class: "area-meta" }, [
          el("span", { text: `${dc} док. · ${qc} вопр.` }),
          el("span", { style: "display:flex;gap:8px;" }, [
            el("button", { class: "btn-sm", type: "button", style: "border:0;background:transparent;color:var(--blue);cursor:pointer;font-weight:700;padding:0;", text: "Документы", onclick: () => { docFilter.block = a.id; syncDocPills(); renderDocs(); switchTab("docs"); } }),
            el("button", { class: "btn-sm", type: "button", style: "border:0;background:transparent;color:var(--green);cursor:pointer;font-weight:700;padding:0;", text: "Тест →", onclick: () => launchQuiz({ mode: "learn", block: a.id, subset: "all", count: 60, shuffle: true }) })
          ])
        ])
      ]);
    }));

    // Interactive map
    const map = document.getElementById("interactiveMap");
    const cols = el("div", { class: "map-cols" }, D.areas.map(a => {
      const docsHere = D.docs.filter(d => d.block === a.id);
      return el("div", { class: "map-col" }, [
        el("div", { class: "map-col-h", style: `background:${a.color}` }, [
          el("span", { text: `${a.code} · ${a.short}` }),
          el("span", { text: String(docsHere.length) })
        ]),
        el("div", { class: "map-col-b" }, docsHere.map(d => {
          const cls = d.status === "repealed" ? "repealed" : d.status === "transitional" ? "transitional" : d.status === "warning" ? "warning" : d.source === "added" ? "added" : "";
          return el("button", { class: `map-node ${cls}`, type: "button", onclick: () => openDocModal(d) }, [
            el("span", { class: "mn-t", text: d.short_name }),
            el("span", { class: "mn-s", text: d.source === "added" ? "Добавлен нами" : d.status === "repealed" ? "Утратило силу" : d.status === "warning" ? "Образец Кавк. упр." : d.status === "transitional" ? "Переходный" : "Из архива" })
          ]);
        }))
      ]);
    }));
    map.replaceChildren(
      el("div", { class: "map-hub" }, [
        el("strong", { text: "Главный специалист-эксперт СКУ Ростехнадзора" }),
        el("span", { text: "Обращения (А) · ГИС и ЕРВК (Б) · Госуслуга по аттестации (В) · Общая база (0) · Переходные акты (Г)" })
      ]),
      cols
    );

    // Diagrams gallery
    const dg = document.getElementById("diagGallery");
    dg.replaceChildren(...DIAGRAMS.map(item =>
      el("button", { class: "diag-card", type: "button", onclick: () => openImgZoom(item.src, item.title) }, [
        el("img", { src: item.src, alt: item.title, loading: "lazy" }),
        el("div", { class: "diag-cap" }, [
          el("strong", { text: item.title }),
          el("span", { text: item.desc })
        ])
      ])
    ));
  }

  // ---- DOCS ----
  const docFilter = { block: "all", src: "all", q: "" };
  const docBlockPills = document.getElementById("docBlockPills");
  docBlockPills.replaceChildren(
    el("button", { class: "pill active", "data-blk": "all", type: "button", text: "Все блоки" }),
    ...D.areas.map(a => el("button", { class: "pill", "data-blk": a.id, type: "button", text: `${a.code}` }))
  );
  function syncDocPills() {
    docBlockPills.querySelectorAll(".pill").forEach(p => p.classList.toggle("active", p.dataset.blk === docFilter.block));
    document.querySelectorAll("#docSourcePills .pill").forEach(p => p.classList.toggle("active", p.dataset.src === docFilter.src));
  }
  docBlockPills.addEventListener("click", e => {
    const b = e.target.closest(".pill"); if (!b) return;
    docFilter.block = b.dataset.blk; syncDocPills(); renderDocs();
  });
  document.getElementById("docSourcePills").addEventListener("click", e => {
    const b = e.target.closest(".pill"); if (!b) return;
    docFilter.src = b.dataset.src; syncDocPills(); renderDocs();
  });
  document.getElementById("docSearch").addEventListener("input", e => {
    docFilter.q = e.target.value.trim().toLowerCase(); renderDocs();
  });

  function renderDocs() {
    const q = docFilter.q;
    const filtered = D.docs.filter(d => {
      if (docFilter.block !== "all" && d.block !== docFilter.block) return false;
      if (docFilter.src === "user" && d.source !== "user") return false;
      if (docFilter.src === "added" && d.source !== "added") return false;
      if (docFilter.src === "warn" && !["repealed", "transitional", "warning"].includes(d.status)) return false;
      if (q) {
        const hay = [d.short_name, d.full_name, d.role, d.pitfall, ...d.key_points, ...(d.deadlines || [])].join(" ").toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
    const wrap = document.getElementById("docsContainer");
    if (!filtered.length) {
      wrap.replaceChildren(el("div", { class: "alert", text: "По выбранным фильтрам документы не найдены. Сбросьте поиск или выберите «Все блоки»." }));
      return;
    }
    wrap.replaceChildren(...filtered.map(d => {
      const area = areaById(d.block);
      const cls = d.status === "repealed" ? "repealed" : d.status === "transitional" ? "transitional" : d.status === "warning" ? "warning" : d.source === "added" ? "added" : "";
      const chk = el("input", { type: "checkbox", checked: !!state.learnedDocs[d.id], onchange: e => {
        state.learnedDocs[d.id] = e.target.checked; saveState(); updateStats();
      }});
      return el("article", { class: `doc-card ${cls}` }, [
        el("div", { class: "doc-card-head" }, [
          el("span", { class: "tag tag-block", text: `${area.code} · ${area.short}` }),
          statusTag(d)
        ]),
        el("h3", { text: d.short_name }),
        el("div", { class: "doc-full", text: d.full_name }),
        el("div", { class: "doc-role", text: d.role }),
        el("div", { class: "doc-pitfall" }, [el("strong", { text: "⚠ " }), d.pitfall]),
        el("div", { class: "doc-foot" }, [
          el("label", { class: "chk-label" }, [chk, "Изучено"]),
          el("button", { class: "btn btn-sm btn-primary", type: "button", text: "Подробнее →", onclick: () => openDocModal(d) })
        ])
      ]);
    }));
  }

  function renderComparisons() {
    const wrap = document.getElementById("comparisonsContainer");
    wrap.replaceChildren(...Object.values(D.comparisons).map(c =>
      el("div", { class: "table-wrap" }, [
        el("div", { style: "padding:12px 14px;font-weight:800;font-size:14.5px;border-bottom:1px solid var(--line);background:var(--surface-2);", text: c.title }),
        el("table", {}, [
          el("thead", {}, el("tr", {}, c.headers.map(h => el("th", { text: h })))),
          el("tbody", {}, c.rows.map(r => el("tr", {}, r.map(cell => el("td", { text: cell })))))
        ])
      ])
    ));
  }

  // ---- QUIZ ENGINE ----
  let quizMode = "learn";
  let session = null;
  let timerHandle = null;

  function setModeUI(m) {
    quizMode = m;
    document.querySelectorAll("#modeCards .mode-card").forEach(c => c.classList.toggle("active", c.dataset.mode === m));
    document.getElementById("customFilters").hidden = (m === "ept" || m === "errors");
  }
  document.getElementById("modeCards").addEventListener("click", e => {
    const c = e.target.closest(".mode-card"); if (!c) return;
    setModeUI(c.dataset.mode);
  });
  document.querySelectorAll("[data-go-quiz]").forEach(btn => {
    btn.addEventListener("click", () => {
      switchTab("quiz");
      const m = btn.dataset.goQuiz;
      setModeUI(m);
      if (m === "ept") launchQuiz({ mode: "ept" });
    });
  });

  function shuffleArr(arr) {
    const a = arr.slice();
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  function stopTimer() { if (timerHandle) { clearInterval(timerHandle); timerHandle = null; } }

  function launchQuiz(cfg) {
    stopTimer();
    const mode = cfg.mode || quizMode;
    let pool = D.quiz.slice();
    if (mode === "errors") {
      pool = D.quiz.filter(q => state.errors.includes(q.id));
      if (!pool.length) {
        alert("У вас пока нет ошибок для разбора! Сначала пройдите любой тест.");
        return;
      }
      pool = shuffleArr(pool);
    } else if (mode === "ept") {
      pool = shuffleArr(pool).slice(0, 20);
    } else {
      if (cfg.block && cfg.block !== "all") pool = pool.filter(q => q.block === cfg.block);
      if (cfg.subset === "added") pool = pool.filter(q => q.added_doc);
      if (cfg.subset === "trap") pool = pool.filter(q => q.trap);
      if (cfg.shuffle !== false) pool = shuffleArr(pool);
      const limit = Number(cfg.count) || 20;
      pool = pool.slice(0, limit);
    }
    if (!pool.length) { alert("По заданному фильтру нет вопросов. Измените выборку."); return; }

    session = {
      mode,
      questions: pool,
      idx: 0,
      picks: {}, // { [qId]: optIdx }
      secondsLeft: mode === "ept" ? 20 * 60 : null,
      finished: false
    };
    switchTab("quiz");
    document.getElementById("quizSetup").hidden = true;
    document.getElementById("quizResult").hidden = true;
    document.getElementById("quizStage").hidden = false;

    if (mode === "ept") {
      timerHandle = setInterval(() => {
        if (!session || session.finished) { stopTimer(); return; }
        session.secondsLeft--;
        const tEl = document.getElementById("quizTimer");
        if (tEl) {
          tEl.textContent = formatTime(session.secondsLeft);
          tEl.classList.toggle("urgent", session.secondsLeft <= 120);
        }
        if (session.secondsLeft <= 0) finishQuiz();
      }, 1000);
    }
    renderQuestion();
  }

  function formatTime(s) {
    const m = Math.max(0, Math.floor(s / 60));
    const sec = Math.max(0, s % 60);
    return `${String(m).padStart(2, "0")}:${String(sec).padStart(2, "0")}`;
  }

  document.getElementById("startQuizBtn").addEventListener("click", () => {
    launchQuiz({
      mode: quizMode,
      block: document.getElementById("qBlock").value,
      subset: document.getElementById("qSubset").value,
      count: Number(document.getElementById("qCount").value),
      shuffle: document.getElementById("qShuffle").value === "yes"
    });
  });

  document.getElementById("clearErrorsBtn").addEventListener("click", () => {
    state.errors = []; saveState(); updateStats();
  });

  function pickOption(optIdx) {
    if (!session || session.finished) return;
    const q = session.questions[session.idx];
    const instant = (session.mode === "learn" || session.mode === "errors");
    if (instant && session.picks[q.id] !== undefined) return;
    session.picks[q.id] = optIdx;

    if (instant) {
      const ok = optIdx === q.answer;
      state.answered[q.id] = { ok, picked: optIdx };
      if (ok) state.errors = state.errors.filter(id => id !== q.id);
      else if (!state.errors.includes(q.id)) state.errors.push(q.id);
      saveState(); updateStats();
    }
    renderQuestion();
  }

  function renderQuestion() {
    const stage = document.getElementById("quizStage");
    const q = session.questions[session.idx];
    const area = areaById(q.block);
    const instant = (session.mode === "learn" || session.mode === "errors");
    const picked = session.picks[q.id];
    const reveal = instant && picked !== undefined;
    const pct = Math.round(((session.idx + 1) / session.questions.length) * 100);

    const tags = [el("span", { class: "tag tag-block", text: `${area.code} · ${area.short}` })];
    if (q.added_doc) tags.push(el("span", { class: "tag tag-added", text: "Добавленный НПА" }));
    if (q.trap) tags.push(el("span", { class: "tag tag-warn", text: "Ловушка" }));

    const opts = q.options.map((txt, oi) => {
      let cls = "opt-btn";
      if (reveal) {
        if (oi === q.answer) cls += " correct";
        else if (oi === picked) cls += " wrong";
      } else if (picked === oi) {
        cls += " selected";
      }
      return el("button", { class: cls, type: "button", disabled: reveal, onclick: () => pickOption(oi) }, [
        el("span", { class: "opt-letter", text: LETTERS[oi] }),
        el("span", { text: txt })
      ]);
    });

    const fb = reveal ? el("div", { class: "feedback " + (picked === q.answer ? "ok" : "bad") }, [
      el("strong", { text: picked === q.answer ? "✓ Верно!" : `✕ Неверно. Правильный ответ: ${LETTERS[q.answer]}` }),
      el("div", { text: q.exp }),
      el("div", { class: "ref", text: `Нормативная опора: ${q.ref}` })
    ]) : null;

    const dots = el("div", { class: "q-dots" }, session.questions.map((item, di) => {
      let cls = "q-dot";
      if (di === session.idx) cls += " current";
      const p = session.picks[item.id];
      if (p !== undefined) {
        if (instant) cls += (p === item.answer ? " done-ok" : " done-bad");
        else cls += " answered";
      }
      return el("button", { class: cls, type: "button", text: String(di + 1), onclick: () => { session.idx = di; renderQuestion(); } });
    }));

    const isLast = session.idx === session.questions.length - 1;
    stage.replaceChildren(
      el("div", { class: "quiz-top" }, [
        el("div", { style: "display:flex;gap:6px;flex-wrap:wrap;align-items:center;" }, [
          el("strong", { style: "font-size:14px;", text: `Вопрос ${session.idx + 1} из ${session.questions.length}` }),
          ...tags
        ]),
        el("div", { style: "display:flex;gap:8px;align-items:center;" }, [
          session.secondsLeft !== null ? el("span", { id: "quizTimer", class: "timer" + (session.secondsLeft <= 120 ? " urgent" : ""), text: formatTime(session.secondsLeft) }) : null,
          el("button", { class: "btn btn-sm", type: "button", text: "Выйти", onclick: () => { stopTimer(); session = null; stage.hidden = true; document.getElementById("quizSetup").hidden = false; } })
        ])
      ]),
      el("div", { class: "q-progress-track" }, el("div", { class: "q-progress-fill", style: `width:${pct}%` })),
      el("div", { class: "q-title", text: `${q.q}` }),
      el("div", { class: "options" }, opts),
      fb,
      el("div", { class: "quiz-nav" }, [
        el("button", { class: "btn", type: "button", disabled: session.idx === 0, text: "← Назад", onclick: () => { session.idx--; renderQuestion(); } }),
        isLast
          ? el("button", { class: "btn btn-green", type: "button", text: "Завершить и показать итог ✓", onclick: finishQuiz })
          : el("button", { class: "btn btn-primary", type: "button", text: "Далее →", onclick: () => { session.idx++; renderQuestion(); } })
      ]),
      dots
    );
  }

  function finishQuiz() {
    stopTimer();
    session.finished = true;
    const qs = session.questions;
    let okCount = 0;
    const byBlock = {};
    const missed = [];

    for (const q of qs) {
      const p = session.picks[q.id];
      const ok = p === q.answer;
      if (!byBlock[q.block]) byBlock[q.block] = { ok: 0, total: 0 };
      byBlock[q.block].total++;
      if (ok) {
        okCount++;
        byBlock[q.block].ok++;
        state.errors = state.errors.filter(id => id !== q.id);
      } else {
        missed.push({ q, picked: p });
        if (!state.errors.includes(q.id)) state.errors.push(q.id);
      }
      if (p !== undefined) state.answered[q.id] = { ok, picked: p };
    }
    saveState(); updateStats();

    const pct = Math.round((okCount / qs.length) * 100);
    const passed = session.mode === "ept" ? okCount >= 18 : pct >= 90;

    document.getElementById("quizStage").hidden = true;
    const res = document.getElementById("quizResult");
    res.hidden = false;

    const blockRows = Object.entries(byBlock).map(([bid, st]) => {
      const a = areaById(bid);
      return el("tr", {}, [
        el("td", { text: `${a.code} — ${a.short}` }),
        el("td", { text: `${st.ok} / ${st.total}` }),
        el("td", { text: `${Math.round((st.ok / st.total) * 100)}%` })
      ]);
    });

    const missedBlocks = missed.map(({ q, picked }) =>
      el("div", { class: "feedback bad", style: "margin-top:10px;" }, [
        el("strong", { text: `№${q.id}: ${q.q}` }),
        el("div", { style: "font-size:12.8px;margin-top:3px;", text: `Ваш ответ: ${picked !== undefined ? LETTERS[picked] + ") " + q.options[picked] : "не выбран"}` }),
        el("div", { style: "font-size:12.8px;margin-top:2px;font-weight:700;color:var(--green);", text: `Верный ответ: ${LETTERS[q.answer]}) ${q.options[q.answer]}` }),
        el("div", { style: "font-size:12.6px;margin-top:4px;", text: q.exp }),
        el("div", { class: "ref", text: `Норма: ${q.ref}` })
      ])
    );

    res.replaceChildren(
      el("div", { style: `text-align:center;padding:18px;border-radius:14px;background:${passed ? "var(--green-soft)" : "var(--red-soft)"};border:2px solid ${passed ? "var(--green)" : "var(--red)"};margin-bottom:18px;` }, [
        el("div", { style: "font-size:36px;font-weight:800;", text: `${okCount} / ${qs.length} (${pct}%)` }),
        el("div", { style: `font-size:17px;font-weight:800;margin-top:4px;color:${passed ? "var(--green)" : "var(--red)"};`, text: passed ? (session.mode === "ept" ? "АТТЕСТАЦИЯ ПРОЙДЕНА (порог 18/20 выполнен)!" : "Отличный результат! Порог 90% выполнен.") : "Есть пробелы — изучите разбор ошибок ниже (порог 90% / 18 из 20)." })
      ]),
      el("h3", { style: "margin:10px 0 8px;", text: "Результаты по блокам" }),
      el("div", { class: "table-wrap" }, el("table", {}, [
        el("thead", {}, el("tr", {}, [el("th", { text: "Блок" }), el("th", { text: "Верно" }), el("th", { text: "%" })])),
        el("tbody", {}, blockRows)
      ])),
      el("div", { style: "display:flex;gap:10px;flex-wrap:wrap;margin:14px 0;" }, [
        el("button", { class: "btn btn-primary", type: "button", text: "Новый тест", onclick: () => { res.hidden = true; document.getElementById("quizSetup").hidden = false; } }),
        missed.length ? el("button", { class: "btn btn-purple", type: "button", text: `🔁 Повторить ошибки (${state.errors.length})`, onclick: () => launchQuiz({ mode: "errors" }) }) : null,
        el("button", { class: "btn", type: "button", text: "🖨 Печать результата", onclick: () => window.print() })
      ]),
      missed.length ? el("h3", { style: "margin:18px 0 4px;", text: `Разбор ошибок (${missed.length})` }) : null,
      ...missedBlocks
    );
  }

  // Keyboard shortcuts
  document.addEventListener("keydown", e => {
    if (!session || session.finished || document.getElementById("quizStage").hidden) return;
    if (["INPUT", "SELECT", "TEXTAREA"].includes(document.activeElement?.tagName)) return;
    if (["1", "2", "3", "4"].includes(e.key)) {
      pickOption(Number(e.key) - 1);
    } else if (e.key === "Enter" || e.key === "ArrowRight") {
      if (session.idx < session.questions.length - 1) { session.idx++; renderQuestion(); }
    } else if (e.key === "ArrowLeft") {
      if (session.idx > 0) { session.idx--; renderQuestion(); }
    }
  });

  // ---- GLOSSARY ----
  const glossState = { block: "all", q: "", mode: "list", flashIdx: 0, flipped: false };
  const glossPills = document.getElementById("glossBlockPills");
  glossPills.replaceChildren(
    el("button", { class: "pill active", "data-gb": "all", type: "button", text: "Все" }),
    ...D.areas.map(a => el("button", { class: "pill", "data-gb": a.id, type: "button", text: a.code }))
  );
  glossPills.addEventListener("click", e => {
    const b = e.target.closest(".pill"); if (!b) return;
    glossState.block = b.dataset.gb; glossState.flashIdx = 0; glossState.flipped = false;
    glossPills.querySelectorAll(".pill").forEach(p => p.classList.toggle("active", p.dataset.gb === glossState.block));
    renderGlossary();
  });
  document.getElementById("glossSearch").addEventListener("input", e => {
    glossState.q = e.target.value.trim().toLowerCase(); glossState.flashIdx = 0; glossState.flipped = false;
    renderGlossary();
  });
  document.getElementById("glossModeList").addEventListener("click", () => { glossState.mode = "list"; renderGlossary(); });
  document.getElementById("glossModeFlash").addEventListener("click", () => { glossState.mode = "flash"; renderGlossary(); });

  function renderGlossary() {
    document.getElementById("glossModeList").className = "btn btn-sm " + (glossState.mode === "list" ? "btn-primary" : "");
    document.getElementById("glossModeFlash").className = "btn btn-sm " + (glossState.mode === "flash" ? "btn-primary" : "");
    const items = D.glossary.filter(g => {
      if (glossState.block !== "all" && g.block !== glossState.block) return false;
      if (glossState.q && !(g.term.toLowerCase().includes(glossState.q) || g.def.toLowerCase().includes(glossState.q))) return false;
      return true;
    });

    const lw = document.getElementById("glossListWrap");
    const fw = document.getElementById("glossFlashWrap");
    if (glossState.mode === "list") {
      lw.hidden = false; fw.hidden = true;
      if (!items.length) {
        lw.replaceChildren(el("div", { class: "alert", text: "Термин не найден." }));
        return;
      }
      lw.replaceChildren(...items.map(g => {
        const a = areaById(g.block);
        return el("div", { class: "gloss-card" }, [
          el("h4", {}, [el("span", { text: g.term }), el("span", { class: "tag tag-block", text: a.code })]),
          el("p", { text: g.def })
        ]);
      }));
    } else {
      lw.hidden = true; fw.hidden = false;
      if (!items.length) { fw.replaceChildren(el("div", { class: "alert", text: "Нет карточек по фильтру." })); return; }
      const idx = glossState.flashIdx % items.length;
      const cur = items[idx];
      const a = areaById(cur.block);
      fw.replaceChildren(
        el("div", { class: "flash-hint", style: "margin-bottom:8px;", text: `Карточка ${idx + 1} из ${items.length} · ${a.code} (${a.short})` }),
        el("div", { class: "flash-card" + (glossState.flipped ? " flipped" : ""), tabindex: "0", role: "button", onclick: () => { glossState.flipped = !glossState.flipped; renderGlossary(); }, onkeydown: e => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); glossState.flipped = !glossState.flipped; renderGlossary(); } } }, [
          glossState.flipped
            ? el("div", { class: "flash-def", text: cur.def })
            : el("div", { class: "flash-term", text: cur.term }),
          el("div", { class: "flash-hint", text: glossState.flipped ? "Нажмите, чтобы вернуться к термину" : "Нажмите, чтобы увидеть определение" })
        ]),
        el("div", { style: "display:flex;justify-content:center;gap:10px;margin-top:14px;" }, [
          el("button", { class: "btn", type: "button", text: "← Предыдущая", onclick: () => { glossState.flashIdx = (idx - 1 + items.length) % items.length; glossState.flipped = false; renderGlossary(); } }),
          el("button", { class: "btn btn-primary", type: "button", text: "Случайная", onclick: () => { glossState.flashIdx = Math.floor(Math.random() * items.length); glossState.flipped = false; renderGlossary(); } }),
          el("button", { class: "btn", type: "button", text: "Следующая →", onclick: () => { glossState.flashIdx = (idx + 1) % items.length; glossState.flipped = false; renderGlossary(); } })
        ])
      );
    }
  }

  // ---- REFERENCE ----
  function updateFeeCalc() {
    const rate = Number(document.getElementById("feeType").value) || 0;
    const qty = Math.max(1, Math.min(500, Number(document.getElementById("feeQty").value) || 1));
    document.getElementById("feeTotal").textContent = (rate * qty).toLocaleString("ru-RU") + " ₽";
  }
  document.getElementById("feeType").addEventListener("change", updateFeeCalc);
  document.getElementById("feeQty").addEventListener("input", updateFeeCalc);

  let dlFilter = "all";
  document.getElementById("dlBlockPills").addEventListener("click", e => {
    const b = e.target.closest(".pill"); if (!b) return;
    dlFilter = b.dataset.dl;
    document.querySelectorAll("#dlBlockPills .pill").forEach(p => p.classList.toggle("active", p.dataset.dl === dlFilter));
    renderDeadlines();
  });
  function renderDeadlines() {
    const rows = D.deadlines.filter(x => dlFilter === "all" || x.block === dlFilter);
    document.getElementById("deadlinesBody").replaceChildren(...rows.map(x => {
      const a = areaById(x.block);
      return el("tr", {}, [
        el("td", {}, el("span", { class: "tag tag-block", text: a.code })),
        el("td", { style: "font-weight:700;", text: x.label }),
        el("td", { style: "font-weight:800;color:var(--blue);white-space:nowrap;", text: x.value }),
        el("td", { text: x.basis }),
        el("td", { text: x.note })
      ]);
    }));
  }
  function renderP285() {
    const tbody = document.getElementById("p285Body");
    const rows = D.prikaz285.map(x => el("tr", {}, [
      el("td", { style: "font-weight:800;", text: x.group }),
      el("td", { text: x.name }),
      el("td", { style: "font-weight:800;text-align:center;", text: String(x.count) }),
      el("td", { style: "white-space:nowrap;", text: x.range }),
      el("td", { text: x.examples })
    ]));
    rows.push(el("tr", { style: "font-weight:800;background:var(--purple-soft);" }, [
      el("td", { text: "ИТОГО" }),
      el("td", { text: "Все области аттестации (01.09.2024 – 01.09.2030)" }),
      el("td", { style: "text-align:center;", text: "100" }),
      el("td", { text: "пп. 1–100" }),
      el("td", { text: "А (1) + Б (89) = 90 ПБ · В (5 ГТС) · Г (5 электроэн.)" })
    ]));
    tbody.replaceChildren(...rows);
  }

  // ---- INIT ----
  renderOverview();
  renderDocs();
  renderComparisons();
  renderGlossary();
  renderDeadlines();
  renderP285();
  updateFeeCalc();
  updateStats();
})();
