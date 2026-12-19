# Foundry gates — granit-lmx-32

**Status:** NOT READY — 26 blocker(s), 0 waiver(s)
**Generated:** 2026-12-06T01:00:26.231Z
**Run:** `/home/node/.jaisiu/workspace/jaisiu/runs/four-chip-showcase/granit-lmx-32`

## Gate A — Hierarchy freeze: NOT_RUN

| Check | Status | Detail |
|---|---|---|
| Streamed GDS present | pass | harden/gds/top_routed.gds · 231 cells · photonip_granit_lmx_hardened_routed |
| LEF abstract present | pass | harden/lef/photonip_granit_lmx_flat.lef · photonip_granit_lmx_flat · 4554 × 4190 µm · 40 pin(s) |
| Abstract size matches the hardened die | pass | LEF 4554 × 4190 µm; GDS 4554.001 × 4190.001 µm |
| Abstract exposes the block interface | pass | 40 LEF pin(s) |
| Run started from a decidable request | not_run | no preflight.json — this run was produced before the request preflight existed, so what it was asked to be is not recorded |
| Hardened netlist present | pass | harden/netlist/top_netlist.v |
| RTL functional simulation | not_run | not run: no rtl-sim-report.json; run `photonip rtl-sim --out <run>` |
| Cocotb block simulation | not_run | no cocotb-report.json; run `photonip rtl-sim --cocotb` |
| Abstract is unique to this block | pass | no other block shares this LEF hash |

## Gate B — Density-aware routing and fill: FAIL

| Check | Status | Detail |
|---|---|---|
| Metal2 global density | fail | 9.28 % outside the official limit |
| Metal3 global density | fail | 13.96 % outside the official limit |
| Metal4 global density | fail | 34.77 % outside the official limit |
| Metal5 global density | fail | 7.04 % outside the official limit |
| TopMetal1 global density | fail | 6.31 % outside the official limit |
| TopMetal2 global density | fail | 4.35 % outside the official limit |
| All density windows | fail | 6 density finding(s) across 6 layer(s) |
| Metal2 filler present | fail | density fails but no fill record |
| Metal3 filler present | fail | density fails but no fill record |
| Metal4 filler present | fail | density fails but no fill record |
| Metal5 filler present | fail | density fails but no fill record |
| TopMetal1 filler present | fail | density fails but no fill record |
| TopMetal2 filler present | fail | density fails but no fill record |
| Fill-aware precheck clean | not_run | the official precheck has no completion line (still running or aborted); partial empty tables are not a pass |

## Gate C — Antenna and via integrity: FAIL

| Check | Status | Detail |
|---|---|---|
| Antenna check after last metal edit | fail | latest log entry is fail — 485 net / 633 pin violation(s) |
| Via-stack integrity after last metal edit | not_run | latest log entry is not_run; top_drc.rpt predates the streamed GDS; re-run detailed route before trusting it |

## Gate D — Foundry signoff authority: FAIL

| Check | Status | Detail |
|---|---|---|
| Official DRC deck | fail | 2477 item(s) in 2 table(s) — violated: M4.d, metal4:Offgrid, TM1.b, TM2.b, NW.f, NW.c (+16 more) |
| Official antenna deck | fail | 89 item(s) in 2 table(s) |
| Official density deck | fail | 204 item(s) in 1 table(s) — violated: TM2.c, M2Fil.h, M4.j, M1Fil.k, M3Fil.h, M2.j (+11 more) |
| Electrical rule checks (well and latch-up tables) | pass | 4 table(s) clean: latchup, nbulay, nwell, pwellblock |
| LVS against schematic netlist | not_run | layout extracts cleanly with 0 error(s), but no schematic netlist exists to compare against — extraction is not LVS |
| Post-synthesis gate-level simulation | not_run | not run: no libs.ref/sg13g2_stdcell Verilog model under /home/node/.ciel; set --pdk-root (required by digital block(s): cpu, npu, sram, rom, pqc, link, interconnect, plic, timer, watchdog, clock, debug, gpio, uart, spi, i2c) |
| Post-layout simulation | not_run | not run: no post-layout.json; a routed netlist plus SDF simulation has not been run (required by digital block(s): cpu, npu, sram, rom, pqc, link, interconnect, plic, timer, watchdog, clock, debug, gpio, uart, spi, i2c) |
| IR/EM integrity | not_run | not run: no harden/reports/ir-em-evidence.json; run the irem stage (required by digital block(s): cpu, npu, sram, rom, pqc, link, interconnect, plic, timer, watchdog, clock, debug, gpio, uart, spi, i2c) |
| Multi-corner timing/power | fail | failed: top_timing.rpt, top_wns.rpt |
| GDS streams back in clean and on grid | pass | 1360836 shape(s), self-contained, on grid |

## Gate E — Tapeout package closure: PASS

| Check | Status | Detail |
|---|---|---|
| Tapeout package manifest | pass | photonip.tapeout-package/v1 |
| GDS hash matches the package | pass | manifest 7e7914af1eb825da…; file 7e7914af1eb825da… |
| Die size matches the package | pass | GDS 4554.001 × 4190.001 µm |
| Top cell matches the package | pass | GDS top photonip_granit_lmx_hardened_routed; manifest photonip_granit_lmx_hardened_routed |
| Layer map covers the streamed layers | pass | 41 layer(s) mapped |
| Package reports are present | pass | 10 report(s) present |

## Simulations

| Simulation | Status | Report |
|---|---|---|
| behavioral | pass | bench-report.json |
| corners | fail | top_timing.rpt, top_wns.rpt |
| antenna-via | fail | harden/tapeout/antenna-via-log.json |

