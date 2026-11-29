# Stefan + Kedem–Katchalsky freezing engine (Claude Science)

A one-dimensional simulator of tissue and organ freezing protocols, built in a Claude Science
session on the founders' machine on 28–29 November 2026 and brought into this repository
unchanged except for output paths.

- **Heat transfer:** an enthalpy-method Stefan solver on a slab, cylinder or sphere, with
  controlled nucleation and the recalescence exotherm when supercooled tissue freezes.
- **Membrane transport:** Kedem–Katchalsky water and solute flux for one osmotically active
  cell per node, with Arrhenius permeabilities, driven by the freeze-concentrated
  extracellular solution on the liquidus.

The coupling is one-way: temperature sets osmolality, which sets cell volume.

## Files

| File | Role |
|---|---|
| `woodfrog_cryosim.py` | Solver: phase behaviour, Stefan conduction, KK transport |
| `params_woodfrog.py` | Every parameter, tagged `[COMPENDIUM]` or `[PROVISIONAL]` |
| `run_protocols.py` | Calibration plus five protocol arms; writes `outputs/` |
| `outputs/` | The run of record, reproduced in this repository on 28 Nov 2026 |

```bash
python engines/claude_science/run_protocols.py     # about 2 minutes on one CPU core
python scripts/import_engine_runs.py               # refresh data/engine_runs.json
```

The REST server exposes one arm at a time at `POST /api/engines/stefan-kk`.

## Status: provisional

Read this before quoting any number the engine produces.

1. **The validation targets are the founders' compendium, not primary sources.** The 6.5 h ice
   half-time, the 2%/h rate and the 24 h maximum are unconfirmed (errata E15). The
   "40–60-fold glucose surge" is wrong as worded: the primary paper shows about tenfold at
   four minutes and about a hundredfold over hours (C14, E31). The −18.18 °C "subarctic limit"
   is a field minimum of −18.1 °C (P19, E01). Correction E46 records all of this.
2. **The membrane and thermal constants are provisional** literature ranges for hepatocytes
   and soft tissue, not wood frog measurements. Wood frog liver values exist (P63) and should
   replace them; kidney, heart and brain values do not exist yet (gaps V29, V30; studies ST01,
   ST02).
3. **"Hours below lethal" uses an assumed threshold**, V/V0 = 0.4, with no measured support.
   It is a threshold-crossing time, not a survival estimate. This project does not output
   survival or viability numbers (CLAUDE.md).

The model does not contain ice recrystallisation, intracellular ice nucleation, mechanical
stress, reperfusion energetics, oedema or vascular perfusion.

## What the run suggests

These are model predictions under provisional parameters, offered as hypotheses for the bench.

1. Supercooling is categorically different from partial freezing, not incrementally better:
   with no ice the extracellular solution never concentrates and cells stay near V/V0 = 0.8;
   every freezing arm drives cells to 0.34–0.36 and holds them there.
2. Among freezing arms, the hold temperature barely changes the osmotic endpoint (0.361 at
   −10 °C, 0.348 at −15 °C, 0.338 at −18 °C). Any real difference between them would have to
   come from ice structure, mechanics or reperfusion, which the model does not contain.
3. Scale, not chemistry, is the organ problem: a 300 µm slice follows the bath within
   0.4 °C, while a 10 mm sphere lags by 5.7 °C on rewarming. A ramp validated on slices will
   not transfer to an intact organ without being re-derived.
