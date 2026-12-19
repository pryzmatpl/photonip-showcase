# PRYZM LPU — an INT8 inference chip on IHP SG13G2

**The PRYZM LPU: a weight-stationary INT8 systolic GEMM engine, taken to a
placed-and-routed IHP SG13G2 die — and published together with the record of
the defect that was found in the first version and how it was diagnosed.**

![the routed die](images/lpu-routed-die.png)

This is the die the **chipotle** repository ships as its ASIC lane:
<https://github.com/pryzmatpl/chipotle>. It is included here because it is
the only one of the three that carries a **measured defect with a measured
fix** — and that record is worth more to the community than a clean picture.

---

## The design

| property | value | tier | where it comes from |
|---|---|---|---|
| Design | `pryzm_lpu_top_ihp` | measured | `reports/lpu-manifest.json` |
| Die | 1200 × 800 µm | measured | `images/lpu-routed-counts.json` |
| Placed instances | 47 881 (2 SRAM macros + 1 271 standard cells + 46 608 fill cells) | measured | `images/lpu-routed-counts.json` |
| Routed segments | 5 379 on 5 layers | measured | `images/lpu-routed-counts.json` |
| Vias | 5 284 | measured | `images/lpu-routed-counts.json` |
| Nets | 1 356 | measured | `images/lpu-routed-counts.json` |
| Setup slack (typ) | +14.64 ns, 0 violations | measured | `reports/lpu-final-metrics.json` |
| Hold slack (typ) | +0.063 ns, 0 violations | measured | `reports/lpu-final-metrics.json` |
| Setup / hold WNS | 0.00 / 0.00 ns | measured | `reports/lpu-final-metrics.json` |
| Total power | 1.74 mW | measured | `reports/lpu-final-metrics.json` |
| **VPWR grid violations** | **74 → 0** | measured | `reports/lpu-VPWR-grid-errors-before.rpt` → `…-after.rpt` |

---

## The die

The picture above is the metal stack of the GDSII this repository ships,
rendered from the layout database and bound to it by digest:

```bash
sha256sum gds/lpu_top_routed.gds.gz   # or gunzip -c … | sha256sum
# 69e3b4b1462477cad08bf83f30960b9c82d277bc480acbf2d060d73b83a2d11d
```

| view | what it shows |
|---|---|
| [`images/lpu-routed-die.png`](images/lpu-routed-die.png) | the whole die as the metal stack: the two SRAM banks, the standard-cell array, the power grid with its straps running continuously, the top metal |
| [`images/lpu-routed-placement.png`](images/lpu-routed-placement.png) | the die as a placement: the two SRAM macros named (`u_weight_store`, `u_act_store`), the standard-cell rows around them |
| [`images/lpu-routed-core.png`](images/lpu-routed-core.png) | 300 × 200 µm of the standard-cell array as a routing view: every wire, coloured by the layer it is on |

---

## The part worth reading: how the power grid was diagnosed

The first routed LPU GDS shipped with **74 open VPWR violations** and
OpenROAD's verdict `[ERROR PSM-0069] Check connectivity failed on VPWR`.

The published reading was that the macro's Metal4 supply bands could not
reach the core grid, because the macro's Metal1/Metal2/Metal3 are `OBS`
across its whole bbox. **That reading was partly right and it hid the actual
cause.** Three independent defects were stacked on top of each other, and
any one of them alone is enough to produce a short or a disconnected grid:

1. **`-net` is not a keyword. `-nets` is.** `add_pdn_stripe` takes `-nets`
   (a list); the lane's script passed `-net` (singular). OpenROAD's
   `sta::parse_key_args` **ignores an unknown key rather than refusing it** —
   so every strap that asked for one net was silently built with the grid's
   *default* nets, VPWR and VGND **together**. A strap that was supposed to
   carry power carried both nets. That is the short, directly.
2. **A missing `-grid_over_pg_pins` interaction** dropped the VDD stripes.
3. **A reduced halo** left the macro's own supply disconnected.

The whole record — the reports before and after, the fixed PDN
configuration, the fresh-run logs, and the reasoning — is in
[`reports/lpu-pdn-record.md`](reports/lpu-pdn-record.md). It is kept
unedited.

**Why this is in the showcase:** a silent keyword typo in a PDN script
produced a die that looked routed, had plausible metrics, and had a broken
power grid. The only thing that caught it was the flow's own connectivity
check — and the fix was found by reading what the tool actually did rather
than what it was asked to do. That is the lesson worth stealing.

### Before and after, side by side

| | before | after |
|---|---|---|
| VPWR unconnected shapes | 74 (`reports/lpu-VPWR-grid-errors-before.rpt`, 222 lines) | **0** (`reports/lpu-VPWR-grid-errors-after.rpt`, 1 line) |
| VGND unconnected shapes | 0 | 0 |

---

## What is still open

This die is **routed and streamed, not signed off**, and this repository does
not claim otherwise. The chipotle repository's own documents carry the
detail:

- no foundry DRC pass is claimed for it; the detailed-route DRC output is
  here as `reports/lpu-detailed-routing.drc` and its `.lyrdb` form, so the
  result can be read rather than assumed;
- no LVS — extraction is not LVS, and there is no schematic netlist here;
- no human sign-off record;
- no silicon.

The gate ledger for the two SoCs in this showcase
([`reports/xr64-gates.md`](reports/xr64-gates.md),
[`reports/granit-gates.md`](reports/granit-gates.md)) is the model for how
these things should be reported — and the LPU is included here *because* its
defect was found and fixed rather than papered over.
