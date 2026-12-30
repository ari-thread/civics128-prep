/* Filing-date helper. States the USCIS rule for which civics test applies.
   The date stays in the browser. It is not sent or saved anywhere. */
(function () {
  "use strict";
  const form = document.getElementById("filing-form");
  const out = document.getElementById("filing-result");
  if (!form || !out) return;
  const CUTOFF = "2025-10-20";
  const RULE_2008 = "USCIS says: “Aliens who filed a naturalization application before October 20, 2025, must take the 2008 Naturalization Civics Test.”";
  const RULE_2025 = "USCIS says: “Aliens who file a naturalization application on or after October 20, 2025, must take the 2025 Naturalization Civics Test.”";
  const SOURCE = ' Source: <a href="https://www.uscis.gov/policy-manual/volume-12-part-e-chapter-2" rel="noopener">USCIS Policy Manual, Volume 12, Part E, Chapter 2</a>.';

  function validDate(v) {
    const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v);
    if (!m) return false;
    const y = +m[1], mo = +m[2], d = +m[3];
    if (y < 1900 || y > 2100) return false;
    const dt = new Date(Date.UTC(y, mo - 1, d));
    return dt.getUTCFullYear() === y && dt.getUTCMonth() === mo - 1 && dt.getUTCDate() === d;
  }
  function show(html) { out.innerHTML = html; }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    const v = (document.getElementById("filing-date").value || "").trim();
    if (!v) {
      show('<p class="note">Please enter the date your Form N-400 was filed. If you do not know it, check your USCIS receipt notice or your USCIS online account, or ask USCIS.</p>');
      return;
    }
    if (!validDate(v)) {
      show('<p class="note">That date could not be read. Please enter a real date.</p>');
      return;
    }
    const nice = new Date(v + "T00:00:00Z").toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric", timeZone: "UTC" });
    let html;
    if (v < CUTOFF) {
      html = "<p><strong>Filing date: " + nice + ".</strong> This date is before October 20, 2025.</p><p>" + RULE_2008 + SOURCE + "</p>" +
        '<p>This site covers the 2025 test (128 questions). For the 2008 test, use the <a href="https://www.uscis.gov/citizenship/find-study-materials-and-resources/study-for-the-test" rel="noopener">USCIS study materials for the 2008 test</a>.</p>';
    } else {
      html = "<p><strong>Filing date: " + nice + ".</strong> This date is on or after October 20, 2025.</p><p>" + RULE_2025 + SOURCE + "</p>" +
        (v === CUTOFF ? "<p>October 20, 2025 is the first day of the 2025 test.</p>" : "") +
        '<p>You can study with the <a href="./128-civics-questions-study-guide.html">128 questions and answers</a> or the <a href="./index.html#app">practice flashcards</a>.</p>';
    }
    html += '<p class="small">This tool only shows the USCIS rule for the date you typed. It is not legal advice, and it does not decide anything about your case. If your filing date is unclear, check with USCIS.</p>';
    show(html);
  });
  form.addEventListener("reset", function () { out.innerHTML = ""; });
})();
