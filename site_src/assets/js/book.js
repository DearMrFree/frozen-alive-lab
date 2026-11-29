/* book.js — reading-surface behaviour: theme, navigation, table sorting and filtering, search. */
(function () {
  "use strict";

  // ---------------------------------------------------------------- theme
  var root = document.documentElement;
  var stored = null;
  try { stored = localStorage.getItem("fa-theme"); } catch (e) { /* private mode */ }
  if (stored === "dark" || stored === "light") root.setAttribute("data-theme", stored);
  var tt = document.querySelector(".theme-toggle");
  if (tt) tt.addEventListener("click", function () {
    var now = root.getAttribute("data-theme");
    if (!now) now = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
    var next = now === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    try { localStorage.setItem("fa-theme", next); } catch (e) { /* ignore */ }
    window.dispatchEvent(new CustomEvent("fa:theme", { detail: next }));
  });

  // ---------------------------------------------------------------- mobile nav
  var nav = document.querySelector(".nav-toggle");
  if (nav) nav.addEventListener("click", function () {
    var open = document.body.classList.toggle("nav-open");
    nav.setAttribute("aria-expanded", open ? "true" : "false");
  });
  document.addEventListener("click", function (e) {
    if (document.body.classList.contains("nav-open") &&
        !e.target.closest(".sidenav") && !e.target.closest(".nav-toggle")) {
      document.body.classList.remove("nav-open");
      if (nav) nav.setAttribute("aria-expanded", "false");
    }
  });
  var here = document.querySelector(".nav-list li.here");
  if (here && here.scrollIntoView) {
    var sn = document.querySelector(".sidenav");
    if (sn && here.offsetTop > sn.clientHeight - 80) sn.scrollTop = here.offsetTop - sn.clientHeight / 2;
  }

  // ---------------------------------------------------------------- table filter
  document.querySelectorAll(".tbl-filter").forEach(function (input) {
    var table = document.getElementById(input.dataset.for);
    var count = document.querySelector('.tbl-count[data-for="' + input.dataset.for + '"]');
    if (!table) return;
    var rows = Array.prototype.slice.call(table.tBodies[0].rows);
    function show(n) { if (count) count.textContent = n === rows.length ? "" : n + " of " + rows.length; }
    var timer;
    input.addEventListener("input", function () {
      clearTimeout(timer);
      timer = setTimeout(function () {
        var terms = input.value.toLowerCase().split(/\s+/).filter(Boolean);
        var n = 0;
        rows.forEach(function (r) {
          var text = (r.dataset.text || (r.dataset.text = r.textContent.toLowerCase()));
          var hit = terms.every(function (t) { return text.indexOf(t) !== -1; });
          r.hidden = !hit;
          if (hit) n++;
        });
        show(n);
      }, 90);
    });
  });

  // ---------------------------------------------------------------- table sort
  document.querySelectorAll("table.sortable").forEach(function (table) {
    var ths = Array.prototype.slice.call(table.tHead.rows[0].cells);
    ths.forEach(function (th, i) {
      th.tabIndex = 0;
      function sort() {
        var dir = th.getAttribute("aria-sort") === "ascending" ? -1 : 1;
        ths.forEach(function (o) { o.removeAttribute("aria-sort"); });
        th.setAttribute("aria-sort", dir === 1 ? "ascending" : "descending");
        var body = table.tBodies[0];
        var rows = Array.prototype.slice.call(body.rows);
        rows.sort(function (a, b) {
          var x = a.cells[i] ? a.cells[i].textContent.trim() : "";
          var y = b.cells[i] ? b.cells[i].textContent.trim() : "";
          var nx = parseFloat(x.replace(/[^0-9.\-]/g, "")), ny = parseFloat(y.replace(/[^0-9.\-]/g, ""));
          var numeric = !isNaN(nx) && !isNaN(ny) && /[0-9]/.test(x) && /[0-9]/.test(y);
          if (numeric) return (nx - ny) * dir;
          return x.localeCompare(y, undefined, { numeric: true }) * dir;
        });
        rows.forEach(function (r) { body.appendChild(r); });
      }
      th.addEventListener("click", sort);
      th.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); sort(); } });
    });
  });

  // ---------------------------------------------------------------- search (/)
  var overlay = null, index = null;
  function buildOverlay() {
    overlay = document.createElement("div");
    overlay.className = "search-overlay";
    overlay.innerHTML =
      '<div class="search-panel" role="dialog" aria-label="Search the book">' +
      '<input type="search" class="search-input" placeholder="Search the book…" aria-label="Search">' +
      '<div class="search-results" role="listbox"></div>' +
      '<p class="search-hint">Enter to open · Esc to close</p></div>';
    document.body.appendChild(overlay);
    var style = document.createElement("style");
    style.textContent =
      ".search-overlay{position:fixed;inset:0;background:rgba(12,14,18,.5);z-index:60;display:flex;align-items:flex-start;justify-content:center;padding:8vh 1rem}" +
      ".search-panel{background:var(--card);border:1px solid var(--rule-2);border-radius:12px;width:min(38rem,100%);box-shadow:0 20px 60px -20px rgba(0,0,0,.5);overflow:hidden;font-family:var(--sans)}" +
      ".search-input{width:100%;border:0;border-bottom:1px solid var(--rule);padding:.9rem 1.1rem;font-size:1rem;background:transparent;color:var(--ink);font-family:inherit}" +
      ".search-input:focus{outline:none}" +
      ".search-results{max-height:50vh;overflow-y:auto}" +
      ".search-results a{display:block;padding:.6rem 1.1rem;text-decoration:none;color:var(--ink);border-bottom:1px solid var(--rule)}" +
      ".search-results a:hover,.search-results a.sel{background:var(--paper-2)}" +
      ".search-results .t{font-weight:600;font-size:.92rem}" +
      ".search-results .s{font-size:.8rem;color:var(--muted);display:block;margin-top:.15rem;line-height:1.4}" +
      ".search-hint{margin:0;padding:.5rem 1.1rem;font-size:.72rem;color:var(--muted);border-top:1px solid var(--rule)}";
    document.head.appendChild(style);
    var input = overlay.querySelector(".search-input");
    var results = overlay.querySelector(".search-results");
    var sel = -1;
    function render(items) {
      results.innerHTML = items.map(function (r, i) {
        return '<a href="' + r.slug + '.html" class="' + (i === 0 ? "sel" : "") + '"><span class="t">' +
          (r.number ? r.number + ". " : "") + r.title + '</span><span class="s">' + r.snippet + "</span></a>";
      }).join("");
      sel = items.length ? 0 : -1;
    }
    function run() {
      var q = input.value.trim().toLowerCase();
      if (!q || !index) { results.innerHTML = ""; return; }
      var terms = q.split(/\s+/);
      var hits = [];
      index.forEach(function (p) {
        var low = p.text.toLowerCase(), title = p.title.toLowerCase();
        var score = 0, pos = -1;
        terms.forEach(function (t) {
          if (title.indexOf(t) !== -1) score += 12;
          var i = low.indexOf(t);
          if (i !== -1) { score += 3; if (pos < 0) pos = i; }
        });
        if (score > 0) {
          var start = Math.max(0, pos - 60);
          hits.push({ slug: p.slug, title: p.title, number: p.number, score: score,
            snippet: (start > 0 ? "…" : "") + p.text.slice(start, start + 170).trim() + "…" });
        }
      });
      hits.sort(function (a, b) { return b.score - a.score; });
      render(hits.slice(0, 12));
    }
    input.addEventListener("input", run);
    overlay.addEventListener("click", function (e) { if (e.target === overlay) close(); });
    input.addEventListener("keydown", function (e) {
      var links = results.querySelectorAll("a");
      if (e.key === "Escape") { close(); }
      else if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        if (!links.length) return;
        links[Math.max(sel, 0)].classList.remove("sel");
        sel = (sel + (e.key === "ArrowDown" ? 1 : -1) + links.length) % links.length;
        links[sel].classList.add("sel");
        links[sel].scrollIntoView({ block: "nearest" });
      } else if (e.key === "Enter" && sel >= 0 && links[sel]) { window.location = links[sel].href; }
    });
  }
  function open() {
    if (!overlay) buildOverlay();
    overlay.style.display = "flex";
    overlay.querySelector(".search-input").focus();
    if (!index) {
      fetch("search-index.json").then(function (r) { return r.json(); })
        .then(function (j) { index = j; }).catch(function () { index = []; });
    }
  }
  function close() { if (overlay) overlay.style.display = "none"; }
  document.addEventListener("keydown", function (e) {
    var tag = (e.target.tagName || "").toLowerCase();
    if (e.key === "/" && tag !== "input" && tag !== "textarea" && tag !== "select") { e.preventDefault(); open(); }
    if (e.key === "Escape") close();
    if (tag === "input" || tag === "textarea") return;
    var pager = null;
    if (e.key === "ArrowRight" && !e.metaKey && !e.ctrlKey) pager = document.querySelector(".pager.next");
    if (e.key === "ArrowLeft" && !e.metaKey && !e.ctrlKey) pager = document.querySelector(".pager.prev");
    if (pager) window.location = pager.href;
  });
  document.querySelectorAll('[data-action="search"]').forEach(function (b) {
    b.addEventListener("click", function (e) { e.preventDefault(); open(); });
  });
})();
