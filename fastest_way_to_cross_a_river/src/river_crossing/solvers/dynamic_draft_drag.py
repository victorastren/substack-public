"""Coupled draft, drag, and dynamic minimum-time river-crossing solver utilities.

Wraps the existing unmodified `solve_dynamic_minimum_time` and `solve_optimal_longitudinal`
solvers, adds an exact Pontryagin kinematic solver for interior fixed-endpoint crossings (G2),
provides the analytical still-water cold-start benchmark, and validates continuous bathymetric
under-keel clearance along integrated trajectories.
"""

from __future__ import annotations

import math
from typing import Any
import numpy as np
from numpy.typing import NDArray
from scipy.optimize import brentq

from ..bathymetry import BathymetryProfile, compute_effective_domain
from ..flows.empirical import RestrictedLongitudinalFlow
from ..hull import HullParameters
from ..models import LongitudinalFlow
from ..results import NavigationResult, NavigationStatus, compute_arc_length, make_failed_result
from .dynamic_boat import (
    DynamicBoatParameters,
    StartCondition,
    solve_dynamic_minimum_time,
)
from .longitudinal import solve_optimal_longitudinal


def _log_cosh_stable(z: float) -> float:
    az = abs(float(z))
    return az + math.log(0.5 * (1.0 + math.exp(-2.0 * az)))


def solve_still_water_cold_start_analytical(
    distance_m: float,
    boat: DynamicBoatParameters,
) -> dict[str, float]:
    """Exact still-water quadratic-drag cold-start acceleration benchmark.

    With V(t) = V_inf tanh(t / tau) and l(t) = V_inf tau ln(cosh(t / tau)),
    where tau = m_eff / sqrt(F_p * k_d) == response_time_s.
    """
    L = float(distance_m)
    v_inf = boat.terminal_speed_m_s
    fp = boat.propulsion_force_n
    kd = boat.drag_coeff_kg_m
    tau = boat.effective_mass_kg / math.sqrt(fp * kd)
    y_val = L / (v_inf * tau)
    if y_val > 35.0:
        z_star = y_val + math.log(2.0)
    else:
        z_star = math.acosh(math.exp(y_val))
    t_star = tau * z_star
    return {
        "tau_s": tau,
        "travel_time_s": t_star,
        "final_speed_m_s": v_inf * math.tanh(t_star / tau),
        "distance_check_m": v_inf * tau * _log_cosh_stable(t_star / tau),
    }


def _pontryagin_segment_integrals(
    ys: NDArray[np.float64],
    ws: NDArray[np.float64],
    px: float,
) -> tuple[float, float, NDArray[np.float64], NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]:
    """Integrate exact Pontryagin drift (dx/L_seg) and time (T*V) along increasing ys.

    Uses cos(theta(y)) = -px / (1 + px * w(y)), assuming |cos(theta)| <= 1 everywhere on ys.
    """
    denom = 1.0 + px * ws
    cos_th = np.clip(-px / denom, -1.0, 1.0)
    sin_sq = np.maximum(0.0, 1.0 - cos_th * cos_th)
    sin_th = np.sqrt(sin_sq)
    # Regularize exact turning point only for quadrature via alpha-like u = sqrt(y - y_turn)
    eps = 1e-12
    integrand_dx = (ws + cos_th) / np.maximum(sin_th, eps)
    integrand_dt = 1.0 / np.maximum(sin_th, eps)
    dx_total = float(np.trapezoid(integrand_dx, ys))
    dt_total = float(np.trapezoid(integrand_dt, ys))
    return dx_total, dt_total, cos_th, sin_th, integrand_dx, integrand_dt


