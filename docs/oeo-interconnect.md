# Electro-optic interconnect — a Mach–Zehnder modulator link

**An optical-to-electrical interconnect built as a Mach–Zehnder modulator
driving a photodetector into a 50 Ω load, DRC-clean against a named IHP
SG13G2 rule set, and shipped as a GDSII cell with the link budget that
describes it.**

---

## The design

| property | value | tier | where it comes from |
|---|---|---|---|
| Block id | `photonip.oeo.interconnect` | measured | `reports/oeo-interconnect-intent.json` |
| Optical input | 1 mW at 1550 nm | **modelled** | `reports/oeo-interconnect-simulation.json` |
| Responsivity | 0.90 A/W | **modelled** | `reports/oeo-interconnect-simulation.json` |
| Photocurrent | 0.90 mA | **modelled** | `reports/oeo-interconnect-simulation.json` |
| Electrical output | 45.0 mV into 50 Ω | **modelled** | `reports/oeo-interconnect-simulation.json` |
| Conversion gain | −26.94 dB | **modelled** | `reports/oeo-interconnect-simulation.json` |
| Insertion loss | 0.54 dB | **modelled** | `reports/oeo-interconnect-simulation.json` |
| Extinction ratio | 14.39 dB | **modelled** | `reports/oeo-interconnect-simulation.json` |
| Modulator Vπ | 2.5 V (biased at 2.2 V) | **modelled** | `reports/oeo-interconnect-simulation.json` |
| Electro-optic bandwidth | 25 GHz | **modelled** | `reports/oeo-interconnect-simulation.json` |
| Link power | 3.19 mW | **modelled** | `reports/oeo-interconnect-simulation.json` |
| Link length | 200 µm | **modelled** | `reports/oeo-interconnect-simulation.json` |
| DRC | **pass, 0 violations** | measured | `reports/oeo-interconnect-drc-report.json` |
| Verdict | `tapeout-candidate` | measured | `reports/oeo-interconnect-readiness.json` |

### Read this before you quote the numbers

**The electro-optical numbers are `modelled`, not `measured`.** The run's own
`modelReference` names the model:

> *"Analytic photodetector + 50 Ω load + Mach–Zehnder link budget"*

There is **no eigenmode simulation**, and the cross-solver comparison is
**empty** (`"comparison": []`) — no second solver was run, so there is no
cross-method agreement to report. `modelError` records the model's stated
error band (0.35 on the insertion loss).

The **geometry** is measured: the DRC result, the drawn layout, and the
parameters the layout was drawn from.

---

## The link budget, and why 45 mV is a real number

The interesting part of this block is that the output is **not** a round
number that was typed in. It is the product of a chain where every link
carries its own value:

```
1 mW optical in
  × 0.90 A/W responsivity      = 0.90 mA photocurrent
  × 50 Ω load                  = 45.0 mV electrical out
  ÷ 1 mW optical in             = −26.94 dB conversion gain
```

The 45 mV is what falls out of the responsivity and the load impedance. A
reader can recompute it with a pocket calculator and check the chain
against `reports/oeo-interconnect-simulation.json`, which carries all 41
sweep points rather than a single summary number.

The insertion loss of 0.54 dB and the 25 GHz bandwidth are the model's
outputs over that sweep, at a 25 nm grid spacing from 1550 nm.

---

## The DRC, and what it does not check

The DRC **passes** — 0 violations — against a rule set bound to a PDK by
digest:

| | |
|---|---|
| Adapter / provider / deck | `ihp-sg13g2` |
| Deck version | `1.0.0` |
| Deck digest | `sha256:04da9ac1ebf91f7f77988f2350adff6bce063356e24bbbd933be246ec25eec67` |

The coverage — which rules the deck checks, and therefore which it does not —
is stated in `reports/oeo-interconnect-binding.json`.

### And the limitations, verbatim

The `readiness.json` states four limitations, reproduced here rather than
summarised away:

1. *"Pin placement is not checked against the shuttle's DEF template (the
   template file is not vendored here)."*
2. *"The shuttle's own GDS hardening action has not been run."*
3. *"This package has not been submitted to, or accepted by, any shuttle."*
4. *"Analog pins beyond the first 6 are not connected even if declared."*

So: a **clean, self-consistent, DRC-checked photonic cell** — and **not** a
tape-out acceptance, and **not** a submitted shuttle design.

---

## The GDS

[`gds/oeo_interconnect.gds`](gds/oeo_interconnect.gds) is the cell as drawn
on the IHP SG13G2 photonic layers. The accompanying `index.html` renders the
block's geometry and its link budget in a browser with no server.
