"""Unit tests for synthetic and empirical cross-sectional bathymetry constraints."""

from __future__ import annotations

import math
import numpy as np

from river_crossing.bathymetry import (
    EmpiricalCrossSectionBathymetry,
    SyntheticBankBathymetry,
    compute_effective_domain,
    load_empirical_bathymetry_from_repo,
)
from river_crossing.phase3.config import Phase3Config
from river_crossing.phase3.empirical_inputs import Phase2BRepository


def test_synthetic_bathymetry_exact_inversion() -> None:
    L = 72.37264250230656
    bath = SyntheticBankBathymetry(width_m=L, bank_slope=0.05, shelf_width_m=8.0, transition_width_m=4.0, main_depth_m=4.0)
    assert math.isclose(float(bath.depth(0.0)), 0.0)
    assert math.isclose(float(bath.depth(8.0)), 0.40)
    assert math.isclose(float(bath.depth(12.0)), 4.0)
    assert math.isclose(float(bath.depth(L / 2.0)), 4.0)
    assert math.isclose(float(bath.depth(L - 8.0)), 0.40)

    # 800 kg nominal hull: D = 0.26667 m, c_min = 0.15 m => h_req = 0.41667 m > 0.40 m
    h_req_800 = 800.0 / 3000.0 + 0.15
    c_h = bath.invert_depth(h_req_800)
    assert 8.0 < c_h < 8.05
    assert math.isclose(float(bath.depth(c_h)), h_req_800, rel_tol=1e-12)

    # Accessible intervals match exact inversion
    dom = compute_effective_domain(
        bath,
        prescribed_clearance_m=4.0,
        draft_m=800.0 / 3000.0,
        under_keel_clearance_m=0.15,
        enforce_draft=True,
    )
    assert dom.feasible
    assert math.isclose(dom.c_left_y0_m, c_h, rel_tol=1e-12)
    assert math.isclose(dom.c_right_yL_m, c_h, rel_tol=1e-12)

    # Draft disabled ignores bathymetry
    dom_e0 = compute_effective_domain(
        bath,
        prescribed_clearance_m=4.0,
        draft_m=800.0 / 3000.0,
        under_keel_clearance_m=0.15,
        enforce_draft=False,
    )
    assert math.isclose(dom_e0.c_left_y0_m, 4.0)


def test_fixed_endpoint_and_disconnected_domain_rejection() -> None:
    # Profile with a shallow central bar dividing the channel into two pools
    y = np.array([0.0, 5.0, 15.0, 20.0, 25.0, 35.0, 40.0])
    h = np.array([0.0, 2.0, 2.0, 0.2, 2.0, 2.0, 0.0])
    bath = EmpiricalCrossSectionBathymetry(y, h, name="bar_test")

    # Endpoints on opposite sides of the bar must be flagged disconnected
    dom = compute_effective_domain(
        bath,
        prescribed_clearance_m=0.0,
        draft_m=0.3,
        under_keel_clearance_m=0.15,
        enforce_draft=True,
        fixed_endpoints_m=(10.0, 30.0),
    )
    assert not dom.feasible
    assert dom.status == "infeasible_disconnected_domain"

    # Fixed endpoint inside shallow water must be rejected without relocation
    dom_end = compute_effective_domain(
        bath,
        prescribed_clearance_m=0.0,
        draft_m=0.3,
        under_keel_clearance_m=0.15,
        enforce_draft=True,
        fixed_endpoints_m=(0.5, 10.0),
    )
    assert not dom_end.feasible
    assert dom_end.status == "infeasible_endpoint_depth"


def test_empirical_py13_s2bis_bathymetry_loading() -> None:
    cfg = Phase3Config.from_toml(None, mode="standard")
    repo = Phase2BRepository(cfg)
    emp = load_empirical_bathymetry_from_repo(repo, "PY13", "S2Bis")
    assert emp.is_empirical
    assert math.isclose(emp.width_m, 72.37264250230656, abs_tol=1e-6)
    # Asymmetry preserved (left bank deeper than right bank near edge)
    assert float(emp.depth(emp.width_m - 0.5)) > float(emp.depth(0.5))
    # Steep edge: even h_req = 0.55 m is satisfied well inside 0.5 m from both banks
    ivs = emp.accessible_intervals(0.55)
    assert len(ivs) == 1
    assert ivs[0].y_min_m < 0.25
    assert emp.width_m - ivs[0].y_max_m < 0.25

