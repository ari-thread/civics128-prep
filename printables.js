/* Print options for the free printable civics flashcards and study sheets. */
(function () {
  "use strict";
  var form = document.getElementById("print-options");
  if (!form) return;
  var sheet = document.getElementById("print-sheet");
  function apply() {
    var set = (form.querySelector('input[name="set"]:checked') || {}).value || "all";
    var side = (form.querySelector('input[name="answers"]:checked') || {}).value || "show";
    var cards = sheet.querySelectorAll(".pcard");
    var n = 0;
    for (var i = 0; i < cards.length; i++) {
      var c = cards[i];
      var show = set === "all" || (set === "star" && c.dataset.star === "1") || c.dataset.topic === set;
      c.hidden = !show;
      if (show) n++;
    }
    sheet.classList.toggle("hide-answers", side === "hide");
    var count = document.getElementById("print-count");
    if (count) count.textContent = n + " cards selected.";
  }
  form.addEventListener("change", apply);
  var btn = document.getElementById("print-button");
  if (btn) btn.addEventListener("click", function () { window.print(); });
  apply();
})();
