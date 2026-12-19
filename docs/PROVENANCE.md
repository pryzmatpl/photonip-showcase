# PhotonIP showcase — provenance

Every file in this repository, where it came from, and how it was produced.
Nothing here was hand-written except the prose in `README.md` and `docs/*.md`.

**PRIZM · <https://pryzm.at> · Apache-2.0**

---

## The rule this repository follows

**A number is a result only when an artefact in this repository produces it.**
Where a number came from a model rather than a measurement, the document
saying so says `modelled` next to it — not in a footnote, next to the number.

Three tiers appear in these documents:

| tier | meaning | example |
|---|---|---|
| **measured** | a deterministic tool produced the number and the artefact is here | DRC violations, shape counts, placed instances |
| **modelled** | an estimate with a stated basis and a stated sensitivity | the optical metrics of the two photonic blocks |
| **derived** | computed from measured or published quantities | NPU throughput, conversion gain |

**absent** — no evidence — is a fourth state, and it is used: `not_run` gates,
the empty cross-solver comparisons, and the four stated limitations on each
photonic block.

---

## The source tree

Everything came from one deterministic run tree, on one machine:

```
runs/four-chip-showcase/
├── catalogue.json          the four chips, their verdicts and warnings
├── catalogue.md            the same, as prose
├── granit-lmx-32/          the RV32IMC SoC
├── xr64-64/                the RV64IM SoC
├── adaptive-router/        the 1x4 photonic router
└── oeo-interconnect/       the electro-optic interconnect
```

## The toolchain, pinned

Both digital dies were produced by the same pinned flow, and the digests are
recorded in each design's own `hardening-report.json`:

| tool | version |
|---|---|
| OpenROAD | `87af90f72f3f9be1fdfa1d886f0dd8d8b8f34694` |
| Yosys | `0.46+e97731b9dda91fa5fa53ed87df7c34163ba59a41` |
| KLayout | `0.29.10` |
| Container | `ghcr.io/tinytapeout/openlane2:ihp-v3.0.0.dev23` |
| Container digest | `sha256:0f09f8ac9da2c6a31595c8eb07de27844a2efd8a172ee28fe9b52ae2b86c9035` |
| PDK | `ihp-sg13g2` @ `5e6d592e4002946a4616f798c357f0f3c06cf3b6` |
| Stdcell | `sg13g2_stdcell` |
| SRAM | `RM_IHPSG13_1P_8192x32_c4` |

The PDK is **fetched by commit digest and not redistributed here**. The IHP
SG13G2 decks are Apache-2.0.

## How each picture was made

The die photographs are rendered from the **layout database of the GDSII that
is shipped in this repository**, by the flow's own renderer:

```bash
python3 scripts/photonip-shots/routed-gds.py \
  gds/granit_lmx_top_routed.gds out.png --size 2400 --style flow
```

The placement and routing views come from the **DEF the router wrote**:

```bash
python3 scripts/photonip-shots/def2svg.py \
  harden/pnr/top_detail.def placement.svg --no-routing --points \
  --counts-json counts.json
node scripts/photonip-shots/shoot.mjs fit file://placement.svg placement.png
```

The scripts are in [`scripts/photonip-shots/`](scripts/photonip-shots/) and
are the same ones the design flow itself uses.

## The sidecars, and why they exist

Each picture travels with a sidecar that carries the SHA-256 of the GDS it
was drawn from:

| sidecar | what it binds |
|---|---|
| `images/*-routed-die-geometry.json` | the digest, the top cell, the bounding box and the per-layer shape count of the die |
| `images/*-routed-counts.json` | the instance, net, segment and via counts, read out of the DEF |

The geometry sidecar's numbers are read out of the layout database by
`xr64-die-geometry.py`; the counts sidecar's are read out of the DEF by
`def2svg.py`. Neither is typed in.

**The counts sidecar carries no digest of its own**, which is a known gap:
it binds to a DEF, not to a die, so a reader cannot prove from the sidecar
alone that it describes the die next to it. The XR64 repository closes that
gap in CI; here the DEF is shipped alongside the GDS so the pairing can be
checked by hand.

## The catalogue is a point-in-time snapshot, and it is stale

`reports/showcase-catalogue.json` and `reports/showcase-catalogue.md` were
generated **2026-11-14**, *before* the digital designs were hardened. They
therefore say of both digital chips:

> *"GDS is a floorplan with block footprints, pads, power grid and bus
> spines; it is not placed-and-routed."*

That was true on 14 November and it is **not true of the dies this
repository ships**. The hardening run completed afterwards — the gate ledger
(`reports/granit-gates.md`, `reports/xr64-gates.md`, generated 2026-12-06)
records the streamed GDS, its top cell and its shape count, and the die
photographs in `docs/images/` are rendered from those routed GDSII files.

The catalogue is kept here **unedited**, because a snapshot that has been
left to drift is worth less than one that is honestly dated. Read it for
what it said on the day it was generated; read the gate ledgers for what is
true of the shipped dies.

## The gates

`reports/*-gates.md` and `reports/*-gates.json` are the flow's own gate
ledgers, **copied unedited**. They are the authority on what is broken, and
this repository does not summarise them away — the numbers in the prose
documents are transcribed from these files, and where they disagree with the
ledger, the ledger wins.

## What is deliberately absent

- **The PDK.** Fetched by digest, never redistributed.
- **The LEF abstracts.** Same reason; the decks are Apache-2.0 and the
  community should get them from the foundry's own tree.
- **Any sign-off.** There is none. `G-R1-SIGNOFF` fails on both digital dies.
- **Any silicon.** These are GDSII packages.
- **Any schematic netlist.** So there is no LVS, and the gate says `not_run`.

## Third-party licences

The IHP SG13G2 PDK is Apache-2.0 and is fetched, not shipped. See
[`NOTICE`](NOTICE) and [`THIRD-PARTY-LICENSES.md`](THIRD-PARTY-LICENSES.md).
