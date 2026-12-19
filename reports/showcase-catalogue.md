# Four-chip showcase

Generated 2026-11-14T13:18:36.383Z

| chip             | kind     | process                                       | headline                                            | verdict            |
| ---------------- | -------- | --------------------------------------------- | --------------------------------------------------- | ------------------ |
| granit-lmx-32    | device   | IHP SG13G2 (130 nm)                           | RV32IMC · 200 MHz · 16×16 INT8 · 2.6 × 2.6 mm       | blueprint-complete |
| xr64-64          | device   | 3 nm-class profile / IHP SG13G2 physical flow | RV64IM · 800 MHz · 64×64 INT8 · 1.4 × 1.4 mm        | blueprint-complete |
| adaptive-router  | photonic | IHP SG13G2 photonic layers                    | 1×4 MZI · select 3 · selected 0.933 · mask CV 0.504 | tapeout-candidate  |
| oeo-interconnect | photonic | IHP SG13G2 photonic layers                    | 0.90 A/W · 45.0 mV into 50 Ω · 25 GHz               | tapeout-candidate  |

## Summary

- 4 chips, 4 DRC-clean
- 2 device benches passing
- 163 artefacts

### granit-lmx-32 — Granit LMX — edge inference SoC

- **Profile:** `polskikrzem.granit.lmx` (RV32IMC / ilp32)
- **Process:** IHP SG13G2 (130 nm)
- **Die:** 2.6 × 2.6 mm; **SRAM:** 256 KiB; **NPU:** 16×16 INT8
- **Bench:** PASS (4 vectors)
- **DRC:** pass (0 findings)
- **Readiness:** `blueprint-complete`
- **Tape-out audit:** not run
- **Package:** `/mnt/temp2/PRIZM/Workspace/jaisiu/runs/four-chip-showcase/granit-lmx-32` (66 artefacts)

Prompt: _a 32-bit RISC-V inference SoC compatible with PolskiKrzem Granit LMX, 16x16 INT8 NPU, 200 MHz, IHP SG13G2_

### xr64-64 — PRIZM XR64 — low-power 64-bit XR compute subsystem

- **Profile:** `photonip.xr64.lp` (RV64IM / lp64)
- **Process:** 3 nm-class profile / IHP SG13G2 physical flow
- **Die:** 1.4 × 1.4 mm; **SRAM:** 256 KiB; **NPU:** 64×64 INT8
- **Bench:** PASS (4 vectors)
- **DRC:** pass (0 findings)
- **Readiness:** `blueprint-complete`
- **Tape-out audit:** not run
- **Package:** `/mnt/temp2/PRIZM/Workspace/jaisiu/runs/four-chip-showcase/xr64-64` (68 artefacts)

Prompt: _a 64-bit RV64IM XR compute subsystem with a 64x64 INT8 NPU, 800 MHz, 3 W envelope, IHP SG13G2 physical flow_

### adaptive-router — Adaptive 1×4 photonic router

- **Block:** `photonip.router.adaptive1x4`
- **Readiness:** `tapeout-candidate`
- **DRC:** pass (0 findings)
- **Package:** `/mnt/temp2/PRIZM/Workspace/jaisiu/runs/four-chip-showcase/adaptive-router` (15 artefacts)

Metrics:

- `selected_port_fraction`: 0.933254
- `worst_off_port_fraction`: 0.000000
- `total_fraction`: 0.933254
- `extinction_ratio_db`: 149.700000
- `insertion_loss_db`: 0.351200
- `trim_phase_error_rad`: 0.000000
- `mask_length_error_um`: 0.000000
- `mask_segment_count`: 34.000000
- `mask_length_cv`: 0.503764
- `mask_seed`: 1017.000000
- `select`: 3.000000
- `phase_efficiency_rad_per_um`: 0.035000
- `heater_phase_1_rad`: 3.141593
- `heater_phase_2_rad`: 3.141593
- `heater_phase_3_rad`: 0.000000
- `output1_fraction`: 0.000000
- `output2_fraction`: 0.000000
- `output3_fraction`: 0.933254
- `output4_fraction`: 0.000000
  Routing table:
- `out1`: 0.000% at 1550 nm
- `out2`: 0.000% at 1550 nm
- `out3`: 93.325% at 1550 nm
- `out4`: 0.000% at 1550 nm

Prompt: _an adaptive 1x4 photonic router with a pseudo-random trim mask, select output 3, seed 1017, at 1550 nm_

### oeo-interconnect — Optical-to-electrical interconnect

- **Block:** `photonip.oeo.interconnect`
- **Readiness:** `tapeout-candidate`
- **DRC:** pass (0 findings)
- **Package:** `/mnt/temp2/PRIZM/Workspace/jaisiu/runs/four-chip-showcase/oeo-interconnect` (14 artefacts)

Metrics:

- `optical_input_mw`: 1.000000
- `responsivity_a_per_w`: 0.900000
- `photocurrent_ma`: 0.900000
- `electrical_output_mv`: 45.000000
- `conversion_gain_db`: -26.935750
- `modulator_vpi_v`: 2.500000
- `bias_v`: 2.200000
- `extinction_ratio_db`: 14.390245
- `insertion_loss_db`: 0.540000
- `electro_optic_bandwidth_ghz`: 25.000000
- `power_mw`: 3.190000

Prompt: _an optical-to-electrical interconnect at 1550 nm with responsivity 0.9 and 25 GHz bandwidth_

## What this is not

- A device package is a blueprint + reference RTL + floorplan + DRC check, not a
  routed, timed or foundry-signed-off die.
- The 3 nm-class XR64 profile and the 130 nm IHP physical flow are different
  design points. The package states both; do not merge them in a deck.
- The photonic blocks are a layout + behavioural model + DRC subset, not a
  foundry DRC/LVS sign-off. The router's mask is pseudo-random geometry solved
  to the target phase; its routing table is a network-model result, not FDTD.
- The O/E/E/O block is a deterministic link budget, not an extracted transceiver
  or a measured eye diagram.
- Tape-out readiness is a separate audit and still fails `G-R1-SIGNOFF` for the
  missing human `SignoffRecord`.
