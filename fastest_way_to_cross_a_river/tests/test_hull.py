"""Unit tests for idealized rectangular hull hydrostatics and drag scaling."""

from __future__ import annotations

import math
import pytest

from river_crossing.hull import HullParameters


def test_nominal_hull_archimedes_and_freeboard() -> None:
    hull = HullParameters()
    assert math.isclose(hull.waterplane_area_m2, 3.0)
    assert math.isclose(hull.max_admissible_mass_kg, 1200.0)
    assert hull.is_freeboard_feasible(1200.0)
    assert not hull.is_freeboard_feasible(1201.0)

    for m in (100.0, 200.0, 400.0, 800.0, 1200.0):
        assert math.isclose(hull.displaced_mass_kg(m), m, rel_tol=1e-12)
        assert math.isclose(hull.draft_m(m) + hull.freeboard_m(m), hull.hull_depth_m, rel_tol=1e-12)

    assert math.isclose(hull.draft_m(400.0), 0.4 / 3.0, rel_tol=1e-12)
    assert math.isclose(hull.freeboard_m(400.0), 0.55 - 0.4 / 3.0, rel_tol=1e-12)


def test_reference_drag_and_speed_calibration() -> None:
    hull = HullParameters()
    for alpha in (0.0, 0.25, 0.50, 1.0):
        kd_ref = hull.drag_coefficient_kg_m(100.0, variable_drag=True, drag_alpha=alpha)
        v_ref = hull.steady_speed_m_s(100.0, variable_drag=True, drag_alpha=alpha)
        assert math.isclose(kd_ref, 10.0, rel_tol=1e-12)
        assert math.isclose(v_ref, 1.5, rel_tol=1e-12)

    # Constant-drag limit recovers exact reference values at all masses
    for m in (100.0, 400.0, 800.0, 1200.0):
        boat_const = hull.to_dynamic_boat_parameters(m, variable_drag=False)
        assert math.isclose(boat_const.drag_coeff_kg_m, 10.0)
        assert math.isclose(boat_const.terminal_speed_m_s, 1.5)
        assert math.isclose(boat_const.propulsion_force_n, 22.5)
        assert math.isclose(boat_const.effective_mass_kg, m)

    # Mixed drag model (alpha = 0.25) predicts ~0.84 m/s at 800 kg
    v800 = hull.steady_speed_m_s(800.0, variable_drag=True, drag_alpha=0.25)
    assert 0.83 < v800 < 0.85

    # Higher alpha yields larger drag and lower speed for m > m_ref
    v_a0 = hull.steady_speed_m_s(800.0, drag_alpha=0.0)
    v_a25 = hull.steady_speed_m_s(800.0, drag_alpha=0.25)
    v_a50 = hull.steady_speed_m_s(800.0, drag_alpha=0.50)
    assert v_a0 > v_a25 > v_a50


def test_waterplane_area_and_added_mass_helpers() -> None:
    hull = HullParameters()
    h2 = hull.with_waterplane_area(2.0)
    h4 = hull.with_waterplane_area(4.0)
    assert math.isclose(h2.length_m, 3.0)
    assert math.isclose(h2.max_admissible_mass_kg, 800.0)
    assert math.isclose(h4.max_admissible_mass_kg, 1600.0)

    h_add = hull.with_added_mass_fraction(0.5)
    assert math.isclose(h_add.effective_mass_kg(400.0), 600.0)
    # Draft depends strictly on physical mass, not effective mass
    assert math.isclose(h_add.draft_m(400.0), hull.draft_m(400.0))

    with pytest.raises(ValueError):
        hull.with_drag_alpha(1.5)
    with pytest.raises(ValueError):
        hull.with_added_mass_fraction(-0.1)

