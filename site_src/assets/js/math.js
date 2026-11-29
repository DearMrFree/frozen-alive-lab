/* math.js — render LaTeX with KaTeX once the page and the library are ready. */
(function () {
  "use strict";
  function go() {
    if (!window.renderMathInElement) return;
    // Lab pages talk about money, so a bare $ is a currency sign there, never math.
    var lab = document.body.classList.contains("kind-lab");
    var delims = [
      { left: "\\[", right: "\\]", display: true },
      { left: "\\(", right: "\\)", display: false },
    ];
    if (!lab) {
      delims.unshift({ left: "$$", right: "$$", display: true });
      delims.push({ left: "$", right: "$", display: false });
    }
    window.renderMathInElement(document.querySelector("main") || document.body, {
      delimiters: delims,
      ignoredClasses: ["data-table", "no-math", "stat-grid", "prog-grid"],
      ignoredTags: ["script", "noscript", "style", "textarea", "pre", "code", "option"],
      throwOnError: false,
    });
  }
  if (document.readyState === "loading") window.addEventListener("DOMContentLoaded", go);
  else go();
})();
