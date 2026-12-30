"""Idealized rectangular cargo-hull geometry, Archimedes draft, and drag scaling.

All parameters define an illustrative sensitivity model rather than a validated
naval architecture design or calibrated hydrodynamic resistance curve.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
import math
from typing import Any

from .solvers.dynamic_boat import DynamicBoatParameters


@dataclass(frozen=True)
class HullParameters:
    """Flat-bottomed, vertical-sided rectangular hull parameters."""

    length_m: float = 3.0
    beam_m: float = 1.0
    hull_depth_m: float = 0.55
    empty_mass_kg: float = 100.0
    min_freeboard_m: float = 0.15
    water_density_kg_m3: float = 1000.0
    ref_mass_kg: float = 100.0
    ref_drag_coeff_kg_m: float = 10.0
    propulsion_force_n: float = 22.5
    drag_alpha: float = 0.25
    added_mass_fraction: float = 0.0

    def __post_init__(self) -> None:
        if self.length_m <= 0.0 or self.beam_m <= 0.0 or self.hull_depth_m <= 0.0:
            raise ValueError("Hull dimensions length_m, beam_m, hull_depth_m must be positive.")
        if self.min_freeboard_m < 0.0 or self.min_freeboard_m >= self.hull_depth_m:
            raise ValueError("min_freeboard_m must satisfy 0 <= min_freeboard_m < hull_depth_m.")
        if self.water_density_kg_m3 <= 0.0:
            raise ValueError("water_density_kg_m3 must be positive.")
        if self.ref_mass_kg <= 0.0 or self.ref_drag_coeff_kg_m <= 0.0 or self.propulsion_force_n <= 0.0:
            raise ValueError("Reference mass, drag coefficient, and propulsion force must be positive.")
        if not (0.0 <= self.drag_alpha <= 1.0):
            raise ValueError(f"drag_alpha must lie in [0, 1], got {self.drag_alpha}.")
        if self.added_mass_fraction < 0.0:
            raise ValueError(f"added_mass_fraction must be >= 0, got {self.added_mass_fraction}.")

    @property
    def waterplane_area_m2(self) -> float:
        """Horizontal waterplane area A_w = L_h * B_h [m^2]."""
        return self.length_m * self.beam_m

    @property
    def max_draft_m(self) -> float:
        """Maximum admissible draft under the freeboard constraint [m]."""
        return self.hull_depth_m - self.min_freeboard_m

    @property
    def max_admissible_mass_kg(self) -> float:
        """Geometric upper mass limit m_max = rho * A_w * (H_h - f_min) [kg]."""
        return self.water_density_kg_m3 * self.waterplane_area_m2 * self.max_draft_m

    @property
    def ref_steady_speed_m_s(self) -> float:
        """Reference still-water speed V_0 = sqrt(F_p / k_{d,0}) [m/s]."""
        return math.sqrt(self.propulsion_force_n / self.ref_drag_coeff_kg_m)

    def with_waterplane_area(self, area_m2: float) -> HullParameters:
        """Return a copy keeping length_m fixed and adjusting beam_m = area_m2 / length_m."""
        if area_m2 <= 0.0:
            raise ValueError(f"area_m2 must be positive, got {area_m2}.")
        return replace(self, beam_m=float(area_m2) / self.length_m)

    def with_drag_alpha(self, alpha: float) -> HullParameters:
        """Return a copy with modified frontal-area drag weighting alpha."""
        return replace(self, drag_alpha=float(alpha))

    def with_added_mass_fraction(self, lam: float) -> HullParameters:
        """Return a copy with m_eff = (1 + lam) * m."""
        return replace(self, added_mass_fraction=float(lam))

    def draft_m(self, physical_mass_kg: float) -> float:
        """Archimedes draft D(m) = m / (rho * A_w) [m]."""
        m = float(physical_mass_kg)
        if m <= 0.0:
            raise ValueError(f"physical_mass_kg must be positive, got {m}.")
        return m / (self.water_density_kg_m3 * self.waterplane_area_m2)

    def displaced_volume_m3(self, physical_mass_kg: float) -> float:
        """Submerged volume V_sub = A_w * D(m) [m^3]."""
        return self.waterplane_area_m2 * self.draft_m(physical_mass_kg)

    def displaced_mass_kg(self, physical_mass_kg: float) -> float:
        """Mass of displaced freshwater rho * V_sub [kg] (equals physical_mass_kg)."""
        return self.water_density_kg_m3 * self.displaced_volume_m3(physical_mass_kg)

    def freeboard_m(self, physical_mass_kg: float) -> float:
        """Freeboard f(m) = H_h - D(m) [m]."""
        return self.hull_depth_m - self.draft_m(physical_mass_kg)

    def is_freeboard_feasible(self, physical_mass_kg: float, tol_m: float = 1e-12) -> bool:
        """Check whether freeboard f(m) >= f_min (equivalently m <= m_max)."""
        return self.freeboard_m(physical_mass_kg) >= self.min_freeboard_m - tol_m

    def wetted_area_m2(self, physical_mass_kg: float) -> float:
        """Wetted surface area S_w(m) = L_h * B_h + 2 * (L_h + B_h) * D(m) [m^2]."""
        d = self.draft_m(physical_mass_kg)
        return self.length_m * self.beam_m + 2.0 * (self.length_m + self.beam_m) * d

    def frontal_area_m2(self, physical_mass_kg: float) -> float:
        """Submerged frontal cross-sectional area A_f(m) = B_h * D(m) [m^2]."""
        return self.beam_m * self.draft_m(physical_mass_kg)

    def drag_coefficient_kg_m(
        self,
        physical_mass_kg: float,
        *,
        variable_drag: bool = True,
        drag_alpha: float | None = None,
    ) -> float:
        """Phenomenological drag coefficient k_d(m) [kg/m].

        Normalized so that k_d(ref_mass_kg) == ref_drag_coeff_kg_m for any alpha.
        """
        if not variable_drag:
            return self.ref_drag_coeff_kg_m
        a = self.drag_alpha if drag_alpha is None else float(drag_alpha)
        if not (0.0 <= a <= 1.0):
            raise ValueError(f"drag_alpha must lie in [0, 1], got {a}.")
        sw_ratio = self.wetted_area_m2(physical_mass_kg) / self.wetted_area_m2(self.ref_mass_kg)
        af_ratio = self.frontal_area_m2(physical_mass_kg) / self.frontal_area_m2(self.ref_mass_kg)
        return self.ref_drag_coeff_kg_m * ((1.0 - a) * sw_ratio + a * af_ratio)

    def steady_speed_m_s(
        self,
        physical_mass_kg: float,
        *,
        variable_drag: bool = True,
        drag_alpha: float | None = None,
    ) -> float:
        """Steady still-water speed V_inf(m) = sqrt(F_p / k_d(m)) [m/s]."""
        kd = self.drag_coefficient_kg_m(
            physical_mass_kg, variable_drag=variable_drag, drag_alpha=drag_alpha
        )
        return math.sqrt(self.propulsion_force_n / kd)

    def effective_mass_kg(
        self,
        physical_mass_kg: float,
        *,
        added_mass_fraction: float | None = None,
    ) -> float:
        """Effective inertial mass m_eff = (1 + lambda) * m [kg]."""
        lam = self.added_mass_fraction if added_mass_fraction is None else float(added_mass_fraction)
        if lam < 0.0:
            raise ValueError(f"added_mass_fraction must be >= 0, got {lam}.")
        return (1.0 + lam) * float(physical_mass_kg)

    def cargo_mass_kg(self, physical_mass_kg: float) -> float:
        """Cargo mass m_cargo = m - m_empty [kg]."""
        return float(physical_mass_kg) - self.empty_mass_kg

    def to_dynamic_boat_parameters(
        self,
        physical_mass_kg: float,
        *,
        variable_drag: bool = True,
        drag_alpha: float | None = None,
        added_mass_fraction: float | None = None,
    ) -> DynamicBoatParameters:
        """Convert hull state into DynamicBoatParameters for the existing solver."""
        m_eff = self.effective_mass_kg(physical_mass_kg, added_mass_fraction=added_mass_fraction)
        kd = self.drag_coefficient_kg_m(
            physical_mass_kg, variable_drag=variable_drag, drag_alpha=drag_alpha
        )
        v_inf = math.sqrt(self.propulsion_force_n / kd)
        return DynamicBoatParameters(
            effective_mass_kg=m_eff,
            drag_coeff_kg_m=kd,
            terminal_speed_m_s=v_inf,
        )

    def properties_dict(
        self,
        physical_mass_kg: float,
        *,
        variable_drag: bool = True,
        drag_alpha: float | None = None,
        added_mass_fraction: float | None = None,
    ) -> dict[str, Any]:
        """Return a flat dictionary of hull hydrostatics and drag properties."""
        a = self.drag_alpha if drag_alpha is None else float(drag_alpha)
        lam = self.added_mass_fraction if added_mass_fraction is None else float(added_mass_fraction)
        m = float(physical_mass_kg)
        boat = self.to_dynamic_boat_parameters(
            m, variable_drag=variable_drag, drag_alpha=a, added_mass_fraction=lam
        )
        d = self.draft_m(m)
        return {
            "physical_mass_kg": m,
            "effective_mass_kg": boat.effective_mass_kg,
            "cargo_mass_kg": self.cargo_mass_kg(m),
            "added_mass_fraction": lam,
            "hull_length_m": self.length_m,
            "hull_beam_m": self.beam_m,
            "waterplane_area_m2": self.waterplane_area_m2,
            "hull_depth_m": self.hull_depth_m,
            "min_freeboard_m": self.min_freeboard_m,
            "max_admissible_mass_kg": self.max_admissible_mass_kg,
            "freeboard_feasible": self.is_freeboard_feasible(m),
            "draft_m": d,
            "freeboard_m": self.freeboard_m(m),
            "displaced_volume_m3": self.displaced_volume_m3(m),
            "displaced_mass_kg": self.displaced_mass_kg(m),
            "wetted_area_m2": self.wetted_area_m2(m),
            "frontal_area_m2": self.frontal_area_m2(m),
            "drag_alpha": a,
            "variable_drag": bool(variable_drag),
            "drag_coefficient_kg_m": boat.drag_coeff_kg_m,
            "propulsion_force_n": self.propulsion_force_n,
            "steady_speed_m_s": boat.terminal_speed_m_s,
            "response_time_s": boat.response_time_s,
        }

