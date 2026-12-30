"""Unit and analytical benchmark tests for coupled draft/drag dynamic crossing."""

from __future__ import annotations

import math
import numpy as np

from river_crossing.bathymetry import SyntheticBankBathymetry
from river_crossing.flows.longitudinal import UniformLongitudinalFlow
from river_crossing.hull import HullParameters
from river_crossing.phase3.config import Phase3Config
from river_crossing.phase3.empirical_inputs import Phase2BRepository
from river_crossing.solvers.dynamic_boat import solve_dynamic_uniform_analytical
from river_crossing.solvers.dynamic_draft_drag import (
    solve_coupled_crossing,
    solve_kinematic_g2,
    solve_still_water_cold_start_analytical,
)


def test_still_water_cold_and_cruising_analytical_benchmarks() -> None:
    hull = HullParameters()
    for m in (100.0, 400.0, 800.0):
        boat = hull.to_dynamic_boat_parameters(m, variable_drag=True, drag_alpha=0.25)
        L = 50.0
        bm = solve_still_water_cold_start_analytical(L, boat)
        ref = solve_dynamic_uniform_analytical(L, 0.0, boat, start_condition="cold_start")
        assert math.isclose(bm["travel_time_s"], ref["dynamic_time_s"], rel_tol=1e-11)
        assert math.isclose(bm["distance_check_m"], L, rel_tol=1e-10)

        # Cruising start in still water must equal L / V_inf
        ref_cr = solve_dynamic_uniform_analytical(L, 0.0, boat, start_condition="cruising_start")
        assert math.isclose(ref_cr["dynamic_time_s"], L / boat.terminal_speed_m_s, rel_tol=1e-12)


def test_dynamic_solver_matches_still_water_analytical() -> None:
    hull = HullParameters()
    boat = hull.to_dynamic_boat_parameters(400.0, variable_drag=True, drag_alpha=0.25)
    L = 30.0
    flow = UniformLongitudinalFlow(river_width=L, current_speed=0.0)
    bath = SyntheticBankBathymetry(width_m=L, bank_slope=0.5, shelf_width_m=2.0, transition_width_m=2.0, main_depth_m=4.0)

    res_cold = solve_coupled_crossing(
        flow,
        bath,
        hull,
        physical_mass_kg=400.0,
        prescribed_clearance_m=0.0,
        enforce_draft=False,
        variable_drag=True,
        start_condition="cold_start",
        n_intervals=60,
    )
    bm_cold = solve_still_water_cold_start_analytical(L, boat)
    assert res_cold["validation_status"] == "valid"
    assert abs(res_cold["dynamic_time_s"] - bm_cold["travel_time_s"]) < 0.05

    res_cr = solve_coupled_crossing(
        flow,
        bath,
        hull,
        physical_mass_kg=400.0,
        prescribed_clearance_m=0.0,
        enforce_draft=False,
        variable_drag=True,
        start_condition="cruising_start",
        n_intervals=60,
    )
    assert res_cr["validation_status"] == "valid"
    assert abs(res_cr["dynamic_time_s"] - L / boat.terminal_speed_m_s) < 0.02


def test_g2_kinematic_and_unreachable_detection() -> None:
    cfg = Phase3Config.from_toml(None, mode="standard")
    repo = Phase2BRepository(cfg)
    scen = repo.get_scenario("PY13", "S2Bis", "E3_smooth_hermite")
    L = scen.wetted_width_m

    # G2 with interior endpoints (10, L-10) inside accessible domain [3.67, L-3.67]
    res_g2 = solve_kinematic_g2(scen.flow, 3.67, L - 3.67, 10.0, L - 10.0, 1.5, n_samples=401)
    assert res_g2.success
    assert abs(res_g2.x[-1]) < 1e-2
    assert abs(res_g2.y[0] - 10.0) < 1e-6
    assert abs(res_g2.y[-1] - (L - 10.0)) < 1e-6
    # Verify boat actually exploits slower near-bank water below y = 10 m
    assert float(np.min(res_g2.y)) < 10.0

    # At V_inf = 0.84 m/s and c = 5.67 m (u_min ~ 1.20 m/s), crossing must be UNREACHABLE
    res_unr = solve_kinematic_g2(scen.flow, 5.67, L - 5.67, 10.0, L - 10.0, 0.84)
    assert not res_unr.success
    assert res_unr.status.value == "unreachable"


def test_coupled_crossing_freeboard_and_ukc_check() -> None:
    cfg = Phase3Config.from_toml(None, mode="standard")
    repo = Phase2BRepository(cfg)
    scen = repo.get_scenario("PY13", "S2Bis", "E3_smooth_hermite")
    L = scen.wetted_width_m
    hull = HullParameters()
    bath = SyntheticBankBathymetry(width_m=L, bank_slope=0.05, shelf_width_m=8.0, transition_width_m=4.0, main_depth_m=4.0)

    # Freeboard exceeded
    over = solve_coupled_crossing(scen.flow, bath, hull, physical_mass_kg=1400.0, prescribed_clearance_m=0.0)
    assert over["solver_status"] == "infeasible_freeboard"

    # E3 at 800 kg with s=0.05: V_inf ~ 0.84 < u(c_h) ~ 1.30 => dynamically unreachable
    unr = solve_coupled_crossing(scen.flow, bath, hull, physical_mass_kg=800.0, prescribed_clearance_m=0.0, enforce_draft=True, variable_drag=True)
    assert unr["solver_status"] == "infeasible_dynamic_unreachable"

    # E1 at 200 kg with G2 (yA=yB=10 m) must preserve exact endpoints and UKC
    ok = solve_coupled_crossing(
        scen.flow,
        bath,
        hull,
        physical_mass_kg=200.0,
        prescribed_clearance_m=0.0,
        enforce_draft=True,
        variable_drag=False,
        fixed_endpoints_m=(10.0, L - 10.0),
        n_intervals=80,
    )
    assert ok["validation_status"] in ("valid", "ode_valid_unflagged_opt")
    assert ok["ukc_violation_m"] <= 0.025
    assert abs(ok["trajectory"]["y_m"][0] - 10.0) < 1e-4
    assert abs(ok["trajectory"]["y_m"][-1] - (L - 10.0)) < 1e-4
