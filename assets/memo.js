/* Mémos — boutons "Copier" et filtre de l'index. Aucune dépendance. */
(function () {
  "use strict";

  function fold(s) {
    return (s || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  }

  function fallbackCopy(text) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    return ok;
  }

  function flash(btn, label, ok) {
    var old = btn.getAttribute("data-label") || "Copier";
    btn.textContent = label;
    btn.classList.toggle("ok", ok);
    setTimeout(function () { btn.textContent = old; btn.classList.remove("ok"); }, 1400);
  }

  document.querySelectorAll(".code .copy").forEach(function (btn) {
    btn.setAttribute("data-label", btn.textContent);
    btn.addEventListener("click", function () {
      var code = btn.parentElement.querySelector("code");
      var text = code.textContent.replace(/\n$/, "");
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(
          function () { flash(btn, "Copié", true); },
          function () { flash(btn, fallbackCopy(text) ? "Copié" : "Échec", true); }
        );
      } else {
        flash(btn, fallbackCopy(text) ? "Copié" : "Échec", true);
      }
    });
  });

  /* Index : recherche texte + filtre par tag */
  var q = document.getElementById("q");
  if (!q) return;
  var items = Array.prototype.slice.call(document.querySelectorAll(".memo"));
  var chips = Array.prototype.slice.call(document.querySelectorAll(".chip"));
  var count = document.getElementById("count");
  var none = document.getElementById("none");
  var activeTag = "";

  function apply() {
    var terms = fold(q.value).split(/\s+/).filter(Boolean);
    var shown = 0;
    items.forEach(function (li) {
      var hay = li.getAttribute("data-text");
      var tags = " " + li.getAttribute("data-tags") + " ";
      var ok = terms.every(function (t) { return hay.indexOf(t) !== -1; }) &&
               (!activeTag || tags.indexOf(" " + activeTag + " ") !== -1);
      li.hidden = !ok;
      if (ok) shown++;
    });
    count.textContent = shown + (shown > 1 ? " mémos" : " mémo");
    none.hidden = shown !== 0;
  }

  q.addEventListener("input", apply);
  chips.forEach(function (c) {
    c.addEventListener("click", function () {
      var t = c.getAttribute("data-tag");
      activeTag = activeTag === t ? "" : t;
      chips.forEach(function (o) { o.setAttribute("aria-pressed", String(o.getAttribute("data-tag") === activeTag)); });
      apply();
    });
  });
  apply();
})();