def _segment_with_sqrt_sub(
    flow: LongitudinalFlow,
    y0: float,
    y1: float,
    boat_speed: float,
    px: float,
    *,
    singularity_at: str | None = None,
    n_pts: int = 801,
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]:
    """High-accuracy Pontryagin segment from y0 -> y1 (ascending or descending).

    When cos(theta) -> -1 at one endpoint, uses quadratic clustering y = y_s + s^2*(y_e - y_s)
    so the integrable 1/sqrt(y - y_s) singularity is resolved cleanly with zero bias.
    """
    u_grid = np.linspace(0.0, 1.0, n_pts, dtype=np.float64)
    if singularity_at == "start":
        ys = y0 + (y1 - y0) * (u_grid * u_grid)
    elif singularity_at == "end":
        ys = y1 + (y0 - y1) * ((1.0 - u_grid) ** 2)
    else:
        ys = y0 + (y1 - y0) * u_grid

    sgn_y = 1.0 if y1 >= y0 else -1.0
    ws = np.asarray(flow.velocity(ys), dtype=np.float64) / boat_speed
    denom = 1.0 + px * ws
    cos_th = np.clip(-px / denom, -1.0, 1.0)
    sin_abs = np.sqrt(np.maximum(0.0, 1.0 - cos_th * cos_th))
    th = np.arctan2(sgn_y * sin_abs, cos_th)

    # Change-of-variable quadrature directly on u_grid eliminates 1/sqrt singularity analytically!
    dy_du = np.gradient(ys, u_grid)
    if singularity_at == "start":
        dy_du = 2.0 * (y1 - y0) * u_grid
    elif singularity_at == "end":
        dy_du = 2.0 * (y1 - y0) * (1.0 - u_grid)
    abs_dy_du = np.abs(dy_du)

    # Evaluate safe ratio |dy/du| / sin_abs using l'Hopital value at exact singular endpoint
    ratio = np.empty_like(u_grid)
    mask = sin_abs > 1e-9
    if not np.any(mask):
        # Degenerate segment where w(y) <= w_turn everywhere on [y0, y1]
        ratio.fill(0.0)
    else:
        ratio[mask] = abs_dy_du[mask] / sin_abs[mask]
        if not np.all(mask):
            good_idx = np.where(mask)[0]
            ratio[~mask] = np.interp(u_grid[~mask], u_grid[good_idx], ratio[good_idx])

    dt_du = ratio / boat_speed
    dx_du = (ws + cos_th) * ratio

    du = np.diff(u_grid)
    t_rel = np.concatenate([[0.0], np.cumsum(0.5 * (dt_du[:-1] + dt_du[1:]) * du)])
    x_rel = np.concatenate([[0.0], np.cumsum(0.5 * (dx_du[:-1] + dx_du[1:]) * du)])
    return ys, x_rel, t_rel, th


