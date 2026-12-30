/* Civics 128 Field Prep practice app.
   The real civics test is spoken, so practice here uses flashcards: read the question,
   say your answer, then look at the official accepted answers and mark yourself. */
(function () {
  "use strict";
  const Q = window.CIVICS_QUESTIONS || [];
  const CFG = window.CIVICS_CONFIG;
  const L = window.EPA_LICENSE;
  const STORE = "civics128-prep-v1";
  const UPDATES_URL = "https://www.uscis.gov/citizenship/find-study-materials-and-resources/check-for-test-updates";
  const DAY = 24 * 60 * 60 * 1000;
  const root = document.getElementById("app");
  if (!root || !Q.length) return;

  const byN = new Map(Q.map(q => [q.n, q]));
  const SECTIONS = ["American Government", "American History", "Symbols and Holidays"];

  function fresh() {
    return { license: null, missed: [], srs: {}, history: [], diagnosticDone: false };
  }
  function load() {
    try {
      const raw = localStorage.getItem(STORE);
      if (!raw) return fresh();
      const d = JSON.parse(raw);
      if (!d || typeof d !== "object" || Array.isArray(d)) return fresh();
      const s = Object.assign(fresh(), d);
      s.missed = Array.isArray(s.missed) ? s.missed.filter(n => byN.has(n)) : [];
      s.history = Array.isArray(s.history) ? s.history : [];
      s.srs = s.srs && typeof s.srs === "object" ? s.srs : {};
      return s;
    } catch (_) { return fresh(); }
  }
  let state = load();
  function save() { try { localStorage.setItem(STORE, JSON.stringify(state)); } catch (_) { /* storage blocked */ } }
  function isPro() { return !!(state.license && L.storedLicenseValid(state.license, CFG, location)); }

  function esc(s) {
    return String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }
  function shuffle(a) {
    const r = a.slice();
    for (let i = r.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [r[i], r[j]] = [r[j], r[i]]; }
    return r;
  }
  function checkoutUrl() { return L.safeUrl(CFG.stripe.checkoutUrl); }

  function needText(q) {
    if (q.need === 2) return "This question asks for two answers.";
    if (q.need === 3) return "This question asks for three answers.";
    if (q.need === 5) return "This question asks for five answers.";
    return "";
  }
  function kindNote(q) {
    if (q.kind === "updates") {
      return '<p class="note">The answer is the name of the official serving at the time of your interview. Check the <a href="' + UPDATES_URL + '" rel="noopener">USCIS Check for Test Updates page</a> before your interview.</p>';
    }
    if (q.kind === "varies") {
      return '<p class="note">The answer depends on where you live. See <a href="./current-officials-2026-2027.html">current officials and state answers</a> for official lookup links.</p>';
    }
    return "";
  }
  function answersHtml(q) {
    return '<div class="answers"><h3>Accepted answers (official USCIS list)</h3><ul>' +
      q.answers.map(a => "<li>" + esc(a) + "</li>").join("") + "</ul>" +
      (q.note ? '<p class="small">' + esc(q.note) + "</p>" : "") + "</div>" + kindNote(q);
  }
  function tagsHtml(q) {
    return '<span class="tag">Question ' + q.n + " of 128</span>" +
      '<span class="tag">' + esc(q.section) + "</span>" +
      (q.star ? '<span class="tag star-tag">* 65/20 question</span>' : "");
  }

  function addMissed(n) { if (!state.missed.includes(n)) state.missed.push(n); }
  function clearMissed(n) { state.missed = state.missed.filter(x => x !== n); }

  // Simple spaced repetition (Pro): boxes 0-4, review after 0, 1, 3, 7, 14 days.
  const GAPS = [0, 1, 3, 7, 14];
  function srsMark(n, correct) {
    const cur = state.srs[n] || { box: 0, due: 0 };
    const box = correct ? Math.min(cur.box + 1, GAPS.length - 1) : 0;
    state.srs[n] = { box, due: Date.now() + GAPS[box] * DAY };
  }
  function srsDue() {
    const now = Date.now();
    return Q.filter(q => state.srs[q.n] && state.srs[q.n].due <= now).map(q => q.n);
  }

  let session = null;

  function home() {
    session = null;
    const pro = isPro();
    const starCount = Q.filter(q => q.star).length;
    root.innerHTML =
      '<div class="app-panel"><h2 style="margin-top:0">Practice</h2>' +
      '<p>The real civics test is spoken. The officer asks a question, and you answer out loud. So here you read the question, say your answer out loud, then tap <strong>Show answers</strong> and mark yourself.</p>' +
      '<div class="mode-grid">' +
      modeBtn("cards", "Flashcards: all 128 questions", "Free. Look through every question and its accepted answers.") +
      modeBtn("cards20", "Flashcards: the 20 questions for 65/20", "Free. Only the " + starCount + " questions marked with an asterisk (*).") +
      modeBtn("diagnostic", "Short practice test: 10 questions", "Free. A quick check, scored like the test.") +
      modeBtn("interview", "Practice interview: 20 questions", (pro ? "Pro. " : "Pro. ") + "Stops at 12 correct or 9 wrong, like the real test.", !pro) +
      modeBtn("interview20", "65/20 practice interview: 10 questions", (pro ? "Pro. " : "Pro. ") + "From the 20 asterisk questions. 6 correct to pass.", !pro) +
      modeBtn("missed", "Review missed questions", (pro ? "Pro. " : "Pro. ") + state.missed.length + " saved.", !pro) +
      modeBtn("srs", "Spaced review", (pro ? "Pro. " : "Pro. ") + srsDue().length + " due today.", !pro) +
      modeBtn("history", "Progress history", (pro ? "Pro. " : "Pro. ") + state.history.length + " practice tests saved.", !pro) +
      modeBtn("sheet", "Printable review sheet", "Pro. Your missed questions with answers, ready to print.", !pro) +
      "</div>" +
      '<p class="small">All 128 official questions and answers are free on this site, here and in the <a href="./128-civics-questions-study-guide.html">study guide</a>. USCIS publishes them free: <a href="https://www.uscis.gov/sites/default/files/document/questions-and-answers/2025-Civics-Test-128-Questions-and-Answers.pdf" rel="noopener">official USCIS list (PDF)</a>. Pro is an optional one-time $' + CFG.price + ' payment for the extra practice tools. <a href="./unlock.html#restore">Already bought Pro? Restore it</a>.</p>' +
      "</div>";
  }
  function modeBtn(id, title, desc, pro) {
    return '<button class="mode" type="button" data-mode="' + id + '"><strong>' + esc(title) + "</strong><small>" + esc(desc) + "</small>" + (pro ? '<span class="pro-label">PRO</span>' : "") + "</button>";
  }

  // ---------- Flashcards (free) ----------
  function startCards(starOnly) {
    session = { type: "cards", starOnly, filter: "all", list: [], i: 0, shown: false };
    setCardsList("all");
    renderCards();
  }
  function setCardsList(filter) {
    session.filter = filter;
    let list = Q.filter(q => !session.starOnly || q.star);
    if (SECTIONS.includes(filter)) list = list.filter(q => q.section === filter);
    session.list = list;
    session.i = 0;
    session.shown = false;
  }
  function renderCards() {
    const s = session;
    if (!s.list.length) { root.innerHTML = '<div class="app-panel"><p>No questions here.</p><button class="btn" data-act="home">Back</button></div>'; return; }
    const q = s.list[s.i];
    const filters = s.starOnly ? "" : '<div class="filters" role="group" aria-label="Choose questions">' +
      ["all"].concat(SECTIONS).map(f => '<button class="btn" type="button" data-filter="' + esc(f) + '" aria-pressed="' + (s.filter === f) + '">' + (f === "all" ? "All sections" : esc(f)) + "</button>").join("") + "</div>";
    root.innerHTML = '<div class="app-panel">' +
      "<h2 style=\"margin-top:0\">" + (s.starOnly ? "Flashcards: 65/20 questions" : "Flashcards: all 128 questions") + "</h2>" + filters +
      '<p class="progress"><span>Card ' + (s.i + 1) + " of " + s.list.length + "</span></p>" +
      "<p>" + tagsHtml(q) + "</p>" +
      '<p class="q-text">' + esc(q.question) + "</p>" +
      (needText(q) ? '<p class="small">' + needText(q) + "</p>" : "") +
      (s.shown ? answersHtml(q) : '<div class="actions"><button class="btn primary" type="button" data-act="show">Show answers</button></div>') +
      '<div class="actions">' +
      '<button class="btn" type="button" data-act="prev"' + (s.i === 0 ? " disabled" : "") + ">← Previous</button>" +
      '<button class="btn" type="button" data-act="next"' + (s.i >= s.list.length - 1 ? " disabled" : "") + ">Next →</button>" +
      '<button class="btn" type="button" data-act="home">Back to practice menu</button>' +
      "</div>" +
      '<p class="small"><label for="jump">Go to question number</label> <input id="jump" type="text" inputmode="numeric" size="4" aria-describedby="jump-help"> <button class="btn" type="button" data-act="jump">Go</button></p>' +
      '<p class="small" id="jump-help">Use the official number, 1 to 128.</p>' +
      "</div>";
    focusHeading();
  }

  // ---------- Self-marked test sessions ----------
  function startTest(kind) {
    let pool, rules, stopEarly, title;
    if (kind === "diagnostic") {
      pool = Q; rules = { asked: CFG.diagnostic, pass: 6 }; stopEarly = false; title = "Short practice test";
    } else if (kind === "interview") {
      pool = Q; rules = CFG.standard; stopEarly = true; title = "Practice interview";
    } else if (kind === "interview20") {
      pool = Q.filter(q => q.star); rules = CFG.special6520; stopEarly = false; title = "65/20 practice interview";
    }
    const list = shuffle(pool).slice(0, rules.asked).map(q => q.n);
    session = { type: "test", kind, title, list, i: 0, correct: 0, wrong: 0, shown: false, stopEarly, rules, log: [], done: false };
    renderTest();
  }
  function startReview(kind) {
    let list;
    if (kind === "missed") list = state.missed.slice();
    else list = srsDue();
    session = { type: "review", kind, list, i: 0, shown: false, right: 0, again: 0 };
    renderReview();
  }

  function testStatus(s) {
    return '<p class="progress"><span>Question ' + Math.min(s.i + 1, s.list.length) + " of " + s.list.length + "</span>" +
      '<span class="result-pass">Correct: ' + s.correct + '</span><span class="result-fail">Wrong: ' + s.wrong + '</span>' +
      "<span>Need " + s.rules.pass + " correct to pass</span></p>";
  }

  function renderTest() {
    const s = session;
    if (s.done) return renderResult();
    const q = byN.get(s.list[s.i]);
    let intro = "";
    if (s.i === 0 && !s.shown) {
      if (s.kind === "diagnostic") intro = '<p class="small">This short practice test asks 10 questions and does not stop early. It is a quick check, not the real test format.</p>';
      if (s.kind === "interview") intro = '<p class="small">Like the real 2025 test, this practice interview asks up to 20 questions and stops when you have 12 correct or 9 wrong.</p>';
      if (s.kind === "interview20") intro = '<p class="small">The 65/20 test asks 10 questions from the 20 asterisk questions. You need 6 correct to pass. This practice asks all 10 questions.</p>';
    }
    root.innerHTML = '<div class="app-panel"><h2 style="margin-top:0">' + esc(s.title) + "</h2>" + intro + testStatus(s) +
      "<p>" + tagsHtml(q) + "</p>" +
      '<p class="q-text">' + esc(q.question) + "</p>" +
      (needText(q) ? '<p class="small">' + needText(q) + "</p>" : "") +
      '<p>Say your answer out loud. Then check it.</p>' +
      (s.shown ? answersHtml(q) +
        '<p><strong>Did you answer correctly?</strong></p><div class="actions">' +
        '<button class="btn good" type="button" data-act="right">Yes, I was correct</button>' +
        '<button class="btn bad" type="button" data-act="wrong">No, I was wrong</button></div>'
        : '<div class="actions"><button class="btn primary" type="button" data-act="show">Show answers</button></div>') +
      '<div class="actions"><button class="btn" type="button" data-act="home">Stop and go back</button></div></div>';
    focusHeading();
  }

  function markTest(correct) {
    const s = session;
    const n = s.list[s.i];
    if (correct) { s.correct++; } else { s.wrong++; }
    s.log.push({ n, correct });
    if (isPro()) {
      if (correct) clearMissed(n); else addMissed(n);
      srsMark(n, correct);
    } else if (!correct) {
      addMissed(n);
    } else {
      clearMissed(n);
    }
    const r = s.rules;
    s.i++;
    s.shown = false;
    if (s.stopEarly && (s.correct >= r.pass || s.wrong >= r.failWrong)) s.done = true;
    if (s.i >= s.list.length) s.done = true;
    if (s.done) {
      s.passed = s.correct >= r.pass;
      state.history.unshift({ date: Date.now(), kind: s.kind, correct: s.correct, wrong: s.wrong, asked: s.log.length, passed: s.passed });
      state.history = state.history.slice(0, 50);
      if (s.kind === "diagnostic") state.diagnosticDone = true;
    }
    save();
    renderTest();
  }

  function renderResult() {
    const s = session;
    const missedNow = s.log.filter(x => !x.correct).map(x => x.n);
    let why = "";
    if (s.stopEarly && s.passed) why = "This practice stopped because you reached " + s.rules.pass + " correct answers.";
    else if (s.stopEarly && s.wrong >= s.rules.failWrong) why = "This practice stopped because you reached " + s.rules.failWrong + " wrong answers.";
    root.innerHTML = '<div class="app-panel"><h2 style="margin-top:0">' + esc(s.title) + ': result</h2>' +
      '<p class="q-text ' + (s.passed ? "result-pass" : "result-fail") + '">' + (s.passed ? "Passed" : "Not passed yet") + "</p>" +
      "<p>You answered <strong>" + s.correct + "</strong> correctly and <strong>" + s.wrong + "</strong> wrong, out of " + s.log.length + " questions asked. You need " + s.rules.pass + " correct to pass.</p>" +
      (why ? "<p>" + why + "</p>" : "") +
      (missedNow.length ? "<p>Questions to review: " + missedNow.map(n => n).join(", ") + ".</p>" : "<p>You did not miss any questions. Well done.</p>") +
      '<p class="small">This is practice only. Your real result comes from your USCIS interview.</p>' +
      (!isPro() && missedNow.length ? '<p class="locked">Your missed questions are saved in this browser. Reviewing them as flashcards is part of Pro ($' + CFG.price + ', one time). You can also find any question by number in the <a href="./128-civics-questions-study-guide.html">free study guide</a>.</p>' : "") +
      '<div class="actions"><button class="btn primary" type="button" data-mode="' + s.kind + '">Try again</button>' +
      (isPro() && state.missed.length ? '<button class="btn" type="button" data-mode="missed">Review missed questions</button>' : "") +
      '<button class="btn" type="button" data-act="home">Back to practice menu</button></div></div>';
    focusHeading();
  }

  function renderReview() {
    const s = session;
    const title = s.kind === "missed" ? "Review missed questions" : "Spaced review";
    if (!s.list.length || s.i >= s.list.length) {
      root.innerHTML = '<div class="app-panel"><h2 style="margin-top:0">' + title + "</h2>" +
        (s.list.length ? "<p>Done. You knew " + s.right + ". You want to study " + s.again + " again.</p>" :
          "<p>" + (s.kind === "missed" ? "You have no missed questions saved right now." : "No questions are due for review right now. Answer questions in a practice test, and they will come back here over time.") + "</p>") +
        '<div class="actions"><button class="btn" type="button" data-act="home">Back to practice menu</button></div></div>';
      focusHeading();
      return;
    }
    const q = byN.get(s.list[s.i]);
    root.innerHTML = '<div class="app-panel"><h2 style="margin-top:0">' + title + "</h2>" +
      '<p class="progress"><span>Question ' + (s.i + 1) + " of " + s.list.length + "</span></p>" +
      "<p>" + tagsHtml(q) + "</p>" +
      '<p class="q-text">' + esc(q.question) + "</p>" +
      (needText(q) ? '<p class="small">' + needText(q) + "</p>" : "") +
      (s.shown ? answersHtml(q) + '<p><strong>Did you know the answer?</strong></p><div class="actions">' +
        '<button class="btn good" type="button" data-act="knew">Yes, I knew it</button>' +
        '<button class="btn bad" type="button" data-act="again">No, ask me again later</button></div>'
        : '<div class="actions"><button class="btn primary" type="button" data-act="show">Show answers</button></div>') +
      '<div class="actions"><button class="btn" type="button" data-act="home">Back to practice menu</button></div></div>';
    focusHeading();
  }
  function markReview(knew) {
    const s = session;
    const n = s.list[s.i];
    srsMark(n, knew);
    if (knew) { s.right++; if (s.kind === "missed") clearMissed(n); }
    else { s.again++; addMissed(n); }
    s.i++; s.shown = false;
    save();
    renderReview();
  }

  function renderHistory() {
    const rows = state.history.map(h => {
      const names = { diagnostic: "Short practice test", interview: "Practice interview", interview20: "65/20 practice interview" };
      return "<tr><td>" + esc(new Date(h.date).toLocaleString()) + "</td><td>" + esc(names[h.kind] || h.kind) + "</td><td>" + h.correct + "</td><td>" + h.wrong + "</td><td>" + h.asked + "</td><td>" + (h.passed ? "Passed" : "Not passed") + "</td></tr>";
    }).join("");
    root.innerHTML = '<div class="app-panel"><h2 style="margin-top:0">Progress history</h2>' +
      (rows ? '<div class="table-wrap"><table class="history"><thead><tr><th>Date</th><th>Practice</th><th>Correct</th><th>Wrong</th><th>Asked</th><th>Result</th></tr></thead><tbody>' + rows + "</tbody></table></div>" : "<p>No practice tests saved yet.</p>") +
      '<p class="small">History is saved only in this browser.</p>' +
      '<div class="actions"><button class="btn" type="button" data-act="home">Back to practice menu</button></div></div>';
    focusHeading();
  }

  function renderSheet() {
    const list = state.missed.slice().sort((a, b) => a - b).map(n => byN.get(n));
    root.innerHTML = '<div class="app-panel"><h2 style="margin-top:0">Printable review sheet</h2>' +
      (list.length ? '<p>Your missed questions, with the official accepted answers.</p><button class="btn primary no-print" type="button" data-act="print">Print this sheet</button>' +
        list.map(q => '<div class="qitem"><h3><span class="num">' + q.n + ".</span>" + esc(q.question) + (q.star ? ' <span class="star">*</span>' : "") + "</h3><ul>" + q.answers.map(a => "<li>" + esc(a) + "</li>").join("") + "</ul></div>").join("")
        : "<p>You have no missed questions saved right now. Missed questions from practice tests appear here.</p>") +
      '<div class="actions no-print"><button class="btn" type="button" data-act="home">Back to practice menu</button></div></div>';
    focusHeading();
  }

  function renderLocked(feature) {
    const url = checkoutUrl();
    root.innerHTML = '<div class="app-panel"><h2 style="margin-top:0">' + esc(feature) + " is part of Pro</h2>" +
      '<div class="locked"><p>All 128 official questions and answers are free, and so are the flashcards and the short practice test. USCIS publishes the official questions free on its website.</p>' +
      "<p>Pro adds the full practice interviews, missed-question review, spaced review, progress history, and a printable review sheet. It is $" + CFG.price + ", paid once.</p>" +
      (url ? '<p><a class="btn primary" href="' + esc(url) + '">Get Pro for $' + CFG.price + "</a></p>" : "<p>Pro is not available to buy yet.</p>") +
      '<p class="small"><a href="./unlock.html#restore">Already bought Pro? Restore it here.</a></p></div>' +
      '<div class="actions"><button class="btn" type="button" data-act="home">Back to practice menu</button></div></div>';
    focusHeading();
  }

  function focusHeading() {
    const h = root.querySelector("h2");
    if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: false }); }
  }

  const PRO_MODES = { interview: "The practice interview", interview20: "The 65/20 practice interview", missed: "Missed-question review", srs: "Spaced review", history: "Progress history", sheet: "The printable review sheet" };

  root.addEventListener("click", e => {
    const t = e.target.closest("button");
    if (!t) return;
    const mode = t.dataset.mode;
    if (mode) {
      if (PRO_MODES[mode] && !isPro()) return renderLocked(PRO_MODES[mode]);
      if (mode === "cards") return startCards(false);
      if (mode === "cards20") return startCards(true);
      if (["diagnostic", "interview", "interview20"].includes(mode)) return startTest(mode);
      if (mode === "missed" || mode === "srs") return startReview(mode);
      if (mode === "history") return renderHistory();
      if (mode === "sheet") return renderSheet();
    }
    if (t.dataset.filter && session && session.type === "cards") { setCardsList(t.dataset.filter); return renderCards(); }
    const act = t.dataset.act;
    if (!act) return;
    if (act === "home") return home();
    if (act === "print") { window.print(); return; }
    if (!session) return;
    if (act === "show") { session.shown = true; return session.type === "cards" ? renderCards() : session.type === "test" ? renderTest() : renderReview(); }
    if (session.type === "cards") {
      if (act === "next" && session.i < session.list.length - 1) { session.i++; session.shown = false; return renderCards(); }
      if (act === "prev" && session.i > 0) { session.i--; session.shown = false; return renderCards(); }
      if (act === "jump") {
        const v = parseInt((document.getElementById("jump") || {}).value, 10);
        const idx = session.list.findIndex(q => q.n === v);
        if (idx >= 0) { session.i = idx; session.shown = false; renderCards(); }
        else { const h = document.getElementById("jump-help"); if (h) h.textContent = "That question is not in this list. Use a number from this list."; }
        return;
      }
    }
    if (session.type === "test" && session.shown && !session.done) {
      if (act === "right") return markTest(true);
      if (act === "wrong") return markTest(false);
    }
    if (session.type === "review" && session.shown) {
      if (act === "knew") return markReview(true);
      if (act === "again") return markReview(false);
    }
  });

  window.addEventListener("storage", e => { if (e.key === STORE) { state = load(); if (!session) home(); } });
  home();

  // Recheck purchased licenses at most once a day when online. Keep offline access
  // if the network is unavailable; remove access only if the server rejects it.
  L.watch({
    cfg: CFG,
    get: () => state.license,
    set: lic => {
      const wasPro = isPro();
      state.license = lic;
      save();
      if (wasPro !== isPro()) {
        if (!session) home();
      }
    }
  });
})();
