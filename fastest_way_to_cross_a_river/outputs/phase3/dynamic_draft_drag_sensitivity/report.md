# Influence of Boat Mass, Draft, and Hydrodynamic Drag on Optimal River-Crossing Trajectories

## 1. Scope and Provenance
- **Empirical site**: Upper Rhône at Pyrimont, cross-section `PY13`, stage `S2Bis`, published discharge `432.8 m³/s` (reported ADCP discharge `415.69 m³/s`), wetted width `L = 72.3726 m`, reconstruction `E3_smooth_hermite` (`PCHIP`).
- **Assumed physical model (illustrative, uncalibrated)**: Flat-bottomed rectangular hull (`L_h = 3.0 m`, `B_h = 1.0 m`, `A_w = 3.0 m²`, `H_h = 0.55 m`, `f_min = 0.15 m`, `m_max = 1,200 kg`, `m_empty = 100 kg`, `ρ = 1,000 kg/m³`), constant propulsion force `F_p = 22.5 N`, `k_d,0 = 10 kg/m`, nominal drag weighting `α = 0.25`, nominal UKC `c_min = 0.15 m`.
- **Bathymetry**: Empirical `PY13 S2Bis` ADCP profile and idealized synthetic bank profiles (`s ∈ {0.025, 0.05, 0.10, 0.20}`, `b = 8 m`, `w = 4 m`, `H = 4.0 m`; discharge-matched `H_Q = 4.119 m` using upper-layer velocity).

## 2. Empirical vs. Synthetic Bathymetry
- **Empirical `PY13 S2Bis`**: Measured depths at the first/last observed positions (`~0.50 m` from each bank) are already **`1.711 m`** (right) and **`2.112 m`** (left). The extrapolated minimum clearances of `0.13–0.16 m` at `1,200 kg` lie *inside* the unmeasured `0.50 m` near-bank gaps and are **not directly measured**; the defensible conclusion is simply that the measurements suggest steep banks with no significant draft restriction beyond `0.50 m`.
- **Synthetic gently sloping banks (`s = 0.05`)**: Required depth `0.417 m` at `800 kg` pushes the boat to `8.02 m` offshore (`u = 1.297 m/s`), activating the draft constraint above the exact threshold **`m_threshold = ρ A_w (s c_0 − c_min) = 750 kg`** at `c_0 = 8 m`.

## 3. Analytical Reachability Thresholds (Nominal `s = 0.05`, `α = 0.25`)
| Prescribed `c_0` (m) | Drag only `E2` (kg) | Draft & drag `E3` (kg) |
|---:|---:|---:|
| 0 | Above 1,200 | 309.7 |
| 2 | 814.8 | 309.7 |
| 4 | 404.1 | 309.7 |
| 8 | 209.8 | 209.8 |

## 4. Stage 0 Reproduction Check
- Freshly recomputed **`12`** benchmark cases (`8` at `100 kg` + `4` earlier refined optima at `110, 350, 600, 800 kg` on `N = 280`): max `|diff|` = **`5.68e−13 s`**. The remaining `56` rows in `baseline_reproduction.csv` are carried from the earlier archive (`source = loaded_prev_cache`).

## 5. Key Validated Quantitative Results (`G1`, `c_0 = 8 m`)
- **E1 (Draft only, refined `N = 180/280`)**: **flat minimum around `700–750 kg`** (sampled `N = 280` minimum `725 kg`, `T_dyn* = 237.210 s`, gain **`+8.98%`**; `650, 700, 725, 750 kg` all lie within `0.06 s`, just below the `750 kg` shelf-edge threshold).
- **E2 / E3 (Drag / Draft & drag, `N = 280`)**: the original `800 kg` crossing is **dynamically unreachable** (`V_∞ = 0.841 m/s < u_min = 1.295 m/s`; reachability limit `209.8 kg`). At the optimal empty-hull mass `100 kg`, `T_dyn* = 250.650 s`, gain **`+3.82%`** (**`42.6%`** of the original `8.96%` gain; `N = 180` gave `250.421 s`, `+3.91%`). Note: `100 kg` is the empty hull, not a cargo-throughput optimum.
- **Unexpected high-mass `E0` branch (`G1, c_0 = 0 m, 1,200 kg, N = 280`)**: `T_dyn = 67.452 s` (`+27.21%`, `err = 1.9 mm`), confirming a ballistic coasting branch specific to constant drag and free initial cruising momentum.

## 6. Validation & Cache-Provenance Freeze Summary
- **Cache-reference consistency**: repaired **`51`** stale `phys_key` references in `mass_sensitivity_results.csv` and **`36`** in `sensitivity_results.csv`; **`0`** mismatches remain.
- **Validation table (`validation.csv`)**: **`10/10`** checks passed (`bathymetry_max_ukc_violation_m_validated = 0.0228 m`, `ode_endpoint_error_max_m_validated = 0.1070 m`). Independent ODE extrema were used for all `80/80` empirical trajectories and all newly revalidated synthetic solutions; the remaining `229` synthetic legacy solutions were verified using conservative domain-violation bounds (maximum UKC violation `0.0018 m` in Stage 1 and `0.0111 m` in Stage 3, both well within the `0.025 m` tolerance).
- **Mesh convergence diagnostics**: median `|T_N180 − T_N100|` = **`0.0382 s`**, max = **`0.7715 s`** (`0.31%`, `G2 E1 800 kg`).
- **Reachability provenance**: all `38` Stage 1 and `177` Stage 3 unreachable entries are verified analytically as `infeasible_current_exceeds_speed` (`0` kinematic solver failures).
- **Stage 1**: **`207`** continuously validated, **`27`** remaining `check_required` candidates (excluded from optimum/gain selection and tracked in `mass_optima.csv`).
- **Heatmap (`slope × α`)**: **`71`** continuously validated, **`5`** remaining unvalidated finite candidates.

## 7. Physical Limitations
- **Finite hull dimensions**: the boat is modeled as a point mass. An extrapolated clearance of `0.16 m` does not guarantee that a `3 m × 1 m` hull stays fully inside navigable water.
- **Synthetic bathymetry decoupling**: synthetic bank profiles retain the empirical `PY13 S2Bis` velocity profile to isolate depth-access effects, not to represent a hydrodynamically consistent new river.
- **Uncalibrated drag and constant thrust**: no engine-power curve, rotational inertia, steering-rate limits, or unsteady/turbulent currents (reserved for Part II).
- **Cross-geometry normalization**: Figure 4 Panel D normalizes `G2` gains against the `G1 8 m` reference (`8.96%`) as a visual benchmark, not literal retention across identical geometries.

## 8. Reproducibility Bundle
All experiment, freeze, and figure-generation scripts (including the style helper `generate_figure_p4_predicted_travel_times.py`) are bundled alongside `manifest.json` under `outputs/phase3/dynamic_draft_drag_sensitivity/reproducibility/`:
- `phase3_dynamic_draft_drag_sensitivity.py`
- `phase3_draft_drag_revalidation.py`
- `phase3_draft_drag_freeze.py`
- `generate_figure_draft_drag_sensitivity.py`
- `generate_figure_p4_predicted_travel_times.py`
- `manifest.json`
