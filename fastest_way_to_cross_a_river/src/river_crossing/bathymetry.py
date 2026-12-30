"""Empirical and synthetic cross-sectional bathymetry and depth-clearance constraints.

Supports both:
  - EmpiricalCrossSectionBathymetry: piecewise-linear h(y) reconstructed from Phase 2B
    ADCP measurements (PY13, S2Bis), preserving left/right asymmetry and unmeasured-edge flags.
  - SyntheticBankBathymetry: idealized symmetric three-region profile parameterized by
    near-bank slope s, shallow shelf width b, transition width w, and main-channel depth H.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Protocol
import numpy as np
from numpy.typing import NDArray
from scipy.optimize import brentq

from .models import ArrayOrFloat, LongitudinalFlow


@dataclass(frozen=True)
class AccessibleInterval:
    """Connected transverse interval [y_min_m, y_max_m] where h(y) >= required_depth_m."""

    y_min_m: float
    y_max_m: float

    @property
    def width_m(self) -> float:
        return self.y_max_m - self.y_min_m


@dataclass(frozen=True)
class EffectiveDomainResult:
    """Accessible navigation domain combining prescribed clearance c_0 and bathymetry."""

    feasible: bool
    status: str
    c_left_y0_m: float
    c_right_yL_m: float
    y_min_m: float
    y_max_m: float
    navigable_width_m: float
    required_depth_m: float
    n_components_total: int
    reason: str = ""


class BathymetryProfile(Protocol):
    """Protocol for 1D cross-sectional depth profiles h(y) on y in [0, L]."""

    @property
    def name(self) -> str: ...

    @property
    def width_m(self) -> float: ...

    @property
    def bank_slope_label(self) -> float: ...

    @property
    def is_empirical(self) -> bool: ...

    def depth(self, y: ArrayOrFloat) -> ArrayOrFloat: ...

    def accessible_intervals(
        self, required_depth_m: float, n_grid: int = 4001
    ) -> list[AccessibleInterval]: ...


@dataclass(frozen=True)
class SyntheticBankBathymetry:
    """Symmetric three-region synthetic bathymetry h(r) with r = min(y, L - y).

      - 0 <= r <= b:       h(r) = s * r
      - b < r < b + w:     h(r) = s * b + (H - s * b) * (r - b) / w
      - r >= b + w:        h(r) = H
    """

    width_m: float
    bank_slope: float = 0.05
    shelf_width_m: float = 8.0
    transition_width_m: float = 4.0
    main_depth_m: float = 4.0

    def __post_init__(self) -> None:
        if self.width_m <= 0.0:
            raise ValueError("width_m must be positive.")
        if self.bank_slope <= 0.0:
            raise ValueError("bank_slope must be positive.")
        if self.shelf_width_m < 0.0 or self.transition_width_m <= 0.0:
            raise ValueError("Require shelf_width_m >= 0 and transition_width_m > 0.")
        if 2.0 * (self.shelf_width_m + self.transition_width_m) > self.width_m:
            raise ValueError("Synthetic bank and transition regions overlap at mid-channel.")
        if self.main_depth_m <= self.bank_slope * self.shelf_width_m:
            raise ValueError("main_depth_m must exceed s * shelf_width_m.")

    @property
    def name(self) -> str:
        return f"synthetic_s{self.bank_slope:g}_b{self.shelf_width_m:g}_w{self.transition_width_m:g}_H{self.main_depth_m:g}"

    @property
    def bank_slope_label(self) -> float:
        return self.bank_slope

    @property
    def is_empirical(self) -> bool:
        return False

    @property
    def shelf_edge_depth_m(self) -> float:
        return self.bank_slope * self.shelf_width_m

    def depth(self, y: ArrayOrFloat) -> ArrayOrFloat:
        y_arr = np.asarray(y, dtype=np.float64)
        r = np.minimum(np.clip(y_arr, 0.0, self.width_m), self.width_m - np.clip(y_arr, 0.0, self.width_m))
        h_b = self.shelf_edge_depth_m
        h = np.where(
            r <= self.shelf_width_m,
            self.bank_slope * r,
            np.where(
                r < self.shelf_width_m + self.transition_width_m,
                h_b + (self.main_depth_m - h_b) * (r - self.shelf_width_m) / self.transition_width_m,
                self.main_depth_m,
            ),
        )
        if np.ndim(y) == 0:
            return float(h)
        return np.asarray(h, dtype=np.float64)

    def invert_depth(self, required_depth_m: float) -> float:
        """Exact analytical bank clearance c_h such that h(r) >= required_depth_m for r >= c_h."""
        hr = float(required_depth_m)
        if hr <= 0.0:
            return 0.0
        if hr > self.main_depth_m + 1e-12:
            return math.inf
        h_b = self.shelf_edge_depth_m
        if hr <= h_b:
            return hr / self.bank_slope
        if hr >= self.main_depth_m:
            return self.shelf_width_m + self.transition_width_m
        return self.shelf_width_m + self.transition_width_m * (hr - h_b) / (self.main_depth_m - h_b)

    def accessible_intervals(
        self, required_depth_m: float, n_grid: int = 4001
    ) -> list[AccessibleInterval]:
        _ = n_grid  # Exact analytical inversion for piecewise-linear symmetric profile
        c_h = self.invert_depth(required_depth_m)
        if not math.isfinite(c_h) or 2.0 * c_h >= self.width_m:
            return []
        return [AccessibleInterval(y_min_m=c_h, y_max_m=self.width_m - c_h)]


class EmpiricalCrossSectionBathymetry:
    """Piecewise-linear empirical cross-sectional bathymetry h(y) from ADCP transects."""

    def __init__(
        self,
        y_m: NDArray[np.float64],
        depth_m: NDArray[np.float64],
        *,
        name: str = "empirical_PY13_S2Bis",
        measured_y_min_m: float | None = None,
        measured_y_max_m: float | None = None,
        depth_q25_m: NDArray[np.float64] | None = None,
        depth_q75_m: NDArray[np.float64] | None = None,
        n_transects: NDArray[np.int64] | None = None,
    ) -> None:
        y_arr = np.asarray(y_m, dtype=np.float64)
        h_arr = np.asarray(depth_m, dtype=np.float64)
        if y_arr.ndim != 1 or h_arr.ndim != 1 or y_arr.size != h_arr.size or y_arr.size < 2:
            raise ValueError("y_m and depth_m must be matching 1D arrays with at least 2 points.")
        if np.any(np.diff(y_arr) <= 0.0):
            raise ValueError("y_m must be strictly increasing.")
        if abs(float(y_arr[0])) > 1e-9:
            raise ValueError(f"y_m must start at 0, got {y_arr[0]}.")
        self._y = y_arr.copy()
        self._y[0] = 0.0
        self._h = h_arr.copy()
        self._width_m = float(self._y[-1])
        self._name = str(name)
        self.measured_y_min_m = float(self._y[1]) if measured_y_min_m is None else float(measured_y_min_m)
        self.measured_y_max_m = float(self._y[-2]) if measured_y_max_m is None else float(measured_y_max_m)
        self.depth_q25_m = None if depth_q25_m is None else np.asarray(depth_q25_m, dtype=np.float64)
        self.depth_q75_m = None if depth_q75_m is None else np.asarray(depth_q75_m, dtype=np.float64)
        self.n_transects = None if n_transects is None else np.asarray(n_transects, dtype=np.int64)

    @property
    def name(self) -> str:
        return self._name

    @property
    def width_m(self) -> float:
        return self._width_m

    @property
    def knots_y(self) -> NDArray[np.float64]:
        return self._y.copy()

    @property
    def knots_depth(self) -> NDArray[np.float64]:
        return self._h.copy()

    @property
    def right_edge_slope(self) -> float:
        """Linear slope across the near-bank ramp at y = 0."""
        dy = float(self._y[1] - self._y[0])
        return float((self._h[1] - self._h[0]) / dy) if dy > 0.0 else math.inf

    @property
    def left_edge_slope(self) -> float:
        """Linear slope across the near-bank ramp at y = L."""
        dy = float(self._y[-1] - self._y[-2])
        return float((self._h[-2] - self._h[-1]) / dy) if dy > 0.0 else math.inf

    @property
    def bank_slope_label(self) -> float:
        return math.nan

    @property
    def is_empirical(self) -> bool:
        return True

    def depth(self, y: ArrayOrFloat) -> ArrayOrFloat:
        yc = np.clip(np.asarray(y, dtype=np.float64), 0.0, self._width_m)
        val = np.interp(yc, self._y, self._h)
        if np.ndim(y) == 0:
            return float(val)
        return np.asarray(val, dtype=np.float64)

    def accessible_intervals(
        self, required_depth_m: float, n_grid: int = 4001
    ) -> list[AccessibleInterval]:
        """Exact piecewise-linear level-set intervals where h(y) >= required_depth_m."""
        _ = n_grid
        hr = float(required_depth_m)
        if hr <= 0.0:
            return [AccessibleInterval(0.0, self._width_m)]

        # Collect all exact segment crossings so interval endpoints are machine-precise
        y_k = self._y
        h_k = self._h
        pts: list[tuple[float, bool]] = []
        intervals: list[AccessibleInterval] = []
        in_seg = False
        cur_start = 0.0

        def _enter(yv: float) -> None:
            nonlocal in_seg, cur_start
            if not in_seg:
                in_seg = True
                cur_start = yv

        def _exit(yv: float) -> None:
            nonlocal in_seg
            if in_seg:
                if yv > cur_start + 1e-12:
                    intervals.append(AccessibleInterval(float(cur_start), float(yv)))
                in_seg = False

        if h_k[0] >= hr:
            _enter(float(y_k[0]))

        for i in range(y_k.size - 1):
            y0, y1 = float(y_k[i]), float(y_k[i + 1])
            h0, h1 = float(h_k[i]), float(h_k[i + 1])
            if h0 >= hr and h1 >= hr:
                _enter(y0)
            elif h0 < hr and h1 >= hr:
                yc = y0 + (y1 - y0) * (hr - h0) / (h1 - h0)
                _enter(yc)
            elif h0 >= hr and h1 < hr:
                yc = y0 + (y1 - y0) * (hr - h0) / (h1 - h0)
                _exit(yc)
            else:
                _exit(y0)

        if in_seg:
            _exit(float(y_k[-1]))

        _ = pts
        return intervals


def load_empirical_bathymetry_from_repo(
    repo: object,
    section_id: str = "PY13",
    stage_id: str = "S2Bis",
) -> EmpiricalCrossSectionBathymetry:
    """Build EmpiricalCrossSectionBathymetry directly from a Phase2BRepository."""
    bgeom = repo.bank_geometries[(section_id, stage_id)]  # type: ignore[attr-defined]
    L_riv = float(bgeom.wetted_width_m)
    bp = repo.bathymetry_profiles_df  # type: ignore[attr-defined]
    grp = bp[
        (bp["section_id"] == section_id)
        & (bp["session_id"] == stage_id)
        & np.isclose(bp["bin_width_m"], 1.0)
    ].sort_values("bin_idx")

    centers = grp["y_center_m"].to_numpy(dtype=np.float64)
    n_contrib = grp["n_transects"].to_numpy(dtype=np.int64)
    h_mean = grp["depth_measured_mean_m"].to_numpy(dtype=np.float64)
    h_q25 = grp["depth_q25_m"].to_numpy(dtype=np.float64)
    h_q75 = grp["depth_q75_m"].to_numpy(dtype=np.float64)

    obs_idx = np.where((n_contrib >= 2) & np.isfinite(h_mean))[0]
    if obs_idx.size == 0:
        obs_idx = np.where((n_contrib >= 1) & np.isfinite(h_mean))[0]

    h_first = float(h_mean[obs_idx[0]])
    h_last = float(h_mean[obs_idx[-1]])
    h_bank_r = 0.0 if bgeom.right_edge_method != "Vertical" else h_first
    h_bank_l = 0.0 if bgeom.left_edge_method != "Vertical" else h_last

    y_knots = np.concatenate([[0.0], centers[obs_idx], [L_riv]])
    h_knots = np.concatenate([[h_bank_r], h_mean[obs_idx], [h_bank_l]])
    q25_knots = np.concatenate([[h_bank_r], h_q25[obs_idx], [h_bank_l]])
    q75_knots = np.concatenate([[h_bank_r], h_q75[obs_idx], [h_bank_l]])
    n_knots = np.concatenate([[0], n_contrib[obs_idx], [0]])

    y_u, u_idx = np.unique(y_knots, return_index=True)
    return EmpiricalCrossSectionBathymetry(
        y_u,
        h_knots[u_idx],
        name=f"empirical_{section_id}_{stage_id}",
        measured_y_min_m=float(bgeom.measured_y_min_m),
        measured_y_max_m=float(bgeom.measured_y_max_m),
        depth_q25_m=q25_knots[u_idx],
        depth_q75_m=q75_knots[u_idx],
        n_transects=n_knots[u_idx],
    )


def solve_synthetic_depth_for_discharge(
    flow: LongitudinalFlow,
    *,
    bank_slope: float,
    shelf_width_m: float,
    transition_width_m: float,
    target_discharge_m3_s: float,
    n_quad: int = 2001,
) -> float:
    """Solve for main-channel depth H so int_0^L u(y) h(y) dy == target_discharge_m3_s."""
    L = float(flow.river_width)
    ys = np.linspace(0.0, L, n_quad, dtype=np.float64)
    us = np.asarray(flow.velocity(ys), dtype=np.float64)
    h_lo = bank_slope * shelf_width_m + 0.05

    def _res(H_val: float) -> float:
        bath = SyntheticBankBathymetry(
            width_m=L,
            bank_slope=bank_slope,
            shelf_width_m=shelf_width_m,
            transition_width_m=transition_width_m,
            main_depth_m=H_val,
        )
        return float(np.trapezoid(us * np.asarray(bath.depth(ys), dtype=np.float64), ys) - target_discharge_m3_s)

    return float(brentq(_res, h_lo, 25.0, xtol=1e-9))


def compute_effective_domain(
    bathymetry: BathymetryProfile,
    *,
    prescribed_clearance_m: float,
    draft_m: float,
    under_keel_clearance_m: float,
    enforce_draft: bool,
    fixed_endpoints_m: tuple[float, float] | None = None,
) -> EffectiveDomainResult:
    """Intersect prescribed clearance [c_0, L - c_0] with depth constraint h(y) >= D + c_min.

    For fixed_endpoints_m = (y_A, y_B) (geometry mode G2), verifies that both endpoints lie
    inside the *same* connected accessible interval; never relocates endpoints silently.
    """
    L = float(bathymetry.width_m)
    c0 = float(prescribed_clearance_m)
    if c0 < 0.0 or 2.0 * c0 >= L:
        return EffectiveDomainResult(
            feasible=False,
            status="infeasible_prescribed_clearance",
            c_left_y0_m=c0,
            c_right_yL_m=c0,
            y_min_m=c0,
            y_max_m=L - c0,
            navigable_width_m=max(0.0, L - 2.0 * c0),
            required_depth_m=float(draft_m + under_keel_clearance_m) if enforce_draft else 0.0,
            n_components_total=0,
            reason=f"Invalid prescribed clearance c0={c0} m for width L={L:.2f} m.",
        )

    req_depth = float(draft_m + under_keel_clearance_m) if enforce_draft else 0.0
    if not enforce_draft:
        y_lo, y_hi = c0, L - c0
        n_comp = 1
    else:
        raw_comps = bathymetry.accessible_intervals(req_depth)
        if not raw_comps:
            return EffectiveDomainResult(
                feasible=False,
                status="infeasible_no_accessible_water",
                c_left_y0_m=math.inf,
                c_right_yL_m=math.inf,
                y_min_m=math.nan,
                y_max_m=math.nan,
                navigable_width_m=0.0,
                required_depth_m=req_depth,
                n_components_total=0,
                reason=f"No river position satisfies h(y) >= {req_depth:.3f} m.",
            )
        clipped: list[AccessibleInterval] = []
        for ic in raw_comps:
            lo = max(c0, ic.y_min_m)
            hi = min(L - c0, ic.y_max_m)
            if hi > lo + 1e-9:
                clipped.append(AccessibleInterval(lo, hi))
        n_comp = len(clipped)
        if not clipped:
            return EffectiveDomainResult(
                feasible=False,
                status="infeasible_no_accessible_water",
                c_left_y0_m=math.inf,
                c_right_yL_m=math.inf,
                y_min_m=math.nan,
                y_max_m=math.nan,
                navigable_width_m=0.0,
                required_depth_m=req_depth,
                n_components_total=0,
                reason=f"No position inside [{c0:.2f}, {L - c0:.2f}] satisfies h(y) >= {req_depth:.3f} m.",
            )

        if fixed_endpoints_m is None:
            # Select widest connected interval; flag if disconnected
            best = max(clipped, key=lambda iv: iv.width_m)
            y_lo, y_hi = best.y_min_m, best.y_max_m
        else:
            y_a, y_b = float(fixed_endpoints_m[0]), float(fixed_endpoints_m[1])
            tol = 1e-9
            comp_a = next((iv for iv in clipped if iv.y_min_m - tol <= y_a <= iv.y_max_m + tol), None)
            comp_b = next((iv for iv in clipped if iv.y_min_m - tol <= y_b <= iv.y_max_m + tol), None)
            if comp_a is None or comp_b is None:
                which = "both" if (comp_a is None and comp_b is None) else ("start" if comp_a is None else "destination")
                return EffectiveDomainResult(
                    feasible=False,
                    status="infeasible_endpoint_depth",
                    c_left_y0_m=clipped[0].y_min_m,
                    c_right_yL_m=L - clipped[-1].y_max_m,
                    y_min_m=math.nan,
                    y_max_m=math.nan,
                    navigable_width_m=0.0,
                    required_depth_m=req_depth,
                    n_components_total=n_comp,
                    reason=f"Fixed {which} endpoint inaccessible at h_req={req_depth:.3f} m.",
                )
            if comp_a != comp_b:
                return EffectiveDomainResult(
                    feasible=False,
                    status="infeasible_disconnected_domain",
                    c_left_y0_m=comp_a.y_min_m,
                    c_right_yL_m=L - comp_b.y_max_m,
                    y_min_m=math.nan,
                    y_max_m=math.nan,
                    navigable_width_m=0.0,
                    required_depth_m=req_depth,
                    n_components_total=n_comp,
                    reason="Fixed endpoints belong to disconnected accessible depth intervals.",
                )
            y_lo, y_hi = comp_a.y_min_m, comp_a.y_max_m

    if fixed_endpoints_m is not None:
        y_a, y_b = float(fixed_endpoints_m[0]), float(fixed_endpoints_m[1])
        tol = 1e-9
        if not (y_lo - tol <= y_a <= y_hi + tol and y_lo - tol <= y_b <= y_hi + tol):
            return EffectiveDomainResult(
                feasible=False,
                status="infeasible_endpoint_depth",
                c_left_y0_m=y_lo,
                c_right_yL_m=L - y_hi,
                y_min_m=y_lo,
                y_max_m=y_hi,
                navigable_width_m=y_hi - y_lo,
                required_depth_m=req_depth,
                n_components_total=n_comp,
                reason="Fixed endpoints lie outside prescribed clearance domain.",
            )

    return EffectiveDomainResult(
        feasible=True,
        status="accessible",
        c_left_y0_m=y_lo,
        c_right_yL_m=L - y_hi,
        y_min_m=y_lo,
        y_max_m=y_hi,
        navigable_width_m=y_hi - y_lo,
        required_depth_m=req_depth,
        n_components_total=n_comp,
    )

