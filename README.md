# PhotonIP showcase — four chips, one flow, the evidence behind each claim

**Four designs taken from one deterministic flow: two digital SoCs that were
synthesised, placed, routed and streamed out as GDSII on an **open PDK**
(IHP SG13G2, 130 nm), and two photonic blocks that were DRC-checked against a
named rule set. Everything here is a file you can open. Every number is
counted out of a file in this repository, and every claim names the artefact
that earns it.**

PRIZM · <https://pryzm.at> · Apache-2.0

---

## What is in here

| chip | kind | what it is | state |
|---|---|---|---|
| [`granit-lmx-32`](docs/granit-lmx-32.md) | digital SoC | RV32IMC · 200 MHz · 16×16 INT8 NPU · 256 KiB SRAM | **placed and routed**, GDS streamed; sign-off gates FAIL |
| [`xr64-64`](docs/xr64-64.md) | digital SoC | RV64IM · 64×64 INT8 NPU · 256 KiB SRAM | **placed and routed**, GDS streamed; sign-off gates FAIL |
| [`lpu`](docs/lpu.md) | digital SoC | PRYZM LPU — weight-stationary INT8 systolic GEMM | **placed and routed**; the power grid was broken, was diagnosed, and was fixed — 74 VPWR violations → 0 |
| [`adaptive-router`](docs/adaptive-router.md) | photonic block | 1×4 MZI router with a phase-select trimming network | DRC-clean, tape-out candidate |
| [`oeo-interconnect`](docs/oeo-interconnect.md) | photonic block | electro-optic Mach–Zehnder interconnect | DRC-clean, tape-out candidate |

Two of these are also published as **complete repositories** with their own
RTL, flow, CI and release assets:

- **XR64** → <https://github.com/pryzmatpl/xr64> — the full 64-bit XR compute
  subsystem, with the routed die as a release asset and a CI that refuses to
  publish a picture that names a die the release does not ship.
- **chipotle** → <https://github.com/pryzmatpl/chipotle> — the open INT8
  inference chip, whose ASIC lane is the LPU die above.

This repository is the **cross-section**: the die photographs, the geometry
sidecars that bind a picture to a byte stream, the gate ledgers that say what
is still broken, and the two photonic blocks that have no separate home.

---

## The honest part, first

**None of the three digital designs has passed sign-off, and this repository
says so in its first screen rather than its last.** The routed digital dies
have **24**, **26** and a named power-grid defect that was found and fixed.
They are published *because* they are real routed layouts with named,
reproducible failures — that is more useful to the open-source community
than another set of diagrams of a die that was never built.

What is **not** claimed anywhere in this repository:

- no foundry sign-off — the `G-R1-SIGNOFF` gate fails on both digital dies;
- no silicon — these are GDSII packages, not fabricated dies;
- no LVS — extraction is not LVS, and no schematic netlist exists to compare;
- no complete DRC — the official decks were run and they **fail**; the
  per-rule output is in the reports, not summarised away.

## The four tiers

Every claim in this repository is one of four things, and the tier is stated
wherever a number appears:

| tier | meaning |
|---|---|
| **measured** | a deterministic tool produced the number and the artefact is in this repository |
| **modelled** | an estimate with a stated basis and a stated sensitivity |
| **derived** | computed from measured or published quantities |
| **absent** | no evidence — and it says so |

---

## The die photographs, and how to trust them

Every picture in `docs/images/` travels with a **sidecar** that carries the
SHA-256 of the exact GDS byte stream it was drawn from. A reader can prove
the picture and the die are the same thing:

```bash
sha256sum gds/granit_lmx_top_routed.gds
# 7e7914af1eb825da2c5cd7c20935e607bdee63fef660216f5192ab3576e63011

python3 -c "import json;print(json.load(open('docs/images/granit-routed-die-geometry.json'))['source']['sha256'])"
# 7e7914af1eb825da2c5cd7c20935e607bdee63fef660216f5192ab3576e63011
```

This is the property that makes the pictures worth publishing. A diagram of a
die is an illustration; a photograph bound to a digest is **evidence**.

## Licence

Apache-2.0 — see [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE). The IHP SG13G2
PDK is Apache-2.0 and is **not** redistributed here: the decks are fetched
by commit digest and the LEF abstracts are not redistributed either.
