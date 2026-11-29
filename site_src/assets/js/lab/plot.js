/* plot.js — a small SVG plotter for the lab. No dependencies, theme-aware, keyboard-reachable.
 * Everything it draws is styled by book.css so light and dark both work. */
(function (root) {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";
  var PALETTE = ["#2d6cdf", "#c6522a", "#1f8a70", "#8a5cd0", "#b0870f", "#4a4a55"];
  var PALETTE_DARK = ["#7fb0f5", "#f08b63", "#5fd0ae", "#b49ef0", "#e3bb5c", "#a9aab6"];

  function isDark() {
    var t = document.documentElement.getAttribute("data-theme");
    if (t) return t === "dark";
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  }
  function palette() { return isDark() ? PALETTE_DARK : PALETTE; }

  function el(name, attrs, parent) {
    var n = document.createElementNS(NS, name);
    for (var k in attrs) if (attrs[k] !== null && attrs[k] !== undefined) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  function niceTicks(lo, hi, want) {
    want = want || 5;
    if (!isFinite(lo) || !isFinite(hi) || lo === hi) return [lo];
    var span = Math.abs(hi - lo);
    var raw = span / want;
    var mag = Math.pow(10, Math.floor(Math.log10(raw)));
    var norm = raw / mag;
    var step = (norm < 1.5 ? 1 : norm < 3 ? 2 : norm < 7 ? 5 : 10) * mag;
    var ticks = [];
    var dir = hi > lo ? 1 : -1;
    var start = Math.ceil(Math.min(lo, hi) / step) * step;
    for (var v = start; v <= Math.max(lo, hi) + step * 1e-9; v += step) ticks.push(Math.round(v / step) * step);
    return dir === 1 ? ticks : ticks.reverse();
  }
  function fmt(v) {
    var a = Math.abs(v);
    if (a === 0) return "0";
    if (a >= 1000) return v.toFixed(0);
    if (a >= 100) return v.toFixed(0);
    if (a >= 10) return v.toFixed(a % 1 ? 1 : 0);
    if (a >= 1) return v.toFixed(a % 1 ? 1 : 0);
    if (a >= 0.1) return v.toFixed(2);
    return v.toPrecision(2);
  }

  /** opts: {x:{label,min,max,invert}, y:{...}, series:[{name,points:[[x,y]],color,dash,width}],
   *         markers:[{x,y,color,label}], bands:[{y0,y1,color,label}], height, caption} */
  function linePlot(mount, opts) {
    mount.innerHTML = "";
    var W = Math.max(320, mount.clientWidth || 560);
    var H = opts.height || Math.round(Math.min(380, Math.max(220, W * 0.56)));
    var m = { t: 12, r: 14, b: 38, l: 52 };
    var svg = el("svg", { class: "lab-plot", viewBox: "0 0 " + W + " " + H,
      role: "img", "aria-label": opts.alt || opts.caption || "plot" }, mount);
    var iw = W - m.l - m.r, ih = H - m.t - m.b;
    var all = [];
    (opts.series || []).forEach(function (s) { all = all.concat(s.points); });
    var xs = all.map(function (p) { return p[0]; }), ys = all.map(function (p) { return p[1]; });
    var x0 = opts.x.min !== undefined ? opts.x.min : Math.min.apply(null, xs);
    var x1 = opts.x.max !== undefined ? opts.x.max : Math.max.apply(null, xs);
    var y0 = opts.y.min !== undefined ? opts.y.min : Math.min.apply(null, ys);
    var y1 = opts.y.max !== undefined ? opts.y.max : Math.max.apply(null, ys);
    if (y0 === y1) { y1 = y0 + 1; }
    var X = function (v) { return m.l + ((v - x0) / (x1 - x0)) * iw; };
    var Y = function (v) { return m.t + ih - ((v - y0) / (y1 - y0)) * ih; };

    var grid = el("g", { class: "grid" }, svg);
    var axis = el("g", { class: "axis" }, svg);
    niceTicks(y0, y1, 5).forEach(function (t) {
      if (t < Math.min(y0, y1) - 1e-9 || t > Math.max(y0, y1) + 1e-9) return;
      el("line", { x1: m.l, x2: m.l + iw, y1: Y(t), y2: Y(t) }, grid);
      el("text", { x: m.l - 7, y: Y(t) + 3.5, "text-anchor": "end" }, axis).textContent = fmt(t);
    });
    niceTicks(x0, x1, 6).forEach(function (t) {
      if (t < Math.min(x0, x1) - 1e-9 || t > Math.max(x0, x1) + 1e-9) return;
      el("line", { x1: X(t), x2: X(t), y1: m.t, y2: m.t + ih }, grid);
      el("text", { x: X(t), y: m.t + ih + 15, "text-anchor": "middle" }, axis).textContent = fmt(t);
    });
    el("line", { x1: m.l, x2: m.l + iw, y1: m.t + ih, y2: m.t + ih }, axis);
    el("line", { x1: m.l, x2: m.l, y1: m.t, y2: m.t + ih }, axis);
    if (opts.x.label) el("text", { x: m.l + iw / 2, y: H - 4, "text-anchor": "middle", class: "axis-label" }, svg)
      .textContent = opts.x.label;
    if (opts.y.label) {
      var yl = el("text", { x: 11, y: m.t + ih / 2, "text-anchor": "middle", class: "axis-label",
        transform: "rotate(-90 11 " + (m.t + ih / 2) + ")" }, svg);
      yl.textContent = opts.y.label;
    }
    (opts.bands || []).forEach(function (b) {
      el("rect", { x: m.l, y: Y(Math.max(b.y0, b.y1)), width: iw,
        height: Math.abs(Y(b.y0) - Y(b.y1)), fill: b.color || "currentColor", opacity: b.opacity || 0.1 }, svg);
      if (b.label) el("text", { x: m.l + iw - 4, y: Y(Math.max(b.y0, b.y1)) - 4, "text-anchor": "end" }, svg)
        .textContent = b.label;
    });
    var pal = palette();
    (opts.series || []).forEach(function (s, i) {
      if (!s.points.length) return;
      var d = s.points.map(function (p, j) {
        var px = X(p[0]), py = Y(Math.max(Math.min(p[1], Math.max(y0, y1)), Math.min(y0, y1)));
        return (j === 0 ? "M" : "L") + px.toFixed(2) + " " + py.toFixed(2);
      }).join("");
      el("path", { d: d, class: "series" + (s.dash ? " ref" : ""), stroke: s.color || pal[i % pal.length],
        "stroke-width": s.width || null, "stroke-dasharray": s.dash || null }, svg);
    });
    (opts.markers || []).forEach(function (mk) {
      el("circle", { cx: X(mk.x), cy: Y(mk.y), r: 4.2, fill: mk.color || pal[0], class: "marker" }, svg);
      if (mk.label) el("text", { x: X(mk.x) + 7, y: Y(mk.y) - 5 }, svg).textContent = mk.label;
    });
    // hover readout
    if (opts.hover !== false && (opts.series || []).length) {
      var hl = el("line", { x1: 0, x2: 0, y1: m.t, y2: m.t + ih, class: "ref", opacity: 0 }, svg);
      var tipBg = el("rect", { rx: 5, fill: "var(--card)", stroke: "var(--rule-2)", opacity: 0 }, svg);
      var tip = el("text", { opacity: 0, "font-size": 10.5 }, svg);
      svg.addEventListener("pointermove", function (ev) {
        var r = svg.getBoundingClientRect();
        var px = ((ev.clientX - r.left) / r.width) * W;
        if (px < m.l || px > m.l + iw) return;
        var xv = x0 + ((px - m.l) / iw) * (x1 - x0);
        hl.setAttribute("x1", px); hl.setAttribute("x2", px); hl.setAttribute("opacity", 1);
        var lines = [(opts.x.short || "x") + " " + fmt(xv)];
        opts.series.forEach(function (s) {
          if (s.dash || s.hideTip) return;
          var best = null, bd = Infinity;
          for (var i = 0; i < s.points.length; i++) {
            var d = Math.abs(s.points[i][0] - xv);
            if (d < bd) { bd = d; best = s.points[i]; }
          }
          if (best) lines.push(s.name + " " + fmt(best[1]));
        });
        tip.textContent = "";
        lines.forEach(function (t, i) {
          var ts = el("tspan", { x: 0, dy: i ? 12 : 0 }, tip);
          ts.textContent = t;
        });
        var tw = Math.max.apply(null, lines.map(function (l) { return l.length * 5.6; })) + 12;
        var tx = px + tw + 14 > W ? px - tw - 10 : px + 10;
        var ty = m.t + 12;
        Array.prototype.forEach.call(tip.childNodes, function (c) { c.setAttribute("x", tx + 6); });
        tip.setAttribute("y", ty);
        tip.setAttribute("opacity", 1);
        tipBg.setAttribute("x", tx); tipBg.setAttribute("y", ty - 11);
        tipBg.setAttribute("width", tw); tipBg.setAttribute("height", lines.length * 12 + 6);
        tipBg.setAttribute("opacity", 0.95);
      });
      svg.addEventListener("pointerleave", function () {
        hl.setAttribute("opacity", 0); tip.setAttribute("opacity", 0); tipBg.setAttribute("opacity", 0);
      });
    }
    return svg;
  }

  function barPlot(mount, opts) {
    mount.innerHTML = "";
    var rows = opts.rows || [];
    var W = Math.max(320, mount.clientWidth || 560);
    var rowH = opts.rowHeight || 26;
    var H = rows.length * rowH + 44;
    var m = { t: 8, r: 54, b: 34, l: opts.labelWidth || 150 };
    var svg = el("svg", { class: "lab-plot", viewBox: "0 0 " + W + " " + H, role: "img",
      "aria-label": opts.alt || "bar chart" }, mount);
    var iw = W - m.l - m.r;
    var log = opts.log;
    var maxV = Math.max.apply(null, rows.map(function (r) { return r.value; }));
    var minV = log ? Math.max(0.5, Math.min.apply(null, rows.map(function (r) { return r.value; })) / 2) : 0;
    var X = log
      ? function (v) { return m.l + (Math.log10(Math.max(v, minV)) - Math.log10(minV)) / (Math.log10(maxV * 1.6) - Math.log10(minV)) * iw; }
      : function (v) { return m.l + (v / (maxV * 1.1)) * iw; };
    var pal = palette();
    rows.forEach(function (r, i) {
      var y = m.t + i * rowH;
      el("text", { x: m.l - 8, y: y + rowH / 2 + 3.5, "text-anchor": "end", "font-size": 10.5 }, svg)
        .textContent = r.label;
      var w = Math.max(1.5, X(r.value) - m.l);
      el("rect", { x: m.l, y: y + 4, width: w, height: rowH - 10, rx: 2.5,
        fill: r.hollow ? "none" : (r.color || pal[0]), stroke: r.color || pal[0],
        "stroke-width": r.hollow ? 1.4 : 0 }, svg);
      el("text", { x: m.l + w + 6, y: y + rowH / 2 + 3.5, "font-size": 10 }, svg).textContent = r.note || "";
    });
    if (opts.xLabel) el("text", { x: m.l + iw / 2, y: H - 6, "text-anchor": "middle", class: "axis-label" }, svg)
      .textContent = opts.xLabel;
    return svg;
  }

  function legend(mount, items) {
    var d = document.createElement("div");
    d.className = "legend";
    var pal = palette();
    d.innerHTML = items.map(function (it, i) {
      return '<span><i style="background:' + (it.color || pal[i % pal.length]) + '"></i>' + it.name + "</span>";
    }).join("");
    mount.appendChild(d);
    return d;
  }

  root.SRUPlot = { linePlot: linePlot, barPlot: barPlot, legend: legend, palette: palette, isDark: isDark, fmt: fmt };
})(typeof window !== "undefined" ? window : globalThis);