def solve_kinematic_g2(
    base_flow: LongitudinalFlow,
    y_min_m: float,
    y_max_m: float,
    y_a_m: float,
    y_b_m: float,
    boat_speed: float,
    *,
    n_samples: int = 601,
) -> NavigationResult:
    """Exact minimum-time kinematic trajectory for fixed interior endpoints A=(0, y_a), B=(0, y_b)
    inside accessible domain [y_min, y_max] with longitudinal current u(y) e_x.

    Evaluates:
      1. Direct crossing (monotonic y_a -> y_b)
      2. Low-bank boundary-assisted dwell at y* = argmin_{y in [y_min, y_max]} u(y)
         (single excursion to y_min or y_max, plus double-bank if both hit w_min)
      3. Interior-turning excursion (y_a -> y_lo -> y_b or y_a -> y_hi -> y_b)
    When y_a == y_min and y_b == y_max, delegates directly to `solve_optimal_longitudinal`.
    """
    L_dom = float(y_max_m - y_min_m)
    if L_dom <= 0.0:
        return make_failed_result(status=NavigationStatus.UNREACHABLE, metadata={"reason": "Empty domain."})

    # Fast exact delegation when endpoints sit on the accessible boundaries (G1)
    if abs(y_a_m - y_min_m) <= 1e-10 and abs(y_b_m - y_max_m) <= 1e-10:
        rflow = (
            base_flow
            if (y_min_m <= 1e-12 and abs(y_max_m - base_flow.river_width) <= 1e-12)
            else RestrictedLongitudinalFlow(base_flow, y_min=y_min_m, y_max=y_max_m)
        )
        res = solve_optimal_longitudinal(
            rflow, L_dom, boat_speed, n_samples=n_samples, include_junction_samples=True
        )
        if not res.success:
            return res
        # Shift coordinates back to physical river coordinates
        y_phys = np.asarray(res.y, dtype=np.float64) + y_min_m
        return NavigationResult(
            success=res.success,
            status=res.status,
            crossing_time=res.crossing_time,
            normalized_time=res.normalized_time,
            time=res.time,
            x=res.x,
            y=y_phys,
            heading=res.heading,
            current_velocity=res.current_velocity,
            ground_velocity=res.ground_velocity,
            path_length=res.path_length,
            endpoint_error=res.endpoint_error,
            multiplier=res.multiplier,
            optimality_gap=res.optimality_gap,
            metadata={**res.metadata, "y_min_m": y_min_m, "y_max_m": y_max_m},
        )

    # Probe accessible domain [y_min, y_max] for global minimum current
    y_probe = np.linspace(y_min_m, y_max_m, 4001, dtype=np.float64)
    w_probe = np.asarray(base_flow.velocity(y_probe), dtype=np.float64) / boat_speed
    idx_wmin = int(np.argmin(w_probe))
    w_min = float(w_probe[idx_wmin])
    y_wmin = float(y_probe[idx_wmin])
    w_max = float(np.max(w_probe))

    if w_min >= 1.0 - 1e-12:
        return make_failed_result(
            status=NavigationStatus.UNREACHABLE,
            crossing_time=math.inf,
            normalized_time=math.inf,
            metadata={
                "reason": f"w_min={w_min:.4f} >= 1 everywhere in [{y_min_m:.2f}, {y_max_m:.2f}]; cannot cancel drift.",
                "w_min": w_min,
                "w_max": w_max,
                "y_min_m": y_min_m,
                "y_max_m": y_max_m,
            },
        )

    y_lo_ab = min(y_a_m, y_b_m)
    y_hi_ab = max(y_a_m, y_b_m)
    w_ab_min = float(np.min(np.asarray(base_flow.velocity(np.linspace(y_lo_ab, y_hi_ab, 2001)), dtype=np.float64) / boat_speed))

    # Candidate helper assembling segments
    def _assemble(segs: list[tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]]) -> tuple[float, float, NDArray[np.float64], NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]:
        ys_all, xs_all, ts_all, th_all = [], [], [], []
        x_off, t_off = 0.0, 0.0
        for i, (ys, xr, tr, th) in enumerate(segs):
            sl = slice(None) if i == 0 else slice(1, None)
            ys_all.append(ys[sl])
            xs_all.append(x_off + xr[sl])
            ts_all.append(t_off + tr[sl])
            th_all.append(th[sl])
            x_off += float(xr[-1])
            t_off += float(tr[-1])
        return (
            x_off,
            t_off,
            np.concatenate(ts_all),
            np.concatenate(xs_all),
            np.concatenate(ys_all),
            np.concatenate(th_all),
        )

    best: dict[str, Any] | None = None

    def _consider(label: str, segs: list[tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]], extra: dict[str, Any]) -> None:
        nonlocal best
        x_end, t_end, ts, xs, ys, ths = _assemble(segs)
        if abs(x_end) > 1e-3:
            return
        if best is None or t_end < best["T"]:
            best = {"label": label, "T": t_end, "t": ts, "x": xs, "y": ys, "th": ths, "extra": extra}

    # --- Candidate 1: Direct interior crossing y_a -> y_b (only valid if w_ab_min < 1) ---
    if w_ab_min < 1.0 - 1e-12:
        px_hi_dir = 1.0 / (1.0 - w_ab_min) - 1e-11
        y_dir_grid = np.linspace(y_a_m, y_b_m, 1201, dtype=np.float64)
        w_dir = np.asarray(base_flow.velocity(y_dir_grid), dtype=np.float64) / boat_speed

        def _dx_direct(px: float) -> float:
            d = 1.0 + px * w_dir
            cth = np.clip(-px / d, -1.0, 1.0)
            sth = np.sqrt(np.maximum(0.0, 1.0 - cth * cth))
            return float(np.trapezoid((w_dir + cth) / np.maximum(sth, 1e-12), np.abs(y_dir_grid - y_a_m)))

        # Test endpoints: at px -> px_hi_dir (cos -> -1 at min current), dx goes negative if feasible
        px_lo_dir = -1.0 / (1.0 + max(w_probe)) + 1e-11
        if _dx_direct(px_lo_dir) >= 0.0 and _dx_direct(px_hi_dir) <= 0.0:
            px_star = float(brentq(_dx_direct, px_lo_dir, px_hi_dir, xtol=1e-11, rtol=1e-11))
            seg = _segment_with_sqrt_sub(base_flow, y_a_m, y_b_m, boat_speed, px_star, n_pts=1001)
            _consider("optimal_interior", [seg], {"px": px_star, "w_turn": 1.0 - 1.0 / px_star if px_star > 0 else math.nan})

    # --- Candidate 2: Boundary-assisted excursion visiting minimum current ---
    # Evaluate ALL tied near-minimum locations (e.g., both banks when u(0) == u(L) == 0 within fp eps)
    # so floating-point noise like u(L) = -6.6e-19 never forces a detour to the far bank.
    cand_y_mins: list[float] = [y_wmin]
    for y_edge in (y_min_m, y_max_m):
        w_edge = float(base_flow.velocity(y_edge)) / boat_speed
        if abs(w_edge - w_min) <= 1e-10 and all(abs(y_edge - ye) > 1e-3 for ye in cand_y_mins):
            cand_y_mins.append(y_edge)
    # Also prefer the nearest bank to y_a first if it is at the global minimum
    for y_turn_min in cand_y_mins:
        w_tm = max(float(base_flow.velocity(y_turn_min)) / boat_speed, w_min)
        if w_tm >= 1.0 - 1e-12:
            continue
        px_bnd = 1.0 / (1.0 - w_tm)
        if y_turn_min < y_a_m - 1e-9:
            s1 = _segment_with_sqrt_sub(base_flow, y_a_m, y_turn_min, boat_speed, px_bnd, singularity_at="end", n_pts=801)
            s2 = _segment_with_sqrt_sub(base_flow, y_turn_min, y_b_m, boat_speed, px_bnd, singularity_at="start", n_pts=1001)
        elif y_turn_min > y_b_m + 1e-9:
            s1 = _segment_with_sqrt_sub(base_flow, y_a_m, y_turn_min, boat_speed, px_bnd, singularity_at="end", n_pts=1001)
            s2 = _segment_with_sqrt_sub(base_flow, y_turn_min, y_b_m, boat_speed, px_bnd, singularity_at="start", n_pts=801)
        else:
            s1 = _segment_with_sqrt_sub(base_flow, y_a_m, y_turn_min, boat_speed, px_bnd, singularity_at="end", n_pts=801)
            s2 = _segment_with_sqrt_sub(base_flow, y_turn_min, y_b_m, boat_speed, px_bnd, singularity_at="start", n_pts=801)
        dx_no_dwell = float(s1[1][-1] + s2[1][-1])
        if dx_no_dwell >= -1e-6:
            v_up = boat_speed * (1.0 - w_tm)
            dwell_x = max(0.0, dx_no_dwell)
            dwell_t = dwell_x / v_up
            dwell_seg = (
                np.array([y_turn_min, y_turn_min], dtype=np.float64),
                np.array([0.0, -dwell_x], dtype=np.float64),
                np.array([0.0, dwell_t], dtype=np.float64),
                np.array([math.pi, math.pi], dtype=np.float64),
            )
            segs_b = [s1, dwell_seg, s2] if dwell_x > 1e-9 else [s1, s2]
            _consider(
                "optimal_boundary_assisted",
                segs_b,
                {"y_dwell_m": y_turn_min, "upstream_bank_distance_m": dwell_x, "upstream_bank_time_s": dwell_t, "w_min": w_tm, "px": px_bnd},
            )

    # --- Candidate 3: Interior turning excursion below y_a (if y_min < y_a) ---
    if y_min_m < y_a_m - 1e-9 and (best is None or best["label"] != "optimal_interior"):
        y_lo_grid = np.linspace(y_min_m, y_a_m, 2001, dtype=np.float64)
        w_lo_g = np.asarray(base_flow.velocity(y_lo_grid), dtype=np.float64) / boat_speed
        # Find monotone lower envelope from y_a down to y_min
        def _dx_excursion_low(y_t: float) -> float:
            wt = float(base_flow.velocity(y_t)) / boat_speed
            if wt >= 1.0 - 1e-12:
                return math.inf
            # Check no lower current lies in (y_t, y_b]
            chk = np.asarray(base_flow.velocity(np.linspace(y_t, max(y_a_m, y_b_m), 601)), dtype=np.float64) / boat_speed
            if np.min(chk) < wt - 1e-9:
                return math.nan
            px_t = 1.0 / (1.0 - wt)
            s1_ = _segment_with_sqrt_sub(base_flow, y_a_m, y_t, boat_speed, px_t, singularity_at="end", n_pts=401)
            s2_ = _segment_with_sqrt_sub(base_flow, y_t, y_b_m, boat_speed, px_t, singularity_at="start", n_pts=501)
            return float(s1_[1][-1] + s2_[1][-1])

        # Sample decreasing w_t values to bracket root dx == 0
        valid_pts = []
        w_cur_min = math.inf
        for yt, wt in zip(y_lo_grid[::-1], w_lo_g[::-1]):
            if wt < w_cur_min - 1e-6 and wt < 1.0 - 1e-6:
                w_cur_min = wt
                dxv = _dx_excursion_low(float(yt))
                if math.isfinite(dxv):
                    valid_pts.append((float(yt), dxv))
        for k in range(len(valid_pts) - 1):
            ya_k, dxa_k = valid_pts[k]
            yb_k, dxb_k = valid_pts[k + 1]
            if dxa_k * dxb_k <= 0.0:
                y_star = float(brentq(_dx_excursion_low, min(ya_k, yb_k), max(ya_k, yb_k), xtol=1e-7))
                wt_s = float(base_flow.velocity(y_star)) / boat_speed
                px_s = 1.0 / (1.0 - wt_s)
                s1 = _segment_with_sqrt_sub(base_flow, y_a_m, y_star, boat_speed, px_s, singularity_at="end", n_pts=801)
                s2 = _segment_with_sqrt_sub(base_flow, y_star, y_b_m, boat_speed, px_s, singularity_at="start", n_pts=1001)
                _consider("optimal_interior_excursion_low", [s1, s2], {"y_turn_m": y_star, "px": px_s, "w_turn": wt_s})
                break

    if best is None:
        return make_failed_result(
            status=NavigationStatus.UNREACHABLE,
            crossing_time=math.inf,
            normalized_time=math.inf,
            metadata={"reason": "No feasible kinematic G2 trajectory found.", "w_min": w_min, "y_min_m": y_min_m, "y_max_m": y_max_m},
        )

    # Resample uniformly in time for clean downstream seeding & storage
    t_raw = best["t"]
    _, uniq_idx = np.unique(t_raw, return_index=True)
    t_u = t_raw[uniq_idx]
    x_u = best["x"][uniq_idx]
    y_u = best["y"][uniq_idx]
    th_u = np.unwrap(best["th"][uniq_idx])

    T_opt = float(best["T"])
    t_out = np.linspace(0.0, T_opt, n_samples, dtype=np.float64)
    x_out = np.interp(t_out, t_u, x_u)
    y_out = np.interp(t_out, t_u, y_u)
    th_out = np.interp(t_out, t_u, th_u)
    u_out = np.asarray(base_flow.velocity(y_out), dtype=np.float64)
    vx_out = u_out + boat_speed * np.cos(th_out)
    vy_out = boat_speed * np.sin(th_out)
    gv = np.column_stack([vx_out, vy_out])

    status = (
        NavigationStatus.OPTIMAL_BOUNDARY_ASSISTED
        if best["label"] == "optimal_boundary_assisted"
        else NavigationStatus.OPTIMAL_REGULAR
    )
    cv = np.column_stack([u_out, np.zeros_like(u_out)])
    return NavigationResult(
        success=True,
        status=status,
        crossing_time=T_opt,
        normalized_time=T_opt * boat_speed / max(abs(y_b_m - y_a_m), 1e-12),
        time=t_out,
        x=x_out,
        y=y_out,
        heading=th_out,
        current_velocity=cv,
        ground_velocity=gv,
        path_length=compute_arc_length(x_out, y_out),
        endpoint_error=float(math.hypot(x_out[-1], y_out[-1] - y_b_m)),
        multiplier=float(best["extra"].get("px", math.nan)),
        metadata={
            "strategy": "optimal_longitudinal_g2",
            "branch": best["label"],
            "y_min_m": y_min_m,
            "y_max_m": y_max_m,
            "start": (0.0, y_a_m),
            "destination": (0.0, y_b_m),
            "w_min": w_min,
            "w_max": w_max,
            **best["extra"],
        },
    )


