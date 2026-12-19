# Adaptive 1×4 router — a phase-select Mach–Zehnder router

**A 1×4 photonic router built as a 2×2 Mach–Zehnder tree with a quantised
thermo-optic phase trim, DRC-clean against a named IHP SG13G2 rule set, and
shipped as a GDSII cell with the model that describes it.**

---

## The design

| property | value | tier | where it comes from |
|---|---|---|---|
| Block id | `photonip.router.adaptive1x4` | measured | `reports/adaptive-router-intent.json` |
| Selected-port fraction | 0.9333 | **modelled** | `reports/adaptive-router-simulation.json` |
| Worst off-port fraction | 3.50 × 10⁻³³ | **modelled** | `reports/adaptive-router-simulation.json` |
| Extinction ratio | 149.7 dB | **modelled** | `reports/adaptive-router-behavioural-model.json` |
| Insertion loss | 0.351 dB | **modelled** | `reports/adaptive-router-behavioural-model.json` |
| Mask length | 34 segments, CV 0.504 | **modelled** | `reports/adaptive-router-behavioural-model.json` |
| Select state | 3 of 4 ports | measured | `reports/adaptive-router-routing-table.json` |
| DRC | **pass, 0 violations** | measured | `reports/adaptive-router-drc-report.json` |
| Verdict | `tapeout-candidate` | measured | `reports/adaptive-router-readiness.json` |

### Read this before you quote the numbers

**The optical numbers are `modelled`, not `measured`.** They come from an
analytic model — the run's own `modelReference` says exactly which:

> *"Ideal 2×2 Mach–Zehnder tree with quantised thermo-optic phase"*

There is **no eigenmode simulation** behind these figures, and the
cross-solver comparison is **empty** (`"comparison": []`) — the flow did not
run a second solver, so there is no agreement between two independent methods
to report. `modelError` in the behavioural model records the model's own
error band (0.2 on the selected-port fraction).

What *is* measured is the **geometry**: the DRC result, the layout that was
drawn, and the mask the router compiles to. The 0.9333 figure is a property
of a model, and this repository says so at every place it appears.

---

## The DRC, and what it does not check

The DRC **passes** — 0 violations — against a rule set that is bound to a
PDK by digest:

| | |
|---|---|
| Adapter / provider / deck | `ihp-sg13g2` |
| Deck version | `1.0.0` |
| Deck digest | `sha256:04da9ac1ebf91f7f77988f2350adff6bce063356e24bbbd933be246ec25eec67` |

The binding file also states the rules the deck **does** check — min width
per routed layer, min space and notch between shapes, min area per shape, via
cut size and via-to-via spacing, metal enclosure of vias including endcap,
pin containment inside its drawing layer, and global density per routed
layer — so the coverage is explicit rather than implied.

### And the limitations, verbatim

The `readiness.json` for this block states four limitations, and they are
reproduced here rather than summarised away:

1. *"Pin placement is not checked against the shuttle's DEF template (the
   template file is not vendored here)."*
2. *"The shuttle's own GDS hardening action has not been run."*
3. *"This package has not been submitted to, or accepted by, any shuttle."*
4. *"Analog pins beyond the first 6 are not connected even if declared."*

So: this is a **clean, self-consistent, DRC-checked photonic cell** — and
**not** a tape-out acceptance, and **not** a submitted shuttle design.

---

## The mask

The router compiles to a phase mask that a lithography step would expose.
The mask's length and its segment count are in
`reports/adaptive-router-behavioural-model.json`, and the mask is
**deterministic**: the run carries `mask_seed: 1017`, so the same inputs
produce the same mask. The length CV of 0.504 is the number to look at when
judging whether the trimming network is uniform.

---

## The GDS

[`gds/adaptive_router.gds`](gds/adaptive_router.gds) is the cell as drawn —
a TinyTapeout-candidate layout on the IHP SG13G2 photonic layers. Open it
in KLayout; the accompanying `index.html` renders the block's geometry, its
routing table and its simulation in a browser with no server.
