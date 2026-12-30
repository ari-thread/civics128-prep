/* Free topic practice for the 2025 civics questions.
   Uses the official list in questions.js. Read the question, answer out loud,
   show the accepted answers, and mark yourself. Nothing is saved or sent. */
(function () {
  "use strict";
  var root = document.getElementById("topic-app");
  var Q = window.CIVICS_QUESTIONS || [];
  if (!root || !Q.length) return;
  var TOPICS = [
    ["all", "All 128 questions", function () { return true; }],
    ["principles", "Principles of American Government", function (q) { return q.subsection === "Principles of American Government"; }],
    ["system", "System of Government", function (q) { return q.subsection === "System of Government"; }],
    ["rights", "Rights and Responsibilities", function (q) { return q.subsection === "Rights and Responsibilities"; }],
    ["colonial", "Colonial Period and Independence", function (q) { return q.subsection === "Colonial Period and Independence"; }],
    ["1800s", "1800s", function (q) { return q.subsection === "1800s"; }],
    ["recent", "Recent American History", function (q) { return q.subsection.indexOf("Recent American History") === 0; }],
    ["symbols", "Symbols and Holidays", function (q) { return q.section === "Symbols and Holidays"; }],
    ["star", "The 20 questions for 65/20", function (q) { return q.star; }]
  ];
  var s = { topic: "all", order: "list", list: [], i: 0, shown: false, right: 0, wrong: 0, done: {} };

  function esc(t) { return String(t).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function topicById(id) { for (var k = 0; k < TOPICS.length; k++) if (TOPICS[k][0] === id) return TOPICS[k]; return TOPICS[0]; }
  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function setTopic(id, order) {
    s.topic = topicById(id)[0];
    s.order = order || s.order;
    var list = Q.filter(topicById(s.topic)[2]);
    s.list = s.order === "random" ? shuffle(list) : list;
    s.i = 0; s.shown = false; s.right = 0; s.wrong = 0; s.done = {};
  }
  function needText(q) {
    if (q.need > 1) return "This question asks for " + q.need + " answers.";
    return "";
  }
  function render(focus) {
    var t = topicById(s.topic);
    var buttons = TOPICS.map(function (x) {
      var n = Q.filter(x[2]).length;
      return '<button class="btn" type="button" data-topic="' + x[0] + '" aria-pressed="' + (x[0] === s.topic) + '">' + esc(x[1]) + " (" + n + ")</button>";
    }).join("");
    var html = '<div class="app-panel"><h3 class="topic-title" tabindex="-1">Topic practice: ' + esc(t[1]) + "</h3>" +
      '<div class="filters" role="group" aria-label="Choose a topic">' + buttons + "</div>";
    if (!s.list.length) { root.innerHTML = html + "<p>No questions in this topic.</p></div>"; return; }
    var q = s.list[s.i];
    html += '<p class="progress"><span>Question ' + (s.i + 1) + " of " + s.list.length + '</span><span class="result-pass">Correct: ' + s.right + '</span><span class="result-fail">Wrong: ' + s.wrong + "</span></p>";
    html += "<p>" + '<span class="tag">' + esc(q.subsection) + "</span>" + (q.star ? '<span class="tag star-tag">65/20 question *</span>' : "") + "</p>";
    html += '<p class="q-text"><span class="num">' + q.n + ".</span> " + esc(q.question) + "</p>";
    if (needText(q)) html += '<p class="small">' + needText(q) + "</p>";
    html += "<p>Say your answer out loud. Then check it.</p>";
    if (!s.shown) {
      html += '<div class="actions"><button class="btn primary" type="button" data-act="show">Show answers</button></div>';
    } else {
      html += '<div class="answers"><h4>Accepted answers</h4><ul>' + q.answers.map(function (a) { return "<li>" + esc(a) + "</li>"; }).join("") + "</ul></div>";
      if ([23, 29, 30, 38, 39, 57, 61, 62].indexOf(q.n) >= 0) html += '<p class="small">This answer depends on where you live or on who holds the office now. See <a href="./current-officials-2026-2027.html">current officials and state answers</a>.</p>';
      if (!s.done[s.i]) {
        html += '<p><strong>Did you answer correctly?</strong></p><div class="actions"><button class="btn good" type="button" data-act="right">Yes, I was correct</button> <button class="btn bad" type="button" data-act="wrong">No, I was wrong</button></div>';
      }
    }
    html += '<div class="actions"><button class="btn" type="button" data-act="prev"' + (s.i === 0 ? " disabled" : "") + '>\u2190 Previous</button>' +
      '<button class="btn" type="button" data-act="next"' + (s.i >= s.list.length - 1 ? " disabled" : "") + '>Next \u2192</button>' +
      '<button class="btn" type="button" data-act="shuffle" aria-pressed="' + (s.order === "random") + '">Shuffle</button>' +
      '<button class="btn" type="button" data-act="restart">Start again</button></div>';
    html += '<p class="small">Your marks here are only for this visit. They are not saved.</p></div>';
    root.innerHTML = html;
    if (focus) { var h = root.querySelector(".topic-title"); if (h) h.focus(); }
  }
  root.addEventListener("click", function (ev) {
    var b = ev.target.closest("button");
    if (!b) return;
    if (b.dataset.topic) { setTopic(b.dataset.topic); render(false); var nb = root.querySelector('[data-topic="' + s.topic + '"]'); if (nb) nb.focus(); return; }
    var a = b.dataset.act;
    if (a === "show") { s.shown = true; render(false); var y = root.querySelector('[data-act="right"]'); if (y) y.focus(); }
    else if (a === "right" || a === "wrong") {
      if (!s.done[s.i]) { s.done[s.i] = a; if (a === "right") s.right++; else s.wrong++; }
      if (s.i < s.list.length - 1) { s.i++; s.shown = false; }
      render(false);
      var sh = root.querySelector('[data-act="show"]') || root.querySelector('[data-act="restart"]'); if (sh) sh.focus();
    }
    else if (a === "next" && s.i < s.list.length - 1) { s.i++; s.shown = false; render(false); }
    else if (a === "prev" && s.i > 0) { s.i--; s.shown = false; render(false); }
    else if (a === "shuffle") { setTopic(s.topic, s.order === "random" ? "list" : "random"); render(false); }
    else if (a === "restart") { setTopic(s.topic); render(false); }
  });
  document.addEventListener("click", function (ev) {
    var a = ev.target.closest("a[data-topic-link]");
    if (!a) return;
    setTopic(a.getAttribute("data-topic-link"), "list");
    render(false);
  });
  var want = (location.hash.match(/topic=([a-z0-9]+)/) || [])[1];
  setTopic(want || "all", "list");
  render(false);
})();
