/* widgets.js — the lab instruments.
 * Each instrument mounts into <div class="lab-mount" id="lab-NAME">, reads its physics from
 * models.js (the same code labcore runs in Python) and draws with plot.js.
 */
(function () {
  "use strict";
  var L = window.SRULab, P = window.SRUPlot;
  if (!L) return;

  // ------------------------------------------------------------------ helpers
  function h(tag, attrs, kids) {
    var n = document.createElement(tag);
    for (var k in attrs || {}) {
      if (attrs[k] === null || attrs[k] === undefined) continue;
      if (k === "class") n.className = attrs[k];
      else if (k === "html") n.innerHTML = attrs[k];
      else if (k.slice(0, 2) === "on") n.addEventListener(k.slice(2), attrs[k]);
      else n.setAttribute(k, attrs[k]);
    }
    (kids || []).forEach(function (c) { n.appendChild(typeof c === "string" ? document.createTextNode(c) : c); });
    return n;
  }
  function slider(spec, onChange) {
    var out = h("span", { class: "val" }, [spec.fmt ? spec.fmt(spec.value) : String(spec.value)]);
    var input = h("input", { type: "range", min: spec.min, max: spec.max, step: spec.step, value: spec.value,
      "aria-label": spec.label });
    input.addEventListener("input", function () {
      var v = parseFloat(input.value);
      out.textContent = spec.fmt ? spec.fmt(v) : String(v);
      onChange(v);
    });
    var src = spec.source ? h("span", { class: "src" }, [spec.source]) : null;
    var kids = [h("label", {}, [document.createTextNode(spec.label), out]), input];
    if (src) kids.push(src);
    return { el: h("div", { class: "ctrl" }, kids), input: input, out: out };
  }
  function select(spec, onChange) {
    var sel = h("select", { "aria-label": spec.label });
    spec.options.forEach(function (o) {
      sel.appendChild(h("option", { value: o.value, selected: o.value === spec.value ? "selected" : null }, [o.label]));
    });
    sel.addEventListener("change", function () { onChange(sel.value); });
    return { el: h("div", { class: "ctrl" }, [h("label", {}, [spec.label]), sel]), input: sel };
  }
  function readout(items) {
    return h("div", { class: "lab-readout" }, items.map(function (it) {
      return h("div", { class: "ro " + (it.tone || "") }, [
        h("span", { class: "k" }, [it.k]), h("span", { class: "v" }, [it.v])]);
    }));
  }
  function csvDownload(name, rows) {
    var csv = rows.map(function (r) { return r.join(","); }).join("\n");
    var blob = new Blob([csv], { type: "text/csv" });
    var a = h("a", { class: "btn", download: name + ".csv", href: URL.createObjectURL(blob) }, ["Download CSV"]);
    return a;
  }
  function debounce(fn, ms) {
    var t;
    return function () { clearTimeout(t); t = setTimeout(fn, ms || 60); };
  }
  function onThemeChange(fn) {
    window.addEventListener("fa:theme", fn);
    if (window.matchMedia) {
      var mq = window.matchMedia("(prefers-color-scheme: dark)");
      if (mq.addEventListener) mq.addEventListener("change", fn);
    }
  }

  var CAL = null;
  function calibration() {
    return CAL || {};
  }

  // ------------------------------------------------------------------ 1. cell transport
  function cellLab(mount) {
    var state = { preset: "frog_liver", rate: 2, cpa: 0, to: -20, ps: 0 };
    var controls = h("div", { class: "lab-controls" });
    var out = h("div", { class: "lab-out" });
    var plotBox = h("div", {});
    var roBox = h("div", {});
    var actions = h("div", { class: "lab-actions" });
    out.appendChild(plotBox); out.appendChild(roBox); out.appendChild(actions);
    mount.appendChild(h("div", { class: "lab-grid" }, [controls, out]));

    var fs = h("fieldset", {}, [h("legend", {}, ["Tissue and protocol"])]);
    fs.appendChild(select({ label: "Preparation", value: state.preset, options: [
      { value: "frog_liver", label: "Wood frog liver (measured)" },
      { value: "human_hepatocyte", label: "Human hepatocyte (comparison)" }] },
      function (v) { state.preset = v; run(); }).el);
    fs.appendChild(slider({ label: "Cooling rate", min: 0.1, max: 20, step: 0.1, value: state.rate,
      fmt: function (v) { return v.toFixed(1) + " °C/min"; }, source: "protocol variable" },
      function (v) { state.rate = v; run(); }).el);
    fs.appendChild(slider({ label: "Final temperature", min: -40, max: -3, step: 1, value: state.to,
      fmt: function (v) { return v + " °C"; } }, function (v) { state.to = v; run(); }).el);
    controls.appendChild(fs);

    var fs2 = h("fieldset", {}, [h("legend", {}, ["Cryoprotectant"])]);
    fs2.appendChild(slider({ label: "Loaded before cooling", min: 0, max: 2.2, step: 0.05, value: state.cpa,
      fmt: function (v) { return v.toFixed(2) + " osmol/kg"; }, source: "frog liver reaches 2.1 M (V13)" },
      function (v) { state.cpa = v; run(); }).el);
    fs2.appendChild(slider({ label: "Solute permeability Ps", min: 0, max: 0.2, step: 0.005, value: state.ps,
      fmt: function (v) { return v === 0 ? "0 (not measured)" : v.toFixed(3); },
      source: "GAP V29 — never measured in this species" },
      function (v) { state.ps = v; run(); }).el);
    controls.appendChild(fs2);

    function run() {
      var p = L.cellParams(state.preset, { cpa_osm: state.cpa, ps_um_min: state.ps });
      var res = L.simulateCell(p, { start_c: 0, segments: [{ rate: state.rate, to: state.to }] },
        { record_every: 0.02 });
      var eq = L.simulateCell(p, { start_c: 0, segments: [{ rate: 0.05, to: state.to }] }, { record_every: 0.4 });
      var pts = [], eqp = [];
      for (var i = 0; i < res.T.length; i++) pts.push([res.T[i], res.v_rel[i]]);
      for (var j = 0; j < eq.T.length; j++) eqp.push([eq.T[j], eq.v_eq_rel[j]]);
      var pal = P.palette();
      P.linePlot(plotBox, {
        x: { label: "Temperature (°C)", min: 0, max: state.to, short: "T" },
        y: { label: "Cell volume (fraction of isotonic)", min: Math.min(0.3, res.summary.final_v_rel - 0.05), max: 1.03 },
        series: [
          { name: "volume", points: pts, color: pal[0] },
          { name: "equilibrium", points: eqp, color: pal[5], dash: "4 4", hideTip: true }],
        alt: "Cell volume against temperature with the equilibrium curve",
      });
      plotBox.querySelectorAll(".legend").forEach(function (n) { n.remove(); });
      P.legend(plotBox, [{ name: "cell volume", color: pal[0] }, { name: "equilibrium (no lag)", color: pal[5] }]);
      var s = res.summary;
      var tone = s.iif_risk_heuristic === "low" ? "good" : s.iif_risk_heuristic === "moderate" ? "warn" : "bad";
      roBox.innerHTML = "";
      roBox.appendChild(readout([
        { k: "Dehydration achieved", v: (s.dehydration_achieved * 100).toFixed(0) + " %" },
        { k: "Final volume", v: (s.final_v_rel * 100).toFixed(0) + " %" },
        { k: "Peak supercooling", v: s.max_supercooling_c.toFixed(1) + " °C", tone: tone },
        { k: "Ice-risk heuristic", v: s.iif_risk_heuristic, tone: tone },
        { k: "Nucleation at", v: s.t_nuc_c.toFixed(1) + " °C" },
      ]));
      actions.innerHTML = "";
      var rows = [["temperature_C", "minutes", "volume_rel", "equilibrium_rel", "supercooling_C"]];
      for (var k = 0; k < res.T.length; k += 5)
        rows.push([res.T[k].toFixed(3), res.t[k].toFixed(3), res.v_rel[k].toFixed(5),
          res.v_eq_rel[k].toFixed(5), res.supercool[k].toFixed(3)]);
      actions.appendChild(csvDownload("cell_transport", rows));
      actions.appendChild(h("span", { class: "lab-caption" },
        ["Peak supercooling is measured between nucleation and −15 °C. The risk label is a heuristic, not a probability."]));
    }
    run();
    window.addEventListener("resize", debounce(run, 150));
    onThemeChange(run);
  }

  // ------------------------------------------------------------------ 2. whole frog
  function frogLab(mount) {
    var state = { temp: -2.5, hours: 48, urea: 10, cycles: 0, glycogen: 1000 };
    var controls = h("div", { class: "lab-controls" });
    var out = h("div", { class: "lab-out" });
    var plotBox = h("div", {}), icebox = h("div", {}), roBox = h("div", {}), actions = h("div", { class: "lab-actions" });
    out.appendChild(plotBox); out.appendChild(icebox); out.appendChild(roBox); out.appendChild(actions);
    mount.appendChild(h("div", { class: "lab-grid" }, [controls, out]));

    var fs = h("fieldset", {}, [h("legend", {}, ["Winter"])]);
    fs.appendChild(slider({ label: "Body temperature", min: -16, max: -0.6, step: 0.1, value: state.temp,
      fmt: function (v) { return v.toFixed(1) + " °C"; }, source: "Alaska lab limit −16 °C (V19)" },
      function (v) { state.temp = v; run(); }).el);
    fs.appendChild(slider({ label: "Hours", min: 6, max: 120, step: 1, value: state.hours,
      fmt: function (v) { return v + " h"; } }, function (v) { state.hours = v; run(); }).el);
    fs.appendChild(slider({ label: "Autumn freeze–thaw cycles", min: 0, max: 6, step: 1, value: state.cycles,
      fmt: function (v) { return String(v); }, source: "cycling raises cryoprotectant (P25)" },
      function (v) { state.cycles = v; run(); }).el);
    controls.appendChild(fs);

    var fs2 = h("fieldset", {}, [h("legend", {}, ["Phenotype"])]);
    fs2.appendChild(slider({ label: "Plasma urea", min: 5, max: 190, step: 5, value: state.urea,
      fmt: function (v) { return v + " mM"; }, source: "10 → 187 mM across populations (V14, V16)" },
      function (v) { state.urea = v; run(); }).el);
    fs2.appendChild(slider({ label: "Liver glycogen", min: 300, max: 1400, step: 50, value: state.glycogen,
      fmt: function (v) { return v + " µmol/g"; }, source: ">700 consumed on freezing (V12)" },
      function (v) { state.glycogen = v; run(); }).el);
    controls.appendChild(fs2);

    function run() {
      var p = L.frogParams(calibration(), { urea_mM: state.urea, glycogen0: state.glycogen });
      var proto = state.cycles > 0
        ? L.freezeThawCycles(state.cycles, state.temp, 3.0, 12, 12, state.hours)
        : { steps: [{ temp: state.temp, hours: state.hours }] };
      var r = L.simulateFrog(p, proto, { record_every: 0.25 });
      var pal = P.palette();
      var names = { blood: "Blood", liver: "Liver", heart: "Heart", kidney: "Kidney", periphery: "Periphery" };
      var series = ["blood", "liver", "heart", "kidney", "periphery"].map(function (k, i) {
        return { name: names[k], color: pal[i], points: r.t.map(function (t, j) { return [t, r[k][j]]; }) };
      });
      var markers = [];
      if (state.cycles === 0 && Math.abs(state.temp + 2.5) < 0.3 && state.urea <= 15) {
        var tg = { blood: 257, liver: 188, heart: 140, kidney: 74, periphery: 28 };
        ["blood", "liver", "heart", "kidney", "periphery"].forEach(function (k, i) {
          if (r.t[r.t.length - 1] >= 24) markers.push({ x: 24, y: tg[k], color: pal[i], label: i === 0 ? "measured, 24 h" : "" });
        });
      }
      P.linePlot(plotBox, {
        x: { label: "Hours", short: "h" }, y: { label: "Glucose (µmol/mL or /g)", min: 0 },
        series: series, markers: markers, height: 260,
        alt: "Glucose in five compartments over time",
      });
      plotBox.querySelectorAll(".legend").forEach(function (n) { n.remove(); });
      P.legend(plotBox, series.map(function (s) { return { name: s.name, color: s.color }; }));
      P.linePlot(icebox, {
        x: { label: "Hours", short: "h" }, y: { label: "Per cent", min: 0, max: 101 },
        series: [
          { name: "Ice", color: pal[0], points: r.t.map(function (t, j) { return [t, r.ice[j] * 100]; }) },
          { name: "Circulation", color: pal[1], points: r.t.map(function (t, j) { return [t, r.perf[j] * 100]; }) }],
        height: 170, alt: "Ice fraction and circulation over time",
      });
      icebox.querySelectorAll(".legend").forEach(function (n) { n.remove(); });
      P.legend(icebox, [{ name: "ice (% of body water)", color: pal[0] }, { name: "circulation (% of normal)", color: pal[1] }]);
      var s = r.summary;
      roBox.innerHTML = "";
      roBox.appendChild(readout([
        { k: "Max ice", v: (s.max_ice * 100).toFixed(0) + " %",
          tone: s.max_ice > 0.72 ? "warn" : "good" },
        { k: "Peak blood glucose", v: s.peak_glucose.blood.toFixed(0) },
        { k: "Peak liver glucose", v: s.peak_glucose.liver.toFixed(0) },
        { k: "Peak muscle glucose", v: s.peak_glucose.periphery.toFixed(0) },
        { k: "Glycogen used", v: s.glycogen_used.toFixed(0) + " µmol/g" },
      ]));
      actions.innerHTML = "";
      var rows = [["hours", "temp_C", "ice_frac", "perfusion", "blood", "liver", "heart", "kidney", "periphery"]];
      for (var k = 0; k < r.t.length; k += 2)
        rows.push([r.t[k], r.T[k], r.ice[k].toFixed(4), r.perf[k].toFixed(4), r.blood[k].toFixed(2),
          r.liver[k].toFixed(2), r.heart[k].toFixed(2), r.kidney[k].toFixed(2), r.periphery[k].toFixed(2)]);
      actions.appendChild(csvDownload("whole_frog", rows));
      actions.appendChild(h("span", { class: "lab-caption" }, [
        "Points mark the 1986 measurements the model was fitted to; they appear only at the conditions of that experiment " +
        "(−2.5 °C, low urea, no cycling). Move any control away from those and you are extrapolating."]));
    }
    run();
    window.addEventListener("resize", debounce(run, 150));
    onThemeChange(run);
  }

  // ------------------------------------------------------------------ 3. colligative
  function colligativeLab(mount) {
    var state = { osm: 0.3, temp: -5 };
    var controls = h("div", { class: "lab-controls" });
    var out = h("div", { class: "lab-out" });
    var plotBox = h("div", {}), roBox = h("div", {});
    out.appendChild(plotBox); out.appendChild(roBox);
    mount.appendChild(h("div", { class: "lab-grid" }, [controls, out]));
    var fs = h("fieldset", {}, [h("legend", {}, ["Solution"])]);
    fs.appendChild(slider({ label: "Total solute", min: 0.05, max: 3, step: 0.01, value: state.osm,
      fmt: function (v) { return v.toFixed(2) + " osmol/kg"; } }, function (v) { state.osm = v; run(); }).el);
    fs.appendChild(slider({ label: "Temperature", min: -25, max: -0.2, step: 0.1, value: state.temp,
      fmt: function (v) { return v.toFixed(1) + " °C"; } }, function (v) { state.temp = v; run(); }).el);
    controls.appendChild(fs);
    function run() {
      var c = L.colligative, pal = P.palette();
      var pts = [], i;
      for (i = 0; i <= 400; i++) {
        var t = -0.02 - (i / 400) * 25;
        pts.push([t, c.iceFraction(state.osm, t) * 100]);
      }
      P.linePlot(plotBox, {
        x: { label: "Temperature (°C)", min: 0, max: -25, short: "T" },
        y: { label: "Water frozen (%)", min: 0, max: 101 },
        series: [{ name: "ice", points: pts, color: pal[0] }],
        bands: [{ y0: 65, y1: 70, color: pal[2], opacity: 0.14, label: "measured in frozen frogs" }],
        markers: [{ x: state.temp, y: c.iceFraction(state.osm, state.temp) * 100, color: pal[1] }],
        height: 250, alt: "Ice fraction against temperature",
      });
      var frac = c.iceFraction(state.osm, state.temp);
      var resid = c.residualConcentration(state.osm, state.temp);
      roBox.innerHTML = "";
      roBox.appendChild(readout([
        { k: "Melting point", v: c.meltingPoint(state.osm).toFixed(2) + " °C" },
        { k: "Water frozen", v: (frac * 100).toFixed(1) + " %" },
        { k: "Unfrozen fraction", v: ((1 - frac) * 100).toFixed(1) + " %" },
        { k: "Concentration there", v: resid.toFixed(2) + " osmol/kg", tone: resid > 1 ? "warn" : "" },
        { k: "Latent heat, per g water", v: c.latentHeat(1, frac).toFixed(0) + " J" },
      ]));
      roBox.appendChild(h("p", { class: "lab-caption" }, [
        resid > 1
          ? "Above about 1 osmol/kg these ideal-solution formulas drift from reality; treat the numbers as an upper bound."
          : "Ideal-solution arithmetic, valid in this range."]));
    }
    run();
    window.addEventListener("resize", debounce(run, 150));
    onThemeChange(run);
  }

  // ------------------------------------------------------------------ 4. cocktail
  var SOLUTES = [
    { key: "glucose", name: "Glucose", mw: 180.16, i: 1, note: "the frog's own, from liver glycogen" },
    { key: "urea", name: "Urea", mw: 60.06, i: 1, note: "the frog's second shield, built before winter" },
    { key: "glycerol", name: "Glycerol", mw: 92.09, i: 1, note: "used by treefrogs and by cryobiologists" },
    { key: "peg", name: "PEG-35k", mw: 35000, i: 1, note: "non-permeating; used in supercooling protocols" },
    { key: "omg", name: "3-OMG", mw: 194.18, i: 1, note: "non-metabolisable glucose analogue" },
    { key: "nacl", name: "Saline background", mw: 58.44, i: 1.86, note: "plasma baseline" },
  ];
  function cocktailLab(mount) {
    var state = { glucose: 0.25, urea: 0.09, glycerol: 0, peg: 0, omg: 0, nacl: 0.145, temp: -8 };
    var controls = h("div", { class: "lab-controls" });
    var out = h("div", { class: "lab-out" });
    var plotBox = h("div", {}), roBox = h("div", {});
    out.appendChild(plotBox); out.appendChild(roBox);
    mount.appendChild(h("div", { class: "lab-grid" }, [controls, out]));
    var fs = h("fieldset", {}, [h("legend", {}, ["Components (mol/L)"])]);
    SOLUTES.forEach(function (s) {
      fs.appendChild(slider({ label: s.name, min: 0, max: s.key === "peg" ? 0.01 : 2.2,
        step: s.key === "peg" ? 0.0005 : 0.01, value: state[s.key],
        fmt: function (v) { return v.toFixed(s.key === "peg" ? 4 : 2) + " M"; }, source: s.note },
        function (v) { state[s.key] = v; run(); }).el);
    });
    controls.appendChild(fs);
    var fs2 = h("fieldset", {}, [h("legend", {}, ["Storage"])]);
    fs2.appendChild(slider({ label: "Temperature", min: -25, max: -0.5, step: 0.5, value: state.temp,
      fmt: function (v) { return v.toFixed(1) + " °C"; } }, function (v) { state.temp = v; run(); }).el);
    controls.appendChild(fs2);
    function run() {
      var c = L.colligative, pal = P.palette();
      var osm = 0;
      SOLUTES.forEach(function (s) { osm += state[s.key] * s.i; });
      var pts = [];
      for (var i = 0; i <= 300; i++) {
        var t = -0.02 - (i / 300) * 25;
        pts.push([t, c.iceFraction(osm, t) * 100]);
      }
      P.linePlot(plotBox, {
        x: { label: "Temperature (°C)", min: 0, max: -25, short: "T" },
        y: { label: "Water frozen (%)", min: 0, max: 101 },
        series: [{ name: "ice", points: pts, color: pal[0] }],
        markers: [{ x: state.temp, y: c.iceFraction(osm, state.temp) * 100, color: pal[1] }],
        height: 220, alt: "Ice fraction for the mixture",
      });
      var mp = c.meltingPoint(osm);
      var frac = c.iceFraction(osm, state.temp);
      var tox = state.glycerol + state.omg + state.glucose;
      roBox.innerHTML = "";
      roBox.appendChild(readout([
        { k: "Total osmolality", v: osm.toFixed(3) },
        { k: "Melting point", v: mp.toFixed(2) + " °C" },
        { k: "Ice at storage T", v: (frac * 100).toFixed(1) + " %", tone: frac > 0.7 ? "bad" : frac > 0.4 ? "warn" : "good" },
        { k: "Supercooling needed", v: Math.max(0, mp - state.temp).toFixed(1) + " °C",
          tone: (mp - state.temp) > 6 ? "warn" : "" },
        { k: "Permeating load", v: tox.toFixed(2) + " M", tone: tox > 1.5 ? "warn" : "" },
      ]));
      roBox.appendChild(h("p", { class: "lab-caption" }, [
        "This panel computes physical chemistry only. It cannot tell you whether a mixture is toxic, and " +
        "cryoprotectant toxicity is the limiting step in the field's best result to date (P44)."]));
    }
    run();
    window.addEventListener("resize", debounce(run, 150));
    onThemeChange(run);
  }

  // ------------------------------------------------------------------ 5. benchmarks
  function benchmarkLab(mount) {
    var box = h("div", {});
    mount.appendChild(box);
    fetch("data/benchmarks.json").then(function (r) { return r.json(); }).then(function (j) {
      var transplanted = { frog: 1, berendsen: 1, que: 1, filz: 1, han: 1 };
      var rows = j.items.slice().sort(function (a, b) { return a.hours - b.hours; }).map(function (b) {
        return { label: b.label, value: b.hours, hollow: !transplanted[b.id],
          note: (b.hours >= 48 ? (b.hours / 24).toFixed(0) + " d" : b.hours + " h") };
      });
      var plotBox = h("div", {});
      box.appendChild(plotBox);
      P.barPlot(plotBox, { rows: rows, log: true, xLabel: "Hours preserved (log scale)",
        labelWidth: 200, alt: "Preservation durations" });
      box.appendChild(h("p", { class: "lab-caption" }, [
        "Filled bars were demonstrated by transplantation. Open bars were judged by perfusion, a simulated " +
        "transplant or a viability assay. No human organ has been transplanted after subzero preservation."]));
      var list = h("div", { class: "table-scroll" });
      var t = h("table", {});
      t.innerHTML = "<thead><tr><th>Record</th><th>Method</th><th>What was actually shown</th><th>Source</th></tr></thead><tbody>" +
        j.items.map(function (b) {
          return "<tr><td>" + b.label + "</td><td>" + b.method + "</td><td>" + b.outcome +
            '</td><td>' + (b.ref ? '<a href="bibliography.html#' + b.ref + '">' + b.ref + "</a>" : "&mdash;") + "</td></tr>";
        }).join("") + "</tbody>";
      list.appendChild(t);
      box.appendChild(list);
    }).catch(function () {
      box.appendChild(h("p", { class: "lab-caption" }, ["Could not load benchmarks.json."]));
    });
  }

  // ------------------------------------------------------------------ 6. API console
  var ENDPOINTS = [
    { id: "ncbi_tax", name: "NCBI Taxonomy — wood frog record",
      url: function (q) { return "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=taxonomy&id=" + encodeURIComponent(q) + "&retmode=json"; },
      q: "45438", hint: "TaxID 45438. Valid name is now Boreorana sylvatica (C51); NCBI still uses Lithobates/Rana." },
    { id: "ncbi_genome", name: "NCBI Datasets — genome assemblies",
      url: function (q) { return "https://api.ncbi.nlm.nih.gov/datasets/v2/genome/taxon/" + encodeURIComponent(q) + "/dataset_report"; },
      q: "45438", hint: "Returns GCA_028564925.1 (aRanSyl1.merge), chromosome level, 5.15 Gb, no annotation (verified 28 Nov 2026)." },
    { id: "ncbi_nuc", name: "NCBI Nucleotide — search",
      url: function (q) { return "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=nuccore&term=" + encodeURIComponent(q) + "&retmode=json&retmax=20"; },
      q: "AF175980 OR U44831 OR AY100690", hint: "The verified accessions: li16 AF175980, fr10 U44831, fr47 AY100690 (E39)." },
    { id: "ncbi_sra", name: "NCBI SRA — sequencing runs",
      url: function (q) { return "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=sra&term=" + encodeURIComponent(q) + "&retmode=json&retmax=50"; },
      q: "txid45438[Organism]", hint: "818 runs across 17 BioProjects on 29 Nov 2026 (C54). Reanalysing them is study ST11." },
    { id: "uniprot", name: "UniProt — proteins",
      url: function (q) { return "https://rest.uniprot.org/uniprotkb/search?query=" + encodeURIComponent(q) + "&format=json&size=15"; },
      q: "accession:Q91335 OR accession:Q9DG71 OR accession:Q8JGN4", hint: "Fr10, Li16 and Fr47. Try taxonomy_id:45438 for all 201 entries." },
    { id: "alphafold", name: "AlphaFold DB — predicted structure",
      url: function (q) { return "https://alphafold.ebi.ac.uk/api/prediction/" + encodeURIComponent(q); },
      q: "Q91335", hint: "Fr10's model has a global pLDDT of 52.3, low confidence (C52). Compare Q9DG71 (Li16) and Q8JGN4 (Fr47)." },
    { id: "epmc", name: "Europe PMC — literature",
      url: function (q) { return "https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=" + encodeURIComponent(q) + "&format=json&pageSize=20&sort=P_PDATE_D%20desc"; },
      q: '("Rana sylvatica" OR "Lithobates sylvaticus" OR "Boreorana sylvatica") AND (freez* OR cryo*)', hint: "The query the daily research radar runs, under all three names." },
    { id: "openalex", name: "OpenAlex — works",
      url: function (q) { return "https://api.openalex.org/works?search=" + encodeURIComponent(q) + "&per-page=15&sort=publication_date:desc"; },
      q: "wood frog freeze tolerance", hint: "Free scholarly index." },
    { id: "crossref", name: "Crossref — metadata",
      url: function (q) { return "https://api.crossref.org/works?query=" + encodeURIComponent(q) + "&rows=15&sort=published&order=desc"; },
      q: "organ cryopreservation supercooling", hint: "DOI metadata." },
    { id: "nsf", name: "NSF Award API — active awards",
      url: function (q) { return "https://api.nsf.gov/services/v1/awards.json?keyword=" + encodeURIComponent(q) + "&expDateStart=" + today() + "&printFields=id,title,piFirstName,piLastName,awardeeName,expDate,fundsObligatedAmt"; },
      q: '"freeze tolerance"', hint: "Awards ending after today. Zero matched the wood frog or freeze tolerance on 28 Nov 2026 (C48)." },
    { id: "reporter", name: "NIH RePORTER — active projects", method: "POST", proxy: "api/db/reporter",
      url: function () { return "https://api.reporter.nih.gov/v2/projects/search"; },
      body: function (q) { return { criteria: { advanced_text_search: { operator: "advanced", search_field: "projecttitle,terms,abstracttext", search_text: q }, include_active_projects: true }, include_fields: ["ProjectNum", "ProjectTitle", "PrincipalInvestigators", "Organization", "ProjectEndDate", "AwardAmount"], limit: 25 }; },
      q: '"organ banking" OR nanowarming OR isochoric', hint: "POST search. Ten active subzero-preservation awards on 28 Nov 2026 (C57); none on the wood frog." },
    { id: "gbif", name: "GBIF — occurrences",
      url: function (q) { return "https://api.gbif.org/v1/occurrence/search?taxonKey=" + encodeURIComponent(q) + "&limit=20"; },
      q: "2427072", hint: "Species key 2427072: 107,851 records on 28 Nov 2026. Earlier materials gave 2427185 (E24)." },
    { id: "inat", name: "iNaturalist — observations",
      url: function (q) { return "https://api.inaturalist.org/v1/observations?taxon_id=" + encodeURIComponent(q) + "&per_page=20&order_by=observed_on"; },
      q: "66012", hint: "Taxon 66012: 76,614 observations by 29,789 people on 28 Nov 2026 (C50)." },
    { id: "osdr", name: "NASA OSDR — spaceflight datasets",
      url: function (q) { return "https://osdr.nasa.gov/osdr/data/search?term=" + encodeURIComponent(q) + "&size=15"; },
      q: "frog", hint: "NASA Open Science Data Repository. No wood frog has flown (C47)." },
    { id: "pubchem", name: "PubChem — cryoprotectants",
      url: function (q) { return "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/" + encodeURIComponent(q) + "/property/MolecularFormula,MolecularWeight,XLogP,TPSA/JSON"; },
      q: "3-O-methylglucose", hint: "Try urea, glucose, glycerol, trehalose." },
    { id: "clintrials", name: "ClinicalTrials.gov — studies",
      url: function (q) { return "https://clinicaltrials.gov/api/v2/studies?query.term=" + encodeURIComponent(q) + "&pageSize=15"; },
      q: "organ preservation machine perfusion", hint: "Clinical side of the translation chapter." },
  ];

  function today() {
    var d = new Date();
    return ("0" + (d.getMonth() + 1)).slice(-2) + "/" + ("0" + d.getDate()).slice(-2) + "/" + d.getFullYear();
  }

  function apiLab(mount) {
    var wrap = h("div", { class: "api-console" });
    mount.appendChild(wrap);
    var sel = h("select", { "aria-label": "Database" });
    ENDPOINTS.forEach(function (e) { sel.appendChild(h("option", { value: e.id }, [e.name])); });
    var q = h("input", { type: "text", "aria-label": "Query", value: ENDPOINTS[0].q });
    var go = h("button", { class: "btn primary" }, ["Run"]);
    var status = h("span", { class: "api-status" }, []);
    var urlLine = h("p", { class: "api-url" }, []);
    var hint = h("p", { class: "lab-caption" }, [ENDPOINTS[0].hint]);
    var out = h("pre", { class: "api-out" }, ["Pick a database and press Run. The request goes from your browser straight to the public API — nothing passes through this site, and nothing is stored."]);
    wrap.appendChild(h("div", { class: "api-row" }, [sel, q, go, status]));
    wrap.appendChild(hint);
    wrap.appendChild(urlLine);
    wrap.appendChild(out);

    // When the page is served by server/app.py, route through its proxy so CORS is a non-issue.
    var PROXY = null;
    // Only look for the local server where it can exist, so the public site's console stays clean.
    var local = /^(localhost|127\.0\.0\.1|0\.0\.0\.0|\[::1\])$/.test(location.hostname) || location.port === "8000";
    (local ? fetch("api/health") : Promise.resolve(null)).then(function (r) { return r && r.ok ? r.json() : null; })
      .then(function (j) {
        if (j && j.ok) {
          PROXY = j.services || [];
          status.textContent = "local server detected \u2014 requests will be proxied";
          status.className = "api-status ok";
        }
      }).catch(function () { /* static hosting; direct requests */ });

    var PROXY_SERVICE = { ncbi_tax: "ncbi", ncbi_nuc: "ncbi", ncbi_sra: "ncbi", uniprot: "uniprot", epmc: "europepmc",
      openalex: "openalex", crossref: "crossref", gbif: "gbif", inat: "inaturalist",
      osdr: "osdr", clintrials: "clinicaltrials", ncbi_genome: "ncbi-datasets", nsf: "nsf",
      alphafold: "alphafold", pubchem: "pubchem" };
    var PROXY_BASE = { ncbi: "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/",
      uniprot: "https://rest.uniprot.org/", europepmc: "https://www.ebi.ac.uk/europepmc/webservices/rest/",
      openalex: "https://api.openalex.org/", crossref: "https://api.crossref.org/",
      gbif: "https://api.gbif.org/v1/", inaturalist: "https://api.inaturalist.org/v1/",
      osdr: "https://osdr.nasa.gov/osdr/data/", clinicaltrials: "https://clinicaltrials.gov/api/v2/",
      "ncbi-datasets": "https://api.ncbi.nlm.nih.gov/datasets/v2/", nsf: "https://api.nsf.gov/services/v1/",
      alphafold: "https://alphafold.ebi.ac.uk/api/", pubchem: "https://pubchem.ncbi.nlm.nih.gov/rest/pug/" };

    function proxied(directUrl, endpointId) {
      var svc = PROXY_SERVICE[endpointId];
      if (!PROXY || PROXY.indexOf(svc) === -1) return null;
      var base = PROXY_BASE[svc];
      if (directUrl.indexOf(base) !== 0) return null;
      var rest = directUrl.slice(base.length);
      var qi = rest.indexOf("?");
      var path = qi === -1 ? rest : rest.slice(0, qi);
      var qs = qi === -1 ? "" : rest.slice(qi + 1);
      return "api/db/" + svc + "/" + path + (qs ? "?request_query=" + encodeURIComponent(qs) : "");
    }

    function current() { return ENDPOINTS.filter(function (e) { return e.id === sel.value; })[0]; }
    function updateUrl() { urlLine.textContent = current().url(q.value); }
    sel.addEventListener("change", function () {
      var e = current();
      q.value = e.q; hint.textContent = e.hint; updateUrl();
    });
    q.addEventListener("input", updateUrl);
    updateUrl();

    function run() {
      var e = current(), url = e.url(q.value);
      var via = PROXY ? (e.proxy || proxied(url, e.id)) : null;
      var opts = { headers: { Accept: "application/json" } };
      if (e.method === "POST") {
        opts.method = "POST"; opts.headers["Content-Type"] = "application/json";
        opts.body = JSON.stringify(e.body(q.value));
      }
      status.textContent = "fetching…"; status.className = "api-status";
      out.textContent = "";
      var t0 = performance.now();
      fetch(via || url, opts)
        .then(function (r) {
          status.textContent = "HTTP " + r.status + " · " + Math.round(performance.now() - t0) + " ms";
          status.className = "api-status " + (r.ok ? "ok" : "err");
          return r.text();
        })
        .then(function (text) {
          try { out.textContent = JSON.stringify(JSON.parse(text), null, 1).slice(0, 60000); }
          catch (err) { out.textContent = text.slice(0, 20000); }
        })
        .catch(function (err) {
          status.textContent = "failed"; status.className = "api-status err";
          out.textContent = "The request did not complete: " + err.message +
            "\n\nThis is almost always the browser's cross-origin policy rather than a problem with the query. " +
            "Some of these APIs do not send permissive CORS headers, and a browser cannot override that.\n\n" +
            "Two ways round it:\n" +
            "  1. Run the same URL from a terminal:  curl '" + url + "'\n" +
            "  2. Start the repository's own server, which proxies these endpoints:\n" +
            "       python -m uvicorn server.app:app --reload\n" +
            "     then open http://127.0.0.1:8000/lab\n\n" +
            "The URL above is the real endpoint; nothing about it is specific to this site.";
        });
    }
    go.addEventListener("click", run);
    q.addEventListener("keydown", function (e) { if (e.key === "Enter") run(); });
  }

  // ------------------------------------------------------------------ mount
  var MOUNTS = { cell: cellLab, frog: frogLab, colligative: colligativeLab,
    cocktail: cocktailLab, benchmark: benchmarkLab, api: apiLab };

  function start() {
    var mounts = document.querySelectorAll(".lab-mount");
    if (!mounts.length) return;
    fetch("data/model_calibration.json").then(function (r) { return r.json(); })
      .then(function (j) { CAL = (j.frog && j.frog.fitted) || {}; })
      .catch(function () { CAL = {}; })
      .then(function () {
        mounts.forEach(function (m) {
          var name = m.id.replace(/^lab-/, "");
          if (MOUNTS[name]) {
            try { MOUNTS[name](m); }
            catch (err) {
              m.innerHTML = '<p class="lab-caption">This instrument failed to start: ' + err.message + "</p>";
            }
          }
        });
      });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