def evaluate_bathymetry_along_trajectory(
    bathymetry: BathymetryProfile,
    y_phys: NDArray[np.float64],
    draft_m: float,
    under_keel_clearance_m: float,
    enforce_draft: bool,
) -> dict[str, float]:
    """Check continuous water depth and under-keel clearance along physical y(t)."""
    h_vals = np.asarray(bathymetry.depth(y_phys), dtype=np.float64)
    ukc_vals = h_vals - float(draft_m)
    min_h = float(np.min(h_vals))
    min_ukc = float(np.min(ukc_vals))
    ukc_viol = max(0.0, float(under_keel_clearance_m) - min_ukc) if enforce_draft else 0.0
    return {
        "minimum_depth_m": min_h,
        "minimum_under_keel_clearance_m": min_ukc,
        "ukc_violation_m": ukc_viol,
    }


def solve_coupled_crossing(
    base_flow: LongitudinalFlow,
    bathymetry: BathymetryProfile,
    hull: HullParameters,
    *,
    physical_mass_kg: float,
    prescribed_clearance_m: float,
    under_keel_clearance_m: float = 0.15,
    enforce_draft: bool = True,
    variable_drag: bool = True,
    drag_alpha: float | None = None,
    added_mass_fraction: float | None = None,
    fixed_endpoints_m: tuple[float, float] | None = None,
    start_condition: StartCondition = "cruising_start",
    n_intervals: int = 140,
    maxiter: int = 500,
    ftol: float = 1e-9,
    n_samples: int = 501,
    allow_over_freeboard: bool = False,
) -> dict[str, Any]:
    """Solve one complete (kinematic + dynamic) crossing with explicit infeasibility checks."""
    L = float(base_flow.river_width)
    m = float(physical_mass_kg)
    hprops = hull.properties_dict(
        m,
        variable_drag=variable_drag,
        drag_alpha=drag_alpha,
        added_mass_fraction=added_mass_fraction,
    )
    draft_m = float(hprops["draft_m"])
    boat = hull.to_dynamic_boat_parameters(
        m,
        variable_drag=variable_drag,
        drag_alpha=drag_alpha,
        added_mass_fraction=added_mass_fraction,
    )

    out: dict[str, Any] = {
        **hprops,
        "bathymetry_name": bathymetry.name,
        "bank_slope": bathymetry.bank_slope_label,
        "prescribed_bank_clearance_m": float(prescribed_clearance_m),
        "under_keel_clearance_m": float(under_keel_clearance_m),
        "enforce_draft": bool(enforce_draft),
        "geometry_mode": "G2" if fixed_endpoints_m is not None else "G1",
        "start_condition": start_condition,
        "n_intervals": int(n_intervals),
    }

    if (not allow_over_freeboard) and (not bool(hprops["freeboard_feasible"])):
        out.update(
            {
                "solver_status": "infeasible_freeboard",
                "validation_status": "infeasible_hull_geometry",
                "effective_left_bank_clearance_m": math.nan,
                "effective_right_bank_clearance_m": math.nan,
                "navigable_width_m": math.nan,
                "start_y_m": math.nan,
                "destination_y_m": math.nan,
                "kinematic_time_s": math.nan,
                "dynamic_time_s": math.nan,
                "relative_time_gain_pct": math.nan,
            }
        )
        return out

    dom = compute_effective_domain(
        bathymetry,
        prescribed_clearance_m=prescribed_clearance_m,
        draft_m=draft_m,
        under_keel_clearance_m=under_keel_clearance_m,
        enforce_draft=enforce_draft,
        fixed_endpoints_m=fixed_endpoints_m,
    )
    out.update(
        {
            "effective_left_bank_clearance_m": dom.c_left_y0_m,
            "effective_right_bank_clearance_m": dom.c_right_yL_m,
            "navigable_width_m": dom.navigable_width_m,
            "required_depth_m": dom.required_depth_m,
        }
    )
    if not dom.feasible:
        out.update(
            {
                "start_y_m": fixed_endpoints_m[0] if fixed_endpoints_m else math.nan,
                "destination_y_m": fixed_endpoints_m[1] if fixed_endpoints_m else math.nan,
                "solver_status": dom.status,
                "validation_status": dom.status,
                "infeasibility_reason": dom.reason,
                "kinematic_time_s": math.nan,
                "dynamic_time_s": math.nan,
                "relative_time_gain_pct": math.nan,
            }
        )
        return out

    y_lo, y_hi = dom.y_min_m, dom.y_max_m
    L_dom = y_hi - y_lo
    y_a, y_b = (y_lo, y_hi) if fixed_endpoints_m is None else (float(fixed_endpoints_m[0]), float(fixed_endpoints_m[1]))
    out["start_y_m"] = y_a
    out["destination_y_m"] = y_b

    # Kinematic reference on exact same domain & endpoints
    kin = solve_kinematic_g2(
        base_flow, y_lo, y_hi, y_a, y_b, boat.terminal_speed_m_s, n_samples=max(601, n_samples)
    )
    if not kin.success:
        out.update(
            {
                "solver_status": "infeasible_dynamic_unreachable",
                "validation_status": "unreachable_current_exceeds_speed",
                "infeasibility_reason": str(kin.metadata.get("reason", "Current exceeds V_inf everywhere.")),
                "kinematic_time_s": math.nan,
                "dynamic_time_s": math.nan,
                "relative_time_gain_pct": math.nan,
            }
        )
        return out

    T_kin = float(kin.crossing_time)
    out["kinematic_time_s"] = T_kin
    out["kinematic_status"] = kin.status.value

    # Shift into local solver coordinates [0, L_dom]
    rflow = (
        base_flow
        if (y_lo <= 1e-12 and abs(y_hi - L) <= 1e-12)
        else RestrictedLongitudinalFlow(base_flow, y_min=y_lo, y_max=y_hi)
    )
    kin_local = NavigationResult(
        success=kin.success,
        status=kin.status,
        crossing_time=kin.crossing_time,
        normalized_time=kin.normalized_time,
        time=kin.time,
        x=kin.x,
        y=kin.y - y_lo,
        heading=kin.heading,
        current_velocity=kin.current_velocity,
        ground_velocity=kin.ground_velocity,
        path_length=kin.path_length,
        endpoint_error=kin.endpoint_error,
        multiplier=kin.multiplier,
        optimality_gap=kin.optimality_gap,
        metadata={**kin.metadata, "start": (0.0, y_a - y_lo), "destination": (0.0, y_b - y_lo)},
    )

    dyn = solve_dynamic_minimum_time(
        rflow,
        L_dom,
        boat,
        start=(0.0, y_a - y_lo),
        destination=(0.0, y_b - y_lo),
        start_condition=start_condition,
        kinematic_seed=kin_local,
        n_intervals=n_intervals,
        maxiter=maxiter,
        ftol=ftol,
        n_samples=n_samples,
    )

    if not dyn.get("success", False):
        out.update(
            {
                "solver_status": "numerical_failure",
                "validation_status": "numerical_failure",
                "infeasibility_reason": str(dyn.get("optimizer_termination_message", "")),
                "dynamic_time_s": math.nan,
                "relative_time_gain_pct": math.nan,
            }
        )
        return out

    T_dyn = float(dyn["crossing_time_s"])
    gain_pct = 100.0 * (1.0 - T_dyn / T_kin)
    t_arr = np.asarray(dyn["time_s"], dtype=np.float64)
    x_arr = np.asarray(dyn["x_m"], dtype=np.float64)
    y_phys = np.asarray(dyn["y_m"], dtype=np.float64) + y_lo
    vx_arr = np.asarray(dyn["vx_m_s"], dtype=np.float64)
    vy_arr = np.asarray(dyn["vy_m_s"], dtype=np.float64)
    vr_arr = np.asarray(dyn["relative_speed_m_s"], dtype=np.float64)
    th_arr = np.asarray(dyn["heading_rad"], dtype=np.float64)

    # Fine-grid bathymetry check (2001 points along trajectory)
    y_chk = np.interp(np.linspace(0.0, T_dyn, 2001), t_arr, y_phys)
    bchk = evaluate_bathymetry_along_trajectory(
        bathymetry, y_chk, draft_m, under_keel_clearance_m, enforce_draft
    )

    # Time spent in shallow near-bank regions (r <= 8 m)
    near_bank = (np.minimum(y_phys, L - y_phys) <= 8.0).astype(np.float64)
    t_shallow = float(np.trapezoid(near_bank, t_arr))

    opt_ok = bool(dyn.get("optimizer_success", False))
    ode_ok = bool(dyn.get("continuous_trajectory_feasible", False))
    ukc_ok = bool(bchk["ukc_violation_m"] <= 0.025)
    if opt_ok and ode_ok and ukc_ok:
        val_stat = "valid"
    elif ode_ok and ukc_ok:
        val_stat = "ode_valid_unflagged_opt"
    else:
        val_stat = "check_required"

    out.update(
        {
            "solver_status": str(dyn.get("solution_classification", "ok")),
            "validation_status": val_stat,
            "optimizer_success": opt_ok,
            "continuous_trajectory_feasible": ode_ok,
            "dynamic_time_s": T_dyn,
            "delta_time_s": T_dyn - T_kin,
            "relative_time_gain_pct": gain_pct,
            "path_length_m": float(dyn["path_length_m"]),
            "maximum_upstream_excursion_m": float(dyn["max_upstream_excursion_m"]),
            "minimum_dist_bank_y0_m": float(np.min(y_phys)),
            "minimum_dist_bank_yL_m": float(np.min(L - y_phys)),
            "time_in_shallow_bank_s": t_shallow,
            "mean_relative_speed_m_s": float(np.mean(vr_arr)),
            "max_relative_speed_m_s": float(np.max(vr_arr)),
            "final_vx_m_s": float(vx_arr[-1]),
            "final_vy_m_s": float(vy_arr[-1]),
            "final_ground_speed_m_s": float(math.hypot(vx_arr[-1], vy_arr[-1])),
            "continuous_ode_endpoint_error_m": float(dyn["continuous_ode_endpoint_error_m"]),
            "continuous_domain_violation_m": float(dyn["continuous_domain_violation_m"]),
            "max_collocation_defect_dimless": float(dyn["max_collocation_defect_dimless"]),
            "mesh_change_pct": float(dyn["mesh_crossing_time_change_pct"]),
            "selected_seed": str(dyn.get("selected_seed", "")),
            **bchk,
            "trajectory": {
                "time_s": t_arr,
                "x_m": x_arr,
                "y_m": y_phys,
                "vx_m_s": vx_arr,
                "vy_m_s": vy_arr,
                "heading_rad": th_arr,
                "relative_speed_m_s": vr_arr,
            },
            "kinematic_trajectory": {
                "time_s": np.asarray(kin.time, dtype=np.float64),
                "x_m": np.asarray(kin.x, dtype=np.float64),
                "y_m": np.asarray(kin.y, dtype=np.float64),
                "heading_rad": np.asarray(kin.heading, dtype=np.float64),
            },
        }
    )
    return out
