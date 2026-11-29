/* models.js — JavaScript twin of labcore (Python). Same equations, same step rules.
 * Parity is enforced by tests/test_parity.py, which runs both implementations.
 * Works in the browser (window.SRULab) and in Node (module.exports).
 */
(function (root) {
  "use strict";

  const C = {
    R: 8.314462618, R_ATM_CM3: 82.057366, V_W: 18.015, M_W: 0.018015, DH_FUS: 6008.0,
    T0: 273.15, K_F: 1.86, LATENT_J_PER_G: 334.0, KCAL: 4184.0,
    UM3_PER_CM3: 1e12, KG_WATER_PER_UM3: 1e-15,
  };

  // ---------------------------------------------------------------- cell model
  const CELL_PRESETS = {
    frog_liver: {
      label: "Wood frog liver tissue (Barratt et al. 1998, Krogh geometry)",
      lpg: 1.76, e_lp_kcal: 75.5, vb_frac: 0.40, t_ref_c: 0.0, geometry: "krogh",
      r_v_um: 18.4, r_k_um: 32.0, d_um: 16.0, iso_osm: 0.24,
      sources: { lpg: "V01", e_lp_kcal: "V02", vb_frac: "V03", r_v_um: "V05", r_k_um: "V05 (half of 64 µm spacing)", iso_osm: "assumption" },
    },
    human_hepatocyte: {
      label: "Isolated human hepatocyte (V25; geometry and Vb assumed)",
      lpg: 0.9727, e_lp_kcal: 240000.0 / 4184.0, vb_frac: 0.35, t_ref_c: 0.0, geometry: "sphere",
      d_um: 22.0, r_v_um: 0.0, r_k_um: 0.0, iso_osm: 0.29,
      sources: { lpg: "V25", e_lp_kcal: "V25", vb_frac: "assumption", d_um: "assumption", t_ref_c: "assumption", iso_osm: "standard" },
    },
  };

  const CELL_DEFAULTS = {
    lpg: 1.76, e_lp_kcal: 75.5, vb_frac: 0.40, t_ref_c: 0.0, geometry: "krogh",
    r_v_um: 18.4, r_k_um: 32.0, d_um: 16.0, iso_osm: 0.24, cpa_osm: 0.0,
    ps_um_min: 0.0, e_ps_kcal: 15.0, t_nuc_c: null, iif_window_c: -15.0,
  };

  function cellParams(preset, over) {
    const p = Object.assign({}, CELL_DEFAULTS);
    if (preset && CELL_PRESETS[preset]) {
      for (const k of Object.keys(CELL_DEFAULTS)) if (k in CELL_PRESETS[preset]) p[k] = CELL_PRESETS[preset][k];
    }
    return Object.assign(p, over || {});
  }

  function cellGeometry(p) {
    if (p.geometry === "krogh") {
      const v0 = 1000.0;
      const aPerV = (2.0 * p.r_v_um) / (p.r_k_um * p.r_k_um - p.r_v_um * p.r_v_um);
      return [v0, aPerV * v0];
    }
    const r = p.d_um / 2.0;
    return [(4.0 / 3.0) * Math.PI * r * r * r, 4.0 * Math.PI * r * r];
  }

  const lpAt = (p, tk) => p.lpg * Math.exp(-((p.e_lp_kcal * C.KCAL) / C.R) * (1.0 / tk - 1.0 / (p.t_ref_c + C.T0)));
  const psAt = (p, tk) => (p.ps_um_min <= 0 ? 0 : p.ps_um_min * Math.exp(-((p.e_ps_kcal * C.KCAL) / C.R) * (1.0 / tk - 1.0 / (p.t_ref_c + C.T0))));
  const lnALiquidus = (tk) => (C.DH_FUS / C.R) * (1.0 / C.T0 - 1.0 / tk);
  const meltFromLnA = (lnA) => 1.0 / (1.0 / C.T0 - (C.R * lnA) / C.DH_FUS);

  function simulateCell(p, proto, opts) {
    opts = opts || {};
    const dtMax = opts.dt_max || 0.01;
    const recordEvery = opts.record_every || 0.25;
    const [v0, area] = cellGeometry(p);
    const vb = p.vb_frac * v0;
    const vw0 = v0 - vb;
    const kgw0 = vw0 * C.KG_WATER_PER_UM3;
    const nS = p.iso_osm * kgw0;
    const nC0 = p.cpa_osm * kgw0;
    const vbar = C.V_W * C.UM3_PER_CM3;
    const totalExt = p.iso_osm + p.cpa_osm;
    const tmExt = -C.K_F * totalExt;
    const tNuc = p.t_nuc_c !== null && p.t_nuc_c !== undefined ? p.t_nuc_c : tmExt - 1.0;
    const cpaShare = totalExt > 0 ? p.cpa_osm / totalExt : 0;
    const lnAIso = Math.log((vw0 / vbar) / (vw0 / vbar + nS + nC0));

    const pieces = [];
    let t = 0.0, temp = proto.start_c !== undefined ? proto.start_c : 0.0;
    for (const seg of proto.segments) {
      if (seg.hold !== undefined) {
        const dur = Number(seg.hold);
        pieces.push([t, t + dur, temp, 0.0]);
        t += dur;
      } else {
        const rate = Math.abs(Number(seg.rate));
        const to = Number(seg.to);
        const sign = to < temp ? -1.0 : 1.0;
        const dur = rate > 0 ? Math.abs(to - temp) / rate : 0.0;
        pieces.push([t, t + dur, temp, sign * rate]);
        t += dur;
        temp = to;
      }
    }
    const tTotal = t;
    function tempAt(tt) {
      for (const [a, b, ts, r] of pieces) if (tt <= b + 1e-12) return ts + r * (tt - a);
      const [a, b, ts, r] = pieces[pieces.length - 1];
      return ts + r * (b - a);
    }
    const state = { nucleated: false };
    function deriv(tt, vw, nc) {
      const tc = tempAt(tt), tk = tc + C.T0;
      const nucleated = state.nucleated || tc <= tNuc;
      let lnAOut = nucleated ? lnALiquidus(tk) : lnAIso;
      if (nucleated && lnAOut > lnAIso) lnAOut = lnAIso;
      const nW = vw / vbar;
      const lnAIn = Math.log(nW / (nW + nS + nc));
      const drive = ((C.R_ATM_CM3 * tk) / C.V_W) * (lnAIn - lnAOut);
      const dvw = -lpAt(p, tk) * area * drive;
      let dnc = 0.0;
      if (p.ps_um_min > 0) {
        const piOut = -lnAOut / 0.018015;
        const cOut = cpaShare * piOut * C.KG_WATER_PER_UM3;
        const cIn = nc / vw;
        dnc = psAt(p, tk) * area * (cOut - cIn);
      }
      return [dvw, dnc];
    }
    const out = { t: [], T: [], v_rel: [], v_eq_rel: [], supercool: [], lp: [] };
    let vw = vw0, nc = nC0, tt = 0.0, nextRec = 0.0, maxSc = 0.0, tAtMaxSc = null;
    function record() {
      const tc = tempAt(tt), tk = tc + C.T0;
      const nW = vw / vbar;
      const lnAIn = Math.log(nW / (nW + nS + nc));
      const tmIn = meltFromLnA(lnAIn) - C.T0;
      let vEq;
      if (state.nucleated) {
        const lnAOut = Math.min(lnALiquidus(tk), lnAIso);
        const a = Math.exp(lnAOut);
        const nWEq = (a * (nS + nc)) / (1.0 - a);
        vEq = vb + nWEq * vbar;
      } else vEq = vb + vw0;
      const sc = state.nucleated ? Math.max(0.0, tmIn - tc) : 0.0;
      out.t.push(Math.round(tt * 1e6) / 1e6);
      out.T.push(tc);
      out.v_rel.push((vb + vw) / v0);
      out.v_eq_rel.push(Math.min(1.0, vEq / v0));
      out.supercool.push(sc);
      out.lp.push(lpAt(p, tk));
    }
    for (;;) {
      if (tempAt(tt) <= tNuc) state.nucleated = true;
      if (tt >= nextRec - 1e-12) { record(); nextRec += recordEvery; }
      if (tt >= tTotal - 1e-12) break;
      let rate = 0.0;
      for (const [a, b, ts, r] of pieces) if (a - 1e-12 <= tt && tt < b - 1e-12) { rate = Math.abs(r); break; }
      let dt = rate === 0 ? dtMax : Math.min(dtMax, 0.02 / rate);
      dt = Math.min(dt, tTotal - tt);
      const k1 = deriv(tt, vw, nc);
      const k2 = deriv(tt + dt / 2, vw + (dt / 2) * k1[0], nc + (dt / 2) * k1[1]);
      const k3 = deriv(tt + dt / 2, vw + (dt / 2) * k2[0], nc + (dt / 2) * k2[1]);
      const k4 = deriv(tt + dt, vw + dt * k3[0], nc + dt * k3[1]);
      vw += (dt / 6) * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]);
      nc += (dt / 6) * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]);
      vw = Math.max(vw, 1e-6 * vw0);
      nc = Math.max(nc, 0.0);
      tt += dt;
      if (state.nucleated) {
        const tcNow = tempAt(tt);
        if (tcNow >= p.iif_window_c - 1e-9) {
          const nWNow = vw / vbar;
          const tmNow = meltFromLnA(Math.log(nWNow / (nWNow + nS + nc))) - C.T0;
          const scNow = tmNow - tcNow;
          if (scNow > maxSc) { maxSc = scNow; tAtMaxSc = tcNow; }
        }
      }
    }
    record();
    const vEnd = out.v_rel[out.v_rel.length - 1], vEqEnd = out.v_eq_rel[out.v_eq_rel.length - 1];
    const possible = 1.0 - vEqEnd;
    const achieved = possible > 1e-9 ? (1.0 - vEnd) / possible : 1.0;
    out.summary = {
      t_nuc_c: tNuc, tm_ext_c: tmExt, final_v_rel: vEnd, final_v_eq_rel: vEqEnd,
      dehydration_achieved: achieved, max_supercooling_c: maxSc, t_at_max_supercooling_c: tAtMaxSc,
      iif_risk_heuristic: maxSc < 2 ? "low" : maxSc < 8 ? "moderate" : "high", iif_window_c: p.iif_window_c,
    };
    out.params = p;
    return out;
  }

  // ---------------------------------------------------------------- whole-frog model
  const FROG_DEFAULTS = {
    k_freeze_h: 0.171, k_melt_h: 1.0, f_freezable: 0.90, t_nuc_c: -0.5, base_osm: 0.25, urea_mM: 10.0,
    i_stop: 0.45, glycogen0: 1000.0, k_gly_h: 0.08, tau_sig_h: 8.0, k_lb_h: 2.0, k_heart_h: 1.0,
    k_kidney_h: 0.5, k_periphery_h: 0.1, k_clear_h: 0.02, base_glucose: 1.0,
    m_liver: 0.07, m_blood: 0.05, m_heart: 0.003, m_kidney: 0.005, m_periphery: 0.80,
    phi_liver: 0.60, phi_blood: 0.90, phi_heart: 0.80, phi_kidney: 0.80, phi_periphery: 0.78,
  };
  const COMPARTMENTS = ["liver", "blood", "heart", "kidney", "periphery"];

  function frogParams(calibration, over) {
    const p = Object.assign({}, FROG_DEFAULTS);
    if (calibration) for (const k of Object.keys(calibration)) if (k in p) p[k] = calibration[k];
    return Object.assign(p, over || {});
  }

  function freezeThawCycles(n, freezeC, thawC, freezeH, thawH, finalH) {
    const steps = [];
    for (let i = 0; i < n; i++) steps.push({ temp: freezeC, hours: freezeH }, { temp: thawC, hours: thawH });
    steps.push({ temp: freezeC, hours: finalH });
    return { steps };
  }

  function iceEquilibrium(p, tc, osm) {
    if (tc >= 0) return 0.0;
    return p.f_freezable * Math.max(0.0, 1.0 - (C.K_F * osm) / -tc);
  }

  function simulateFrog(p, proto, opts) {
    opts = opts || {};
    let dt = opts.dt || 0.01;
    const recordEvery = opts.record_every || 0.25;
    const masses = [p.m_liver, p.m_blood, p.m_heart, p.m_kidney, p.m_periphery];
    const phis = [p.phi_liver, p.phi_blood, p.phi_heart, p.phi_kidney, p.phi_periphery];
    let waterMass = 0;
    for (let i = 0; i < 5; i++) waterMass += masses[i] * phis[i];
    let tTotal = 0;
    for (const s of proto.steps) tTotal += Number(s.hours);
    function tempAt(t) {
      let acc = 0.0;
      for (const s of proto.steps) { acc += Number(s.hours); if (t < acc - 1e-12) return Number(s.temp); }
      return Number(proto.steps[proto.steps.length - 1].temp);
    }
    function osmBody(c) {
      let s = 0;
      for (let i = 0; i < 5; i++) s += c[i] * masses[i];
      return p.base_osm + (p.urea_mM + s / waterMass) / 1000.0;
    }
    const flags = { frozen: false, t_nuc: null };
    function deriv(t, y) {
      const ice = y[0], gly = y[1], c = y.slice(2);
      const tc = tempAt(t);
      const osm = osmBody(c);
      const tm = -C.K_F * osm;
      const frozen = flags.frozen || tc <= p.t_nuc_c;
      const iEq = frozen && tc < tm ? iceEquilibrium(p, tc, osm) : 0.0;
      const k = iEq > ice ? p.k_freeze_h : p.k_melt_h;
      const dIce = k * (iEq - ice);
      const perf = Math.max(0.0, 1.0 - ice / p.i_stop);
      const active = ice > 1e-3;
      const sig = flags.t_nuc !== null ? Math.exp(-(t - flags.t_nuc) / p.tau_sig_h) : 0.0;
      const prod = active ? p.k_gly_h * gly * sig : 0.0;
      const [cl, cb, ch, ck, cp] = c;
      const jLB = p.k_lb_h * perf * (cl / p.phi_liver - cb / p.phi_blood);
      const jH = p.k_heart_h * perf * (cb / p.phi_blood - ch / p.phi_heart);
      const jK = p.k_kidney_h * perf * (cb / p.phi_blood - ck / p.phi_kidney);
      const jP = p.k_periphery_h * perf * (cb / p.phi_blood - cp / p.phi_periphery);
      let dc = [prod - jLB, (jLB * p.m_liver - jH * p.m_heart - jK * p.m_kidney - jP * p.m_periphery) / p.m_blood, jH, jK, jP];
      if (!active && !frozen) dc = dc.map((d, i) => d - p.k_clear_h * (c[i] - p.base_glucose));
      return [dIce, -prod].concat(dc);
    }
    let y = [0.0, p.glycogen0, p.base_glucose, p.base_glucose, p.base_glucose, p.base_glucose, p.base_glucose];
    const out = { t: [], T: [], ice: [], perf: [], glycogen: [], tm: [] };
    for (const n of COMPARTMENTS) out[n] = [];
    let t = 0.0, nextRec = 0.0;
    function record() {
      const c = y.slice(2);
      out.t.push(Math.round(t * 1e6) / 1e6);
      out.T.push(tempAt(Math.min(t, tTotal - 1e-9)));
      out.ice.push(y[0]);
      out.perf.push(Math.max(0.0, 1.0 - y[0] / p.i_stop));
      out.glycogen.push(y[1]);
      out.tm.push(-C.K_F * osmBody(c));
      COMPARTMENTS.forEach((n, i) => out[n].push(c[i]));
    }
    const kFast = Math.max(p.k_lb_h / p.phi_liver, (p.k_lb_h * p.m_liver) / (p.m_blood * p.phi_blood),
      p.k_heart_h / p.phi_heart, p.k_kidney_h / p.phi_kidney, p.k_periphery_h / p.phi_periphery,
      (p.k_heart_h * p.m_heart + p.k_kidney_h * p.m_kidney + p.k_periphery_h * p.m_periphery) / (p.m_blood * p.phi_blood),
      p.k_melt_h, p.k_freeze_h);
    dt = Math.min(dt, 0.5 / kFast);
    for (;;) {
      const tc = tempAt(t);
      if (tc <= p.t_nuc_c && !flags.frozen) { flags.frozen = true; flags.t_nuc = t; }
      if (flags.frozen && tc > 0 && y[0] < 1e-4) flags.frozen = false;
      if (t >= nextRec - 1e-12) { record(); nextRec += recordEvery; }
      if (t >= tTotal - 1e-12) break;
      const h = Math.min(dt, tTotal - t);
      const k1 = deriv(t, y);
      const k2 = deriv(t + h / 2, y.map((a, i) => a + (h / 2) * k1[i]));
      const k3 = deriv(t + h / 2, y.map((a, i) => a + (h / 2) * k2[i]));
      const k4 = deriv(t + h, y.map((a, i) => a + h * k3[i]));
      y = y.map((a, i) => a + (h / 6) * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]));
      y[0] = Math.min(Math.max(y[0], 0.0), 1.0);
      for (let i = 1; i < y.length; i++) y[i] = Math.max(y[i], 0.0);
      t += h;
    }
    record();
    const peak = {};
    for (const n of COMPARTMENTS) peak[n] = Math.max.apply(null, out[n]);
    out.summary = { max_ice: Math.max.apply(null, out.ice), glycogen_used: p.glycogen0 - Math.min.apply(null, out.glycogen), peak_glucose: peak, hours: tTotal };
    out.params = p;
    return out;
  }

  // ---------------------------------------------------------------- colligative
  const colligative = {
    meltingPoint: (osm) => -C.K_F * osm,
    iceFraction: (osm, tc, unfreezable) => {
      unfreezable = unfreezable || 0;
      if (tc >= -C.K_F * osm) return 0.0;
      return (1.0 - unfreezable) * Math.max(0.0, 1.0 - (C.K_F * osm) / -tc);
    },
    residualConcentration: (osm, tc) => (tc >= -C.K_F * osm ? osm : -tc / C.K_F),
    latentHeat: (waterG, frac) => waterG * frac * C.LATENT_J_PER_G,
  };

  const api = {
    version: "1.0.0", constants: C, CELL_PRESETS, cellParams, simulateCell, FROG_DEFAULTS, frogParams,
    simulateFrog, freezeThawCycles, colligative, COMPARTMENTS,
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.SRULab = api;
})(typeof window !== "undefined" ? window : globalThis);
