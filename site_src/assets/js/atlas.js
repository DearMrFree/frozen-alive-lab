/* atlas.js — the knowledge graph on atlas.html.
   Reads data/graph.json (written by the build), lays it out with a small force simulation,
   and lets the reader filter, search, pan, zoom and select. No dependencies. */
(function () {
  "use strict";
  var host = document.getElementById("atlas");
  if (!host) return;
  var svg = host.querySelector(".atlas-svg");
  var panel = host.querySelector(".atlas-panel");
  var NS = "http://www.w3.org/2000/svg";
  var R = { programme: 15, chapter: 7, claim: 6, study: 8, paper: 4, lab: 6, dataset: 5, funding: 6 };
  var TYPE_LABEL = { programme: "Programme", chapter: "Chapter", claim: "Claim", study: "Study",
    paper: "Paper", lab: "Laboratory", dataset: "Dataset", funding: "Funding" };
  var W = 1200, Hh = 820;

  function el(name, attrs, parent) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  fetch("data/graph.json").then(function (r) { return r.json(); }).then(start).catch(function () {
    panel.innerHTML = "<p>The graph data could not be loaded.</p>";
  });

  function start(g) {
    var nodes = g.nodes, byId = {}, adj = {};
    nodes.forEach(function (n, i) { n.i = i; byId[n.id] = n; adj[n.id] = []; });
    var edges = g.edges.filter(function (e) { return byId[e[0]] && byId[e[1]]; }).map(function (e) {
      adj[e[0]].push(e[1]); adj[e[1]].push(e[0]);
      return { s: byId[e[0]], t: byId[e[1]] };
    });

    // ---- layout: programmes on a ring, everything else seeded near a neighbour, then relaxed
    var progs = nodes.filter(function (n) { return n.type === "programme"; });
    progs.forEach(function (n, k) {
      var a = (k / progs.length) * Math.PI * 2 - Math.PI / 2;
      n.x = W / 2 + Math.cos(a) * 250; n.y = Hh / 2 + Math.sin(a) * 230;
    });
    var seed = 7;
    function rnd() { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }
    nodes.forEach(function (n) {
      if (n.x != null) return;
      var nb = adj[n.id].map(function (id) { return byId[id]; }).filter(function (m) { return m.x != null; })[0];
      n.x = (nb ? nb.x : W / 2) + (rnd() - 0.5) * 120;
      n.y = (nb ? nb.y : Hh / 2) + (rnd() - 0.5) * 120;
    });
    nodes.forEach(function (n) { n.vx = 0; n.vy = 0; n.deg = adj[n.id].length; });
    for (var it = 0; it < 360; it++) {
      var alpha = 1 - it / 360;
      for (var a = 0; a < nodes.length; a++) {
        var p = nodes[a];
        for (var b = a + 1; b < nodes.length; b++) {
          var q = nodes[b], dx = p.x - q.x, dy = p.y - q.y, d2 = dx * dx + dy * dy + 0.01;
          if (d2 > 25600) continue;
          var f = 300 / d2;
          p.vx += dx * f; p.vy += dy * f; q.vx -= dx * f; q.vy -= dy * f;
        }
      }
      edges.forEach(function (e) {
        var dx = e.t.x - e.s.x, dy = e.t.y - e.s.y, d = Math.sqrt(dx * dx + dy * dy) || 1;
        var want = (e.s.type === "programme" || e.t.type === "programme") ? 110 : 42;
        var f = (d - want) * 0.02;
        e.s.vx += dx / d * f; e.s.vy += dy / d * f; e.t.vx -= dx / d * f; e.t.vy -= dy / d * f;
      });
      nodes.forEach(function (n) {
        n.vx += (W / 2 - n.x) * 0.02; n.vy += (Hh / 2 - n.y) * 0.02;
        if (n.type === "programme") { n.vx *= 0.3; n.vy *= 0.3; }
        n.x += n.vx * alpha; n.y += n.vy * alpha; n.vx *= 0.55; n.vy *= 0.55;
      });
    }

    // ---- draw
    svg.setAttribute("viewBox", "0 0 " + W + " " + Hh);
    var view = el("g", { "class": "atlas-view" }, svg);
    var gE = el("g", { "class": "atlas-edges" }, view);
    var gN = el("g", { "class": "atlas-nodes" }, view);
    var gL = el("g", { "class": "atlas-labels" }, view);
    edges.forEach(function (e) {
      e.el = el("line", { x1: e.s.x, y1: e.s.y, x2: e.t.x, y2: e.t.y }, gE);
    });
    nodes.forEach(function (n) {
      var cls = "an t-" + n.type + (n.grade ? " g-" + n.grade : "");
      n.el = el("circle", { cx: n.x, cy: n.y, r: R[n.type] || 5, "class": cls, tabindex: "0" }, gN);
      var t = el("title", {}, n.el); t.textContent = n.label;
      n.el.addEventListener("click", function (ev) { ev.stopPropagation(); select(n); });
      n.el.addEventListener("keydown", function (ev) { if (ev.key === "Enter") select(n); });
      n.el.addEventListener("pointerdown", function (ev) { dragNode(ev, n); });
      if (n.type === "programme") {
        n.lab = el("text", { x: n.x, y: n.y - 20, "class": "al al-prog" }, gL);
        n.lab.textContent = n.label;
      }
    });

    // ---- pan and zoom, starting fitted to the graph
    var tx = 0, ty = 0, k = 1;
    function apply() { view.setAttribute("transform", "translate(" + tx + "," + ty + ") scale(" + k + ")"); }
    (function fit() {
      var x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      nodes.forEach(function (n) { x0 = Math.min(x0, n.x); y0 = Math.min(y0, n.y); x1 = Math.max(x1, n.x); y1 = Math.max(y1, n.y); });
      var pad = 40;
      k = Math.min(W / (x1 - x0 + 2 * pad), Hh / (y1 - y0 + 2 * pad), 2.2);
      tx = W / 2 - (x0 + x1) / 2 * k; ty = Hh / 2 - (y0 + y1) / 2 * k;
      apply();
      var grow = k < 1 ? Math.pow(1 / k, 0.75) : 1;
      nodes.forEach(function (n) { n.el.setAttribute("r", (R[n.type] || 5) * grow); });
      svg.style.setProperty("--al-scale", grow);
    })();
    svg.addEventListener("wheel", function (ev) {
      ev.preventDefault();
      var pt = toSvg(ev), nk = Math.max(0.4, Math.min(5, k * (ev.deltaY < 0 ? 1.15 : 0.87)));
      tx = pt.x - (pt.x - tx) * nk / k; ty = pt.y - (pt.y - ty) * nk / k; k = nk; apply();
    }, { passive: false });
    function toSvg(ev) {
      var r = svg.getBoundingClientRect();
      return { x: (ev.clientX - r.left) * W / r.width, y: (ev.clientY - r.top) * Hh / r.height };
    }
    svg.addEventListener("pointerdown", function (ev) {
      if (ev.target !== svg) return;
      var s = toSvg(ev), ox = tx, oy = ty;
      function mv(e) { var p = toSvg(e); tx = ox + p.x - s.x; ty = oy + p.y - s.y; apply(); }
      function up() { window.removeEventListener("pointermove", mv); window.removeEventListener("pointerup", up); }
      window.addEventListener("pointermove", mv); window.addEventListener("pointerup", up);
    });
    svg.addEventListener("click", function (ev) { if (ev.target === svg) clear(); });
    function dragNode(ev, n) {
      ev.stopPropagation();
      var moved = false;
      function mv(e) {
        var p = toSvg(e); moved = true;
        n.x = (p.x - tx) / k; n.y = (p.y - ty) / k; place(n);
      }
      function up() { window.removeEventListener("pointermove", mv); window.removeEventListener("pointerup", up); }
      window.addEventListener("pointermove", mv); window.addEventListener("pointerup", up);
    }
    function place(n) {
      n.el.setAttribute("cx", n.x); n.el.setAttribute("cy", n.y);
      if (n.lab) { n.lab.setAttribute("x", n.x); n.lab.setAttribute("y", n.y - 20); }
      edges.forEach(function (e) {
        if (e.s === n) { e.el.setAttribute("x1", n.x); e.el.setAttribute("y1", n.y); }
        if (e.t === n) { e.el.setAttribute("x2", n.x); e.el.setAttribute("y2", n.y); }
      });
    }

    // ---- selection
    var hidden = {};
    var temp = [];
    function clear() {
      host.classList.remove("has-sel");
      nodes.forEach(function (n) { n.el.classList.remove("sel", "nb"); });
      edges.forEach(function (e) { e.el.classList.remove("hl"); });
      temp.forEach(function (t) { t.remove(); }); temp = [];
    }
    function select(n) {
      clear();
      host.classList.add("has-sel");
      n.el.classList.add("sel");
      var nbs = adj[n.id].map(function (id) { return byId[id]; }).filter(function (m) { return !hidden[m.type]; });
      nbs.forEach(function (m) {
        m.el.classList.add("nb");
        if (m.type !== "programme") {
          var t = el("text", { x: m.x + 8, y: m.y + 3, "class": "al" }, gL);
          t.textContent = m.label.length > 48 ? m.label.slice(0, 46) + "…" : m.label; temp.push(t);
        }
      });
      edges.forEach(function (e) { if (e.s === n || e.t === n) e.el.classList.add("hl"); });
      var groups = {};
      nbs.forEach(function (m) { (groups[m.type] = groups[m.type] || []).push(m); });
      var html = '<p class="ap-type">' + esc(TYPE_LABEL[n.type] || n.type) + ' · <code>' + esc(n.id) + "</code>" +
        (n.grade ? ' <span class="badge g-' + n.grade + '">' + esc(n.grade) + "</span>" : "") +
        (n.status ? ' <span class="muted">' + esc(n.status) + "</span>" : "") + "</p>" +
        "<h3>" + esc(n.label) + "</h3>" + (n.detail ? "<p>" + esc(n.detail) + "</p>" : "") +
        '<p><a href="' + esc(n.url) + '">Open &rarr;</a></p>';
      Object.keys(TYPE_LABEL).forEach(function (t) {
        if (!groups[t]) return;
        html += "<h4>" + esc(TYPE_LABEL[t]) + " (" + groups[t].length + ")</h4><ul>" + groups[t].map(function (m) {
          return '<li><a href="#" data-node="' + esc(m.id) + '">' + esc(m.id) + "</a> " + esc(m.label.slice(0, 90)) + "</li>";
        }).join("") + "</ul>";
      });
      panel.innerHTML = html;
      panel.querySelectorAll("a[data-node]").forEach(function (a) {
        a.addEventListener("click", function (ev) { ev.preventDefault(); select(byId[a.getAttribute("data-node")]); });
      });
    }

    // ---- filters and search
    host.querySelectorAll(".atlas-tools input[type=checkbox]").forEach(function (cb) {
      cb.addEventListener("change", function () {
        var t = cb.getAttribute("data-type");
        hidden[t] = !cb.checked;
        nodes.forEach(function (n) {
          if (n.type === t) { n.el.style.display = cb.checked ? "" : "none"; if (n.lab) n.lab.style.display = n.el.style.display; }
        });
        edges.forEach(function (e) {
          e.el.style.display = (hidden[e.s.type] || hidden[e.t.type]) ? "none" : "";
        });
      });
    });
    var search = host.querySelector(".atlas-search");
    search.addEventListener("keydown", function (ev) {
      if (ev.key !== "Enter") return;
      var q = search.value.trim().toLowerCase();
      if (!q) return;
      var hit = nodes.filter(function (n) { return n.id.toLowerCase() === q; })[0] ||
        nodes.filter(function (n) { return n.label.toLowerCase().indexOf(q) >= 0; })[0];
      if (hit) select(hit);
    });
    var m = location.hash.match(/node=([A-Za-z0-9\-]+)/);
    if (m && byId[m[1]]) select(byId[m[1]]);
  }
})();
