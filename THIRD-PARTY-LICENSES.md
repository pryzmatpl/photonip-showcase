# Third-party licences in `photonip-showcase`

This repository is **Apache-2.0**. It contains work that originates
elsewhere, and this file says where each piece came from and under what
terms. An open release that does not state its boundaries is not a release.

---

## 1. The LPU artefacts — an explicit note, not an accident

The LPU die, its pictures and its reports were produced by the **chipotle**
repository, whose `asic/` subtree is licensed **GPL-3.0**:

| artefact | origin | upstream licence |
|---|---|---|
| `gds/lpu_top_routed.gds.gz` + its manifest | `chipotle` → `asic/ihp-lpu-routed/gds/` | GPL-3.0 |
| `gds/lpu-routed-die.gds.gz.manifest.json` | `chipotle` → `asic/ihp-lpu-routed/gds/` | GPL-3.0 |
| `docs/images/lpu-routed-die.png` | `chipotle` → `asic/ihp-lpu-routed/images/` | GPL-3.0 |
| `docs/images/lpu-routed-placement.png` | `chipotle` → `asic/ihp-lpu-routed/images/` | GPL-3.0 |
| `docs/images/lpu-routed-core.png` | `chipotle` → `asic/ihp-lpu-routed/images/` | GPL-3.0 |
| `docs/images/lpu-routed-counts.json` | `chipotle` → `asic/ihp-lpu-routed/images/` | GPL-3.0 |
| `reports/lpu-final-metrics.json` | `chipotle` → `asic/ihp-lpu-routed/reports/` | GPL-3.0 |
| `reports/lpu-VPWR-grid-errors-before.rpt` | `chipotle` → `asic/ihp-lpu-routed/reports/` | GPL-3.0 |
| `reports/lpu-VPWR-grid-errors-after.rpt` | `chipotle` → `asic/ihp-lpu-routed/pdn/` | GPL-3.0 |
| `reports/lpu-VGND-grid-errors-before.rpt` | `chipotle` → `asic/ihp-lpu-routed/reports/` | GPL-3.0 |
| `reports/lpu-VGND-grid-errors-after.rpt` | `chipotle` → `asic/ihp-lpu-routed/pdn/` | GPL-3.0 |
| `reports/lpu-detailed-routing.drc` | `chipotle` → `asic/ihp-lpu-routed/reports/` | GPL-3.0 |
| `reports/lpu-detailed-routing.drc.lyrdb` | `chipotle` → `asic/ihp-lpu-routed/reports/` | GPL-3.0 |
| `reports/lpu-pdn-record.md` | `chipotle` → `asic/ihp-lpu-routed/pdn/README.md` | GPL-3.0 |
| `reports/lpu-manifest.json` | `chipotle` → `asic/ihp-lpu-routed/manifest.json` | GPL-3.0 |

**The copyright in these files is held by PRIZM (Piotr Słupski), the same
holder as this repository.** The licence under which they are *offered here*
is the author's to choose, and the choice made is Apache-2.0 for this
repository — but the provenance is recorded here because a reader deserves to
know that these files first shipped under GPL-3.0 in another repository, and
because the canonical, GPL-3.0 copies remain available at:

> <https://github.com/pryzmatpl/chipotle>

**If you redistribute this repository, the LPU artefacts are the part to look
at.** They are also the most useful part: the record of a real power-grid
defect, its diagnosis and its fix.

## 2. The XR64 artefacts

| artefact | origin | upstream licence |
|---|---|---|
| `gds/xr64_top_routed.gds.gz` + manifest | `pryzmatpl/xr64` → `gds/` | Apache-2.0 |
| `gds/xr64_blueprint.gds` + manifest | `pryzmatpl/xr64` → `gds/` | Apache-2.0 |
| `docs/images/xr64-*.png`, `xr64-*.json` | `pryzmatpl/xr64` → `docs/images/` | Apache-2.0 |
| `reports/xr64-*` | `pryzmatpl/xr64` → `reports/` | Apache-2.0 |
| `scripts/photonip-shots/*.py`, `shoot.mjs` | the PhotonIP flow's own renderers | Apache-2.0 |

The canonical copies, with their own CI and release assets, are at:

> <https://github.com/pryzmatpl/xr64>

## 3. The Granit LMX artefacts

| artefact | origin | upstream licence |
|---|---|---|
| `gds/granit_top_routed.gds.gz` + manifest | the PhotonIP run tree → `runs/four-chip-showcase/granit-lmx-32/harden/` | Apache-2.0 |
| `gds/granit_blueprint.gds` + manifest | the PhotonIP run tree → `runs/four-chip-showcase/granit-lmx-32/gds/` | Apache-2.0 |
| `docs/images/granit-*` | rendered from that die by the flow's own renderer | Apache-2.0 |
| `reports/granit-*` | the PhotonIP run tree → `runs/four-chip-showcase/granit-lmx-32/harden/` | Apache-2.0 |

## 4. The photonic blocks

| artefact | origin | upstream licence |
|---|---|---|
| `gds/adaptive_router.gds` | the PhotonIP run tree → `runs/four-chip-showcase/adaptive-router/` | Apache-2.0 |
| `gds/oeo_interconnect.gds` | the PhotonIP run tree → `runs/four-chip-showcase/oeo-interconnect/` | Apache-2.0 |
| `reports/adaptive-router-*`, `reports/oeo-interconnect-*` | the same run tree | Apache-2.0 |
| `adaptive-router.html`, `oeo-interconnect.html` | the same run tree | Apache-2.0 |

---

## 5. What is NOT in this repository

### The IHP SG13G2 PDK is not redistributed

The decks are **fetched by commit digest** and are never copied here:

| | |
|---|---|
| PDK | `ihp-sg13g2` @ `5e6d592e4002946a4616f798c357f0f3c06cf3b6` |
| upstream licence | Apache-2.0 (IHP — Integrated Hunger Systems) |
| where to get it | the foundry's own repository |

The **LEF abstracts** — the standard-cell, SRAM and I/O libraries — are
likewise not redistributed. A reader who wants to open the GDS in a PDK-aware
tool fetches the PDK and gets them from there.

### Third-party toolchains are not vendored

Yosys, OpenROAD, KLayout and the OpenLane container are not vendored. The
exact versions and the container digest are recorded in
`reports/granit-hardening-report.json` and `reports/xr64-hardening-report.json`,
so a reader can pull the same bits.

### The flow itself is not vendored

`scripts/photonip-shots/` holds the **renderers** — the small, self-contained
scripts that turn a GDS or a DEF into a picture. The full PhotonIP flow lives
in the PRIZM monorepo, and this repository ships the renderers because a
reader who wants to regenerate a picture needs those and nothing else.
