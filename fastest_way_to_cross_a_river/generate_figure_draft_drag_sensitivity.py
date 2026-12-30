#!/usr/bin/env python3
"""Generate publication PNG figures for the boat mass, draft, and drag sensitivity experiment.

Follows the exact river-crossing article palette, rounded card layout, circular accent
panel badges, typography hierarchy, and overlap auditing (`audit_texts`) from
`generate_figure_p4_predicted_travel_times.py` and `generate_figure_mass_minima_refinement.py`.

Outputs (PNG only, 2400 px wide @ 300 dpi) under:
  outputs/phase3/dynamic_draft_drag_sensitivity/figures/
    - fig01_physical_dependence.png
    - fig02_optimal_crossing_times_g1.png
    - fig02b_optimal_crossing_times_g2.png
    - fig03_optimal_trajectories.png
    - fig04_sensitivity_analysis.png
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))
if str(BASE_DIR / "src") not in sys.path:
    sys.path.insert(0, str(BASE_DIR / "src"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
from matplotlib import patches
from matplotlib import patheffects as pe
import numpy as np
import pandas as pd

from generate_figure_p4_predicted_travel_times import (
    BG_WHITE,
    CARD_BORDER,
    CARD_HALO,
    GRID_COLOR,
    LOG_W,
    MUTED_SLATE,
    NAVY,
    SLATE,
    audit_texts,
    draw_panel_card,
    fs,
    lw,
    style_axes,
)
from river_crossing.bathymetry import SyntheticBankBathymetry, load_empirical_bathymetry_from_repo
from river_crossing.hull import HullParameters
from river_crossing.phase3.config import Phase3Config
from river_crossing.phase3.empirical_inputs import Phase2BRepository

DATA_DIR = BASE_DIR / "outputs" / "phase3" / "dynamic_draft_drag_sensitivity"
FIG_DIR = DATA_DIR / "figures"

FIG_W = 8.0
FS = FIG_W / LOG_W  # 0.80 -> 2400 px wide @ 300 dpi

# Consistent article accent palette
BLUE = "#2563EB"
TEAL = "#0D9488"
ORANGE = "#EA580C"
PURPLE = "#9060B4"
RED = "#DC2626"
DARK_SLATE = "#475569"

CONFIG_STYLES = {
    "E0": {"label": "E0: Inertia only", "color": DARK_SLATE, "ls": (0, (4.5, 2.2)), "marker": "D", "ms": 4.2, "lw": 2.0},
    "E1": {"label": "E1: + Draft", "color": TEAL, "ls": (0, (6.0, 2.0, 1.4, 2.0)), "marker": "^", "ms": 4.9, "lw": 2.15},
    "E2": {"label": "E2: + Drag", "color": BLUE, "ls": (0, (5.5, 2.5)), "marker": "s", "ms": 4.4, "lw": 2.15},
    "E3": {"label": "E3: + Draft & drag", "color": ORANGE, "ls": "-", "marker": "o", "ms": 4.9, "lw": 2.35},
}

WATER_CMAP = mcolors.LinearSegmentedColormap.from_list(
    "rhone_light_med_blue",
    ["#F2F8FD", "#D8EBF9", "#AED4EF", "#7AB4DF", "#4A90C7"],
)
LAND_COLOR = "#EAE7DC"
INACCESSIBLE_COLOR = "#E2DCD0"


def _setup_rc() -> None:
    matplotlib.rcParams.update(
        {
            "text.usetex": False,
            "mathtext.fontset": "dejavusans",
            "font.family": "sans-serif",
            "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        }
    )


def _save(fig: plt.Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=300, facecolor=BG_WHITE)
    w_px = round(fig.get_figwidth() * 300)
    h_px = round(fig.get_figheight() * 300)
    plt.close(fig)
    print(f"[SAVED] {path} ({w_px}x{h_px} px @ 300 dpi)")


def _make_2x2_shell(title: str, subtitle: str, log_h: float = 9.15, leg_h: float = 0.60):
    _setup_rc()
    fig = plt.figure(figsize=(FIG_W, log_h * FS), dpi=300, facecolor=BG_WHITE)
    ax_bg = fig.add_axes([0.0, 0.0, 1.0, 1.0], zorder=0)
    ax_bg.set_xlim(0.0, LOG_W)
    ax_bg.set_ylim(0.0, log_h)
    ax_bg.axis("off")
    checked = []
    t_main = ax_bg.text(5.0, log_h - 0.34, title, fontsize=fs(17.6), fontweight="bold", color=NAVY, ha="center", va="center")
    t_sub = ax_bg.text(5.0, log_h - 0.70, subtitle, fontsize=fs(11.8), style="italic", color=MUTED_SLATE, ha="center", va="center")
    checked.extend([("Main_t", t_main, 0.1, 9.9, log_h - 0.56, log_h), ("Main_s", t_sub, 0.1, 9.9, log_h - 0.90, log_h - 0.48)])

    mx, gx, gy = 0.16, 0.18, 0.18
    cw = (LOG_W - 2 * mx - gx) / 2.0
    leg_y = 0.16
    grid_y0 = leg_y + leg_h + 0.16 if leg_h > 0 else 0.18
    ch = (log_h - 0.96 - grid_y0 - gy) / 2.0
    positions = [
        (mx, grid_y0 + ch + gy),
        (mx + cw + gx, grid_y0 + ch + gy),
        (mx, grid_y0),
        (mx + cw + gx, grid_y0),
    ]
    return fig, ax_bg, checked, positions, cw, ch, mx, leg_y, leg_h


def build_fig01_physical_dependence(emp_bath, L: float) -> None:
    hull = HullParameters()
    ms = np.linspace(100.0, 1200.0, 221)
    fig, ax_bg, checked, positions, cw, ch, mx, leg_y, leg_h = _make_2x2_shell(
        "Physical Dependence on Total Boat Mass",
        r"Illustrative hull ($L_h$ = 3 m, $H_h$ = 0.55 m, $f_{\min}$ = 0.15 m, $F_p$ = 22.5 N, $k_{d,0}$ = 10 kg/m)",
        log_h=9.10,
        leg_h=0.0,
    )
    hbar_h, badge_r = 0.64, 0.128
    specs = [
        ("A", "Boat draft", r"Archimedes: $D = m / (\rho A_w)$", BLUE, "#EFF6FF", "#BFDBFE"),
        ("B", "Effective bank clearance", r"$c_{\min}$ = 0.15 m (synthetic vs. PY13)", TEAL, "#EDF7F6", "#A3D9D3"),
        ("C", "Drag coefficient", r"$k_d(m)$ relative to 100 kg", ORANGE, "#FFF7ED", "#F5C6A5"),
        ("D", "Steady still-water speed", r"$V_\infty = \sqrt{F_p / k_d(m)}$", PURPLE, "#F5F0FA", "#D2BBE6"),
    ]
    axes = []
    for (cx, cy), (lt, tt_s, sub_s, ac, tint, brd) in zip(positions, specs):
        tt, ts = draw_panel_card(ax_bg, cx, cy, cw, ch, hbar_h, badge_r, lt, tt_s, sub_s, ac, tint, brd)
        tt.set_fontsize(fs(12.6))
        ts.set_fontsize(fs(10.0))
        ts.set_position((ts.get_position()[0], ts.get_position()[1] + 0.03))
        checked.extend([(f"{lt}_t", tt, cx, cx + cw, cy + ch - hbar_h, cy + ch), (f"{lt}_s", ts, cx, cx + cw, cy + ch - hbar_h, cy + ch)])
        ax_x, ax_y = cx + 0.88, cy + 0.56
        ax_w, ax_h = cw - 1.06, ch - hbar_h - 0.78
        ax = fig.add_axes([ax_x / LOG_W, ax_y / 9.10, ax_w / LOG_W, ax_h / 9.10], zorder=3)
        style_axes(ax)
        ax.grid(True, linestyle=":", color=GRID_COLOR, linewidth=lw(0.95), zorder=0)
        ax.set_xlim(80.0, 1240.0)
        ax.set_xticks([100, 400, 800, 1200])
        ax.tick_params(axis="both", labelsize=fs(10.4), colors=SLATE, pad=3.0 * FS)
        xl = ax.set_xlabel("Total boat mass m (kg)", fontsize=fs(10.8), fontweight="bold", color=NAVY, labelpad=3.0 * FS)
        checked.append((f"{lt}_xl", xl, cx, cx + cw, cy, ax_y))
        axes.append((ax, ax_x, ax_y, ax_w, ax_h, cx, cy))

    # Panel A: Draft vs mass for A_w = 2, 3, 4 m^2
    ax, ax_x, ax_y, ax_w, ax_h, cx, cy = axes[0]
    for aw, col, ls_v, lbl in [(2.0, ORANGE, (0, (5, 2)), r"$A_w$ = 2 m²"), (3.0, BLUE, "-", r"$A_w$ = 3 m² (nom.)"), (4.0, TEAL, (0, (2, 2)), r"$A_w$ = 4 m²")]:
        h_aw = hull.with_waterplane_area(aw)
        ds = np.array([h_aw.draft_m(m) for m in ms])
        ax.plot(ms, ds, color=col, ls=ls_v, lw=lw(2.2), label=lbl)
    ax.axhline(0.40, color=RED, ls="--", lw=lw(1.3), zorder=2)
    ax.axhspan(0.40, 0.66, color="#FEE2E2", alpha=0.55, zorder=0)
    ax.text(120, 0.425, r"Max draft ($f_{\min}$ = 0.15 m)", fontsize=fs(9.1), fontweight="bold", color="#B91C1C", ha="left", va="bottom", path_effects=CARD_HALO)
    ax.set_ylim(0.0, 0.65)
    ax.legend(loc="lower right", frameon=True, facecolor=BG_WHITE, edgecolor=CARD_BORDER, fontsize=fs(8.8), handlelength=2.1)
    yl = ax.set_ylabel("Draft D (m)", fontsize=fs(10.8), fontweight="bold", color=NAVY, labelpad=3.2 * FS)
    checked.append(("A_yl", yl, cx, ax_x, cy, ax_y + ax_h + 0.08))

    # Panel B: Effective bank clearance c_h(m) for slopes + empirical PY13
    ax, ax_x, ax_y, ax_w, ax_h, cx, cy = axes[1]
    for s_v, col, ls_v, lbl in [(0.025, RED, (0, (5, 2)), "s = 2.5%"), (0.05, ORANGE, "-", "s = 5% (nom.)"), (0.10, BLUE, (0, (6, 2, 1.4, 2)), "s = 10%"), (0.20, TEAL, (0, (2, 2)), "s = 20%")]:
        b_s = SyntheticBankBathymetry(width_m=L, bank_slope=s_v, shelf_width_m=8.0, transition_width_m=4.0, main_depth_m=4.0)
        chs = np.array([b_s.invert_depth(hull.draft_m(m) + 0.15) for m in ms])
        ax.plot(ms, chs, color=col, ls=ls_v, lw=lw(2.1), label=lbl)
    # Empirical PY13 S2Bis right bank (shallower edge; extrapolated inside 0.50 m gap)
    ch_emp = np.array([emp_bath.accessible_intervals(hull.draft_m(m) + 0.15)[0].y_min_m for m in ms])
    ax.plot(ms, ch_emp, color=NAVY, ls="-", lw=lw(2.3), label="PY13 recon. (extrap. < 0.5 m)")
    ax.axhline(8.0, color=DARK_SLATE, ls=":", lw=lw(1.1), zorder=1)
    ax.set_ylim(-0.2, 9.6)
    ax.legend(loc="center left", bbox_to_anchor=(0.02, 0.65), frameon=True, facecolor=BG_WHITE, edgecolor=CARD_BORDER, fontsize=fs(8.1), handlelength=1.9, ncol=1)
    yl = ax.set_ylabel(r"Bank clearance $c_h$ (m)", fontsize=fs(10.8), fontweight="bold", color=NAVY, labelpad=3.2 * FS)
    checked.append(("B_yl", yl, cx, ax_x, cy, ax_y + ax_h + 0.08))

    # Panel C: Drag coefficient k_d(m)
    ax, ax_x, ax_y, ax_w, ax_h, cx, cy = axes[2]
    ax.axhline(10.0, color=DARK_SLATE, ls=(0, (4, 2)), lw=lw(1.8), label="Constant drag")
    for al, col, ls_v, lbl in [(0.0, TEAL, (0, (2, 2)), r"$\alpha$ = 0 (wetted)"), (0.25, BLUE, "-", r"$\alpha$ = 0.25 (nom.)"), (0.50, ORANGE, (0, (5, 2)), r"$\alpha$ = 0.50 (frontal)")]:
        kds = np.array([hull.drag_coefficient_kg_m(m, variable_drag=True, drag_alpha=al) for m in ms])
        ax.plot(ms, kds, color=col, ls=ls_v, lw=lw(2.2), label=lbl)
    ax.set_ylim(5.0, 82.0)
    ax.legend(loc="upper left", frameon=True, facecolor=BG_WHITE, edgecolor=CARD_BORDER, fontsize=fs(8.6), handlelength=2.0)
    yl = ax.set_ylabel(r"Drag coeff. $k_d$ (kg/m)", fontsize=fs(10.8), fontweight="bold", color=NAVY, labelpad=3.2 * FS)
    checked.append(("C_yl", yl, cx, ax_x, cy, ax_y + ax_h + 0.08))

    # Panel D: Steady speed V_inf(m) vs u(4 m) and u(8 m)
    ax, ax_x, ax_y, ax_w, ax_h, cx, cy = axes[3]
    ax.axhline(1.5, color=DARK_SLATE, ls=(0, (4, 2)), lw=lw(1.8), label="Constant (1.5 m/s)")
    for al, col, ls_v, lbl in [(0.0, TEAL, (0, (2, 2)), r"$\alpha$ = 0"), (0.25, BLUE, "-", r"$\alpha$ = 0.25 (nom.)"), (0.50, ORANGE, (0, (5, 2)), r"$\alpha$ = 0.50")]:
        vs = np.array([hull.steady_speed_m_s(m, variable_drag=True, drag_alpha=al) for m in ms])
        ax.plot(ms, vs, color=col, ls=ls_v, lw=lw(2.2), label=lbl)
    ax.axhline(1.295, color="#B91C1C", ls=":", lw=lw(1.3), zorder=1.5)
    ax.text(1195, 1.320, "u(8 m) = 1.30 m/s", fontsize=fs(8.5), fontweight="bold", color="#B91C1C", ha="right", va="bottom", path_effects=CARD_HALO)
    ax.axhline(1.075, color="#92400E", ls=":", lw=lw(1.3), zorder=1.5)
    ax.text(1195, 1.045, "u(4 m) = 1.08 m/s", fontsize=fs(8.5), fontweight="bold", color="#92400E", ha="right", va="top", path_effects=CARD_HALO)
    ax.set_ylim(0.45, 1.65)
    ax.legend(loc="lower left", frameon=True, facecolor=BG_WHITE, edgecolor=CARD_BORDER, fontsize=fs(8.6), handlelength=2.0)
    yl = ax.set_ylabel(r"Steady speed $V_\infty$ (m/s)", fontsize=fs(10.8), fontweight="bold", color=NAVY, labelpad=3.2 * FS)
    checked.append(("D_yl", yl, cx, ax_x, cy, ax_y + ax_h + 0.08))

    audit_texts(fig, ax_bg, checked, "FIG01_PHYS")
    _save(fig, FIG_DIR / "fig01_physical_dependence.png")


def _plot_config_series(
    ax: plt.Axes,
    df_sub: pd.DataFrame,
    *,
    show_kin: bool = True,
    analytical_reach_kg: float | None = None,
    refined_e1_opt: tuple[float, float] | None = None,
) -> None:
    y_vals = []
    for cid in ("E0", "E1", "E2", "E3"):
        st = CONFIG_STYLES[cid]
        s = df_sub[df_sub["configuration_id"] == cid].sort_values("physical_mass_kg")
        sv = s[np.isfinite(s["dynamic_time_s"])]
        if sv.empty:
            continue
        ms = sv["physical_mass_kg"].to_numpy(float)
        ts = sv["dynamic_time_s"].to_numpy(float)
        val_mask = sv["validation_status"].isin(["valid", "ode_valid_unflagged_opt"]).to_numpy(bool)
        y_vals.extend(ts.tolist())
        if show_kin and cid in ("E0", "E3"):
            tk = sv["kinematic_time_s"].to_numpy(float)
            ax.plot(ms, tk, color=st["color"], ls=":", lw=lw(1.15), alpha=0.65, zorder=2.0)
            y_vals.extend(tk.tolist())
        ax.plot(ms, ts, color=st["color"], ls=st["ls"], lw=lw(st["lw"]), zorder=3.5)
        # Solid filled markers for continuously validated points; hollow markers for unvalidated
        if np.any(val_mask):
            ax.plot(
                ms[val_mask], ts[val_mask], ls="none",
                marker=st["marker"], markersize=st["ms"] * FS,
                markerfacecolor=st["color"], markeredgecolor=BG_WHITE, markeredgewidth=lw(0.7),
                zorder=4.2,
            )
        if np.any(~val_mask):
            ax.plot(
                ms[~val_mask], ts[~val_mask], ls="none",
                marker=st["marker"], markersize=st["ms"] * FS * 1.08,
                markerfacecolor=BG_WHITE, markeredgecolor=st["color"], markeredgewidth=lw(1.35),
                zorder=4.3,
            )
        # Mark best CONTINUOUSLY VALIDATED point (using refined E1 optimum if supplied)
        if cid == "E1" and refined_e1_opt is not None:
            ax.scatter([refined_e1_opt[0]], [refined_e1_opt[1]], s=86.0 * (FS ** 1.4), facecolor="none", edgecolor=RED, lw=lw(1.35), zorder=5.0)
        elif np.any(val_mask):
            sv_ok = sv[val_mask]
            idx_b = int(sv_ok["dynamic_time_s"].idxmin())
            ax.scatter([float(sv_ok.loc[idx_b, "physical_mass_kg"])], [float(sv_ok.loc[idx_b, "dynamic_time_s"])], s=84.0 * (FS ** 1.4), facecolor="none", edgecolor=RED, lw=lw(1.35), zorder=5.0)

    if analytical_reach_kg is not None and math.isfinite(analytical_reach_kg):
        ax.axvspan(analytical_reach_kg, 1260.0, color="#FEE2E2", alpha=0.45, zorder=0.5)
        ax.axvline(analytical_reach_kg, color=RED, ls=":", lw=lw(1.15), alpha=0.80, zorder=1.2)

    if y_vals:
        lo, hi = min(y_vals), max(y_vals)
        pad = max(8.0, 0.10 * (hi - lo))
        ax.set_ylim(max(60.0, lo - pad), hi + 1.2 * pad)


def build_fig02_g1(df_s1: pd.DataFrame, df_reach: pd.DataFrame, df_opt: pd.DataFrame) -> None:
    sub = df_s1[(df_s1["sweep_group"] == "stage1_nominal_syn") & (df_s1["geometry_mode"] == "G1")]
    fig, ax_bg, checked, positions, cw, ch, mx, leg_y, leg_h = _make_2x2_shell(
        "Optimal Crossing Times — Moving Endpoints (G1)",
        r"Synthetic bank ($s$ = 5%, $c_{\min}$ = 0.15 m, $\alpha$ = 0.25), cruising start; red rings = validated minima",
        log_h=9.30,
        leg_h=0.62,
    )
    hbar_h, badge_r = 0.64, 0.128
    clear_specs = [
        (0.0, "A", r"Prescribed $c_0$ = 0 m", "Draft alone pushes boat offshore", PURPLE, "#F5F0FA", "#D2BBE6"),
        (2.0, "B", r"Prescribed $c_0$ = 2 m", "Draft dominates above ~100 kg", ORANGE, "#FFF7ED", "#F5C6A5"),
        (4.0, "C", r"Prescribed $c_0$ = 4 m", "Draft activates above ~150 kg", TEAL, "#EDF7F6", "#A3D9D3"),
        (8.0, "D", r"Prescribed $c_0$ = 8 m", "Drag limit: 210 kg (draft: 750 kg)", DARK_SLATE, "#F1F5F9", "#CBD5E1"),
    ]
    e1_8m_row = df_opt[(df_opt["sweep_group"] == "stage1_nominal_syn") & (df_opt["geometry_mode"] == "G1") & (df_opt["prescribed_bank_clearance_m"] == 8.0) & (df_opt["configuration_id"] == "E1")]
    e1_8m_opt = (float(e1_8m_row.iloc[0]["best_mass_kg"]), float(e1_8m_row.iloc[0]["best_time_s"])) if not e1_8m_row.empty else None
    for (cx, cy), (c0, lt, tt_s, sub_s, ac, tint, brd) in zip(positions, clear_specs):
        tt, ts = draw_panel_card(ax_bg, cx, cy, cw, ch, hbar_h, badge_r, lt, tt_s, sub_s, ac, tint, brd)
        tt.set_fontsize(fs(12.6))
        ts.set_fontsize(fs(10.2))
        checked.extend([(f"{lt}_t", tt, cx, cx + cw, cy + ch - hbar_h, cy + ch), (f"{lt}_s", ts, cx, cx + cw, cy + ch - hbar_h, cy + ch)])
        ax_x, ax_y = cx + 0.90, cy + 0.54
        ax_w, ax_h = cw - 1.08, ch - hbar_h - 0.76
        ax = fig.add_axes([ax_x / LOG_W, ax_y / 9.30, ax_w / LOG_W, ax_h / 9.30], zorder=3)
        style_axes(ax)
        ax.grid(True, linestyle=":", color=GRID_COLOR, linewidth=lw(0.95), zorder=0)
        sc = sub[sub["prescribed_bank_clearance_m"] == c0]
        r_row = df_reach[(df_reach["group"] == "nominal_c0_sweep") & (df_reach["prescribed_bank_clearance_m"] == c0) & (df_reach["configuration_id"] == "E3")]
        m_r = float(r_row.iloc[0]["max_reachable_mass_kg"]) if not r_row.empty else None
        _plot_config_series(ax, sc, show_kin=True, analytical_reach_kg=m_r, refined_e1_opt=(e1_8m_opt if c0 == 8.0 else None))
        ax.set_xlim(60.0, 1250.0)
        ax.set_xticks([100, 300, 600, 900, 1200])
        ax.tick_params(axis="both", labelsize=fs(10.2), colors=SLATE, pad=3.0 * FS)
        xl = ax.set_xlabel("Total boat mass m (kg)", fontsize=fs(10.6), fontweight="bold", color=NAVY, labelpad=2.8 * FS)
        yl = ax.set_ylabel("Crossing time (s)", fontsize=fs(10.6), fontweight="bold", color=NAVY, labelpad=3.0 * FS)
        checked.extend([(f"{lt}_xl", xl, cx, cx + cw, cy, ax_y), (f"{lt}_yl", yl, cx, ax_x, cy, ax_y + ax_h + 0.08)])

    # Bottom shared legend card
    ax_bg.add_patch(patches.FancyBboxPatch((mx, leg_y), LOG_W - 2 * mx, leg_h, boxstyle="round,pad=0.0,rounding_size=0.08", facecolor=BG_WHITE, edgecolor=CARD_BORDER, linewidth=lw(1.05), zorder=2))
    row_y = leg_y + 0.5 * leg_h
    items = ["E0", "E1", "E2", "E3"]
    xs = [0.34, 2.26, 3.92, 5.56]
    for x0, cid in zip(xs, items):
        st = CONFIG_STYLES[cid]
        ax_bg.plot([x0, x0 + 0.44], [row_y, row_y], color=st["color"], ls=st["ls"], lw=lw(st["lw"]), zorder=4)
        ax_bg.plot([x0 + 0.22], [row_y], marker=st["marker"], markersize=st["ms"] * FS, markerfacecolor=st["color"], markeredgecolor=BG_WHITE, markeredgewidth=lw(0.7), ls="none", zorder=4.5)
        ax_bg.text(x0 + 0.52, row_y, st["label"], fontsize=fs(9.6), fontweight="bold", color=NAVY, ha="left", va="center", zorder=4.5)
    ax_bg.add_patch(patches.Rectangle((8.02, row_y - 0.11), 0.24, 0.22, facecolor="#FEE2E2", edgecolor=RED, lw=lw(0.7), alpha=0.85, zorder=4))
    ax_bg.text(8.34, row_y, "Unreachable", fontsize=fs(9.6), fontweight="bold", color="#B91C1C", ha="left", va="center", zorder=4.5)
    ax_bg.text(5.0, 0.06, "Shading: exact analytical E3 limit (V∞ ≤ u_min). Hollow markers = unvalidated. Dotted lines = kinematic refs.", fontsize=fs(8.6), style="italic", color=MUTED_SLATE, ha="center", va="center")

    audit_texts(fig, ax_bg, checked, "FIG02_G1")
    _save(fig, FIG_DIR / "fig02_optimal_crossing_times_g1.png")


def build_fig02b_g2(df_s1: pd.DataFrame, df_reach: pd.DataFrame) -> None:
    _setup_rc()
    log_h = 6.95
    fig = plt.figure(figsize=(FIG_W, log_h * FS), dpi=300, facecolor=BG_WHITE)
    ax_bg = fig.add_axes([0.0, 0.0, 1.0, 1.0], zorder=0)
    ax_bg.set_xlim(0.0, LOG_W)
    ax_bg.set_ylim(0.0, log_h)
    ax_bg.axis("off")
    checked = []
    t_main = ax_bg.text(5.0, log_h - 0.34, "Optimal Crossing Times — Fixed Endpoints (G2)", fontsize=fs(17.6), fontweight="bold", color=NAVY, ha="center", va="center")
    t_sub = ax_bg.text(5.0, log_h - 0.70, r"Fixed offshore endpoints $y_A$ = 10 m, $y_B$ = $L - 10$ m; cruising start; red rings = validated minima", fontsize=fs(11.6), style="italic", color=MUTED_SLATE, ha="center", va="center")
    checked.extend([("Main_t", t_main, 0.1, 9.9, log_h - 0.56, log_h), ("Main_s", t_sub, 0.1, 9.9, log_h - 0.90, log_h - 0.48)])

    mx, gx = 0.16, 0.18
    cw = (LOG_W - 2 * mx - gx) / 2.0
    leg_y, leg_h = 0.30, 0.56
    card_y, card_h = 1.02, 4.96
    hbar_h, badge_r = 0.74, 0.135

    r_syn = df_reach[(df_reach["group"] == "nominal_c0_sweep") & (df_reach["prescribed_bank_clearance_m"] == 0.0) & (df_reach["configuration_id"] == "E3")]
    m_reach_syn = float(r_syn.iloc[0]["max_reachable_mass_kg"]) if not r_syn.empty else 309.7

    panels = [
        (mx, "A", "Synthetic bank (s = 5%)", "E3 analytical limit: 310 kg", ORANGE, "#FFF7ED", "#F5C6A5", "stage1_nominal_syn", m_reach_syn),
        (mx + cw + gx, "B", "Empirical PY13 S2Bis", "Steep channel: draft barely acts", TEAL, "#EDF7F6", "#A3D9D3", "stage1_empirical_py13", None),
    ]
    for cx, lt, tt_s, sub_s, ac, tint, brd, sw_grp, m_r in panels:
        tt, ts = draw_panel_card(ax_bg, cx, card_y, cw, card_h, hbar_h, badge_r, lt, tt_s, sub_s, ac, tint, brd)
        tt.set_fontsize(fs(12.8))
        ts.set_fontsize(fs(10.6))
        checked.extend([(f"{lt}_t", tt, cx, cx + cw, card_y + card_h - hbar_h, card_y + card_h), (f"{lt}_s", ts, cx, cx + cw, card_y + card_h - hbar_h, card_y + card_h)])
        ax_x, ax_y = cx + 0.90, card_y + 0.62
        ax_w, ax_h = cw - 1.08, card_h - hbar_h - 0.84
        ax = fig.add_axes([ax_x / LOG_W, ax_y / log_h, ax_w / LOG_W, ax_h / log_h], zorder=3)
        style_axes(ax)
        ax.grid(True, linestyle=":", color=GRID_COLOR, linewidth=lw(0.95), zorder=0)
        sc = df_s1[(df_s1["sweep_group"] == sw_grp) & (df_s1["geometry_mode"] == "G2") & (df_s1["prescribed_bank_clearance_m"] == 0.0)]
        _plot_config_series(ax, sc, show_kin=True, analytical_reach_kg=m_r)
        ax.set_xlim(60.0, 1250.0)
        ax.set_xticks([100, 300, 600, 900, 1200])
        ax.tick_params(axis="both", labelsize=fs(10.6), colors=SLATE, pad=3.2 * FS)
        xl = ax.set_xlabel("Total boat mass m (kg)", fontsize=fs(11.2), fontweight="bold", color=NAVY, labelpad=3.2 * FS)
        yl = ax.set_ylabel("Crossing time (s)", fontsize=fs(11.2), fontweight="bold", color=NAVY, labelpad=3.2 * FS)
        checked.extend([(f"{lt}_xl", xl, cx, cx + cw, card_y, ax_y), (f"{lt}_yl", yl, cx, ax_x, card_y, ax_y + ax_h + 0.08)])

    ax_bg.add_patch(patches.FancyBboxPatch((mx, leg_y), LOG_W - 2 * mx, leg_h, boxstyle="round,pad=0.0,rounding_size=0.08", facecolor=BG_WHITE, edgecolor=CARD_BORDER, linewidth=lw(1.05), zorder=2))
    row_y = leg_y + 0.5 * leg_h
    for x0, cid in zip([0.55, 2.85, 5.05, 7.20], ["E0", "E1", "E2", "E3"]):
        st = CONFIG_STYLES[cid]
        ax_bg.plot([x0, x0 + 0.48], [row_y, row_y], color=st["color"], ls=st["ls"], lw=lw(st["lw"]), zorder=4)
        ax_bg.plot([x0 + 0.24], [row_y], marker=st["marker"], markersize=st["ms"] * FS, markerfacecolor=st["color"], markeredgecolor=BG_WHITE, markeredgewidth=lw(0.7), ls="none", zorder=4.5)
        ax_bg.text(x0 + 0.58, row_y, st["label"], fontsize=fs(10.4), fontweight="bold", color=NAVY, ha="left", va="center", zorder=4.5)
    ax_bg.text(5.0, 0.11, "Note: Red shading marks exact analytical E3 limit (V∞ ≤ u_min). Hollow markers denote unvalidated candidates.", fontsize=fs(8.8), style="italic", color=MUTED_SLATE, ha="center", va="center")

    audit_texts(fig, ax_bg, checked, "FIG02B_G2")
    _save(fig, FIG_DIR / "fig02b_optimal_crossing_times_g2.png")


def build_fig03_trajectories(df_traj: pd.DataFrame, repo, scen, emp_bath, L: float) -> None:
    _setup_rc()
    log_h = 7.15
    fig = plt.figure(figsize=(FIG_W, log_h * FS), dpi=300, facecolor=BG_WHITE)
    ax_bg = fig.add_axes([0.0, 0.0, 1.0, 1.0], zorder=0)
    ax_bg.set_xlim(0.0, LOG_W)
    ax_bg.set_ylim(0.0, log_h)
    ax_bg.axis("off")
    checked = []

    t_main = ax_bg.text(5.0, log_h - 0.34, "Representative Trajectories & Bathymetry Profile", fontsize=fs(17.4), fontweight="bold", color=NAVY, ha="center", va="center")
    t_sub = ax_bg.text(5.0, log_h - 0.70, r"Fixed endpoints G2 ($y_A$ = 10 m, $y_B$ = $L - 10$ m), synthetic bank ($s$ = 5%) vs. empirical PY13 S2Bis", fontsize=fs(11.6), style="italic", color=MUTED_SLATE, ha="center", va="center")
    checked.extend([("Main_t", t_main, 0.1, 9.9, log_h - 0.56, log_h), ("Main_s", t_sub, 0.1, 9.9, log_h - 0.90, log_h - 0.48)])

    mx, gx = 0.16, 0.18
    cw = (LOG_W - 2 * mx - gx) / 2.0
    leg_y, leg_h = 0.24, 0.62
    card_y, card_h = 1.02, 5.14
    hbar_h, badge_r = 0.72, 0.132

    ta_t, ta_s = draw_panel_card(ax_bg, mx, card_y, cw, card_h, hbar_h, badge_r, "A", "Optimal trajectories (G2)", "Cruising start over PY13 current", BLUE, "#EFF6FF", "#BFDBFE")
    tb_t, tb_s = draw_panel_card(ax_bg, mx + cw + gx, card_y, cw, card_h, hbar_h, badge_r, "B", "Cross-section bathymetry", "Empirical PY13 vs. synthetic s = 5%", TEAL, "#EDF7F6", "#A3D9D3")
    ta_t.set_fontsize(fs(12.8))
    tb_t.set_fontsize(fs(12.8))
    ta_s.set_fontsize(fs(10.6))
    tb_s.set_fontsize(fs(10.6))
    checked.extend([("A_t", ta_t, mx, mx + cw, card_y + card_h - hbar_h, card_y + card_h), ("B_t", tb_t, mx + cw + gx, mx + 2 * cw + gx, card_y + card_h - hbar_h, card_y + card_h)])

    # Panel A: Trajectories on empirical current field
    ax_a = fig.add_axes([(mx + 0.80) / LOG_W, (card_y + 0.58) / log_h, (cw - 0.98) / LOG_W, (card_h - hbar_h - 0.80) / log_h], zorder=3)
    style_axes(ax_a)
    syn5 = SyntheticBankBathymetry(width_m=L, bank_slope=0.05, shelf_width_m=8.0, transition_width_m=4.0, main_depth_m=4.0)
    c_100 = syn5.invert_depth(100.0 / 3000.0 + 0.15)
    c_400 = syn5.invert_depth(400.0 / 3000.0 + 0.15)

    # Background current speed colormap
    ys_bg = np.linspace(0.0, L, 200)
    us_bg = np.asarray(scen.flow.velocity(ys_bg), dtype=float)
    x_min_p, x_max_p = -95.0, 48.0
    traj_specs = [
        ("E3", 100.0, ORANGE, "-", 2.35, "100 kg (E3)"),
        ("E3", 200.0, BLUE, (0, (5.5, 2.2)), 2.20, "200 kg (E3)"),
        ("E1", 400.0, TEAL, (0, (6, 2, 1.4, 2)), 2.20, "400 kg (E1)"),
        ("E0", 800.0, DARK_SLATE, (0, (2.2, 2.0)), 2.05, "800 kg (E0)"),
    ]
    all_x = []
    for cid, m, *_ in traj_specs:
        tr = df_traj[(df_traj["geometry_mode"] == "G2") & (df_traj["configuration_id"] == cid) & (df_traj["physical_mass_kg"] == m)]
        if not tr.empty:
            all_x.extend(tr["x_m"].to_numpy(float).tolist())
    if all_x:
        x_min_p = min(-25.0, float(min(all_x)) - 8.0)
        x_max_p = max(18.0, float(max(all_x)) + 8.0)

    grid_x = np.linspace(x_min_p, x_max_p, 80)
    Z = np.tile(us_bg[:, None], (1, grid_x.size))
    ax_a.imshow(Z, extent=[x_min_p, x_max_p, 0.0, L], origin="lower", aspect="auto", cmap=WATER_CMAP, vmin=0.0, vmax=2.25, zorder=0)
    # Shade shallow region inaccessible to 100 kg (s=5%)
    ax_a.axhspan(0.0, c_100, color=INACCESSIBLE_COLOR, alpha=0.88, zorder=1.0)
    ax_a.axhspan(L - c_100, L, color=INACCESSIBLE_COLOR, alpha=0.88, zorder=1.0)
    ax_a.axhline(c_400, color=TEAL, ls=":", lw=lw(1.05), alpha=0.85, zorder=1.5)
    ax_a.axhline(L - c_400, color=TEAL, ls=":", lw=lw(1.05), alpha=0.85, zorder=1.5)

    for cid, m, col, ls_v, lw_v, _ in traj_specs:
        tr = df_traj[(df_traj["geometry_mode"] == "G2") & (df_traj["configuration_id"] == cid) & (df_traj["physical_mass_kg"] == m)].sort_values("sample_id")
        if tr.empty:
            continue
        ax_a.plot(tr["x_m"], tr["y_m"], color=col, ls=ls_v, lw=lw(lw_v), path_effects=[pe.Stroke(linewidth=lw(lw_v + 1.0), foreground="white", alpha=0.7), pe.Normal()], zorder=4.0)

    ax_a.scatter([0.0, 0.0], [10.0, L - 10.0], s=48.0 * (FS ** 1.4), facecolor=NAVY, edgecolor=BG_WHITE, lw=lw(0.9), zorder=6.0)
    ax_a.text(2.5, 10.0, "A", fontsize=fs(10.0), fontweight="bold", color=NAVY, va="center", ha="left", path_effects=CARD_HALO, zorder=6.5)
    ax_a.text(2.5, L - 10.0, "B", fontsize=fs(10.0), fontweight="bold", color=NAVY, va="center", ha="left", path_effects=CARD_HALO, zorder=6.5)
    ax_a.set_xlim(x_min_p, x_max_p)
    ax_a.set_ylim(0.0, L)
    ax_a.tick_params(axis="both", labelsize=fs(10.2), colors=SLATE, pad=3.0 * FS)
    ax_a.set_xlabel("Longitudinal position x (m)", fontsize=fs(10.8), fontweight="bold", color=NAVY, labelpad=3.0 * FS)
    ax_a.set_ylabel("Transverse position y (m)", fontsize=fs(10.8), fontweight="bold", color=NAVY, labelpad=3.0 * FS)

    # Panel B: Empirical PY13 vs Synthetic s=5% bathymetry (near-bank zoom 0..16 m? Full 0..L shows asymmetry!)
    cx_b = mx + cw + gx
    ax_b = fig.add_axes([(cx_b + 0.84) / LOG_W, (card_y + 0.58) / log_h, (cw - 1.02) / LOG_W, (card_h - hbar_h - 0.80) / log_h], zorder=3)
    style_axes(ax_b)
    ax_b.grid(True, linestyle=":", color=GRID_COLOR, linewidth=lw(0.95), zorder=0)
    y_e = emp_bath.knots_y
    h_e = emp_bath.knots_depth
    if emp_bath.depth_q25_m is not None and emp_bath.depth_q75_m is not None:
        ax_b.fill_between(y_e, emp_bath.depth_q25_m, emp_bath.depth_q75_m, color=TEAL, alpha=0.22, zorder=1.5, label="PY13 IQR")
    ax_b.plot(y_e, h_e, color=TEAL, lw=lw(2.3), label="PY13 empirical mean", zorder=3.5)
    ys_s = np.linspace(0.0, L, 401)
    ax_b.plot(ys_s, syn5.depth(ys_s), color=ORANGE, ls=(0, (5.5, 2.2)), lw=lw(2.2), label="Synthetic s = 5%", zorder=3.0)
    # Required depth lines
    for m_lbl, col_l, ls_l, dy in [(100, DARK_SLATE, ":", -0.06), (1200, RED, "--", 0.08)]:
        h_req = m_lbl / 3000.0 + 0.15
        va_l = "bottom" if dy < 0 else "top"
        ax_b.axhline(h_req, color=col_l, ls=ls_l, lw=lw(1.15), zorder=2.5)
        ax_b.text(L * 0.5, h_req + dy, rf"$h_{{\mathrm{{req}}}}$ ({m_lbl} kg) = {h_req:.2f} m", fontsize=fs(8.6), fontweight="bold", color=col_l, ha="center", va=va_l, path_effects=CARD_HALO, zorder=5.0)
    ax_b.set_xlim(0.0, L)
    ax_b.set_ylim(5.1, -0.15)
    ax_b.tick_params(axis="both", labelsize=fs(10.2), colors=SLATE, pad=3.0 * FS)
    ax_b.set_xlabel("Transverse position y (m)", fontsize=fs(10.8), fontweight="bold", color=NAVY, labelpad=3.0 * FS)
    ax_b.set_ylabel("Water depth h (m)", fontsize=fs(10.8), fontweight="bold", color=NAVY, labelpad=3.0 * FS)
    ax_b.legend(loc="center", bbox_to_anchor=(0.48, 0.64), frameon=True, facecolor=BG_WHITE, edgecolor=CARD_BORDER, fontsize=fs(8.6), handlelength=2.1)

    # Bottom shared legend for Panel A
    ax_bg.add_patch(patches.FancyBboxPatch((mx, leg_y), LOG_W - 2 * mx, leg_h, boxstyle="round,pad=0.0,rounding_size=0.08", facecolor=BG_WHITE, edgecolor=CARD_BORDER, linewidth=lw(1.05), zorder=2))
    row_y = leg_y + 0.5 * leg_h
    for x0, (_, _, col, ls_v, lw_v, lbl) in zip([0.55, 2.85, 5.20, 7.50], traj_specs):
        ax_bg.plot([x0, x0 + 0.48], [row_y, row_y], color=col, ls=ls_v, lw=lw(lw_v), zorder=4)
        ax_bg.text(x0 + 0.58, row_y, lbl, fontsize=fs(10.2), fontweight="bold", color=NAVY, ha="left", va="center", zorder=4.5)
    ax_bg.text(5.0, 0.09, "Shading in Panel A: water shallower than 100 kg requirement (s = 5%). Dashed teal line: 400 kg limit (5.67 m).", fontsize=fs(8.6), style="italic", color=MUTED_SLATE, ha="center", va="center")

    audit_texts(fig, ax_bg, checked, "FIG03_TRAJ")
    _save(fig, FIG_DIR / "fig03_optimal_trajectories.png")


def build_fig04_sensitivity(df_sens: pd.DataFrame) -> None:
    fig, ax_bg, checked, positions, cw, ch, mx, leg_y, leg_h = _make_2x2_shell(
        "Sensitivity of Optimal Mass and Inertial Time Gain",
        r"G2 ($y_A$ = 10 m, $y_B$ = $L - 10$ m), validated solutions only; normalized vs. 8.96% G1 8 m ref.",
        log_h=9.15,
        leg_h=0.0,
    )
    hbar_h, badge_r = 0.64, 0.128
    specs = [
        ("A", "Optimal mass vs. bank slope", "E1 (draft) vs. E3 (draft & drag)", BLUE, "#EFF6FF", "#BFDBFE"),
        ("B", "Max inertial gain vs. bank slope", r"Max $G = 100(1 - T_{\mathrm{dyn}}/T_{\mathrm{kin}})$", TEAL, "#EDF7F6", "#A3D9D3"),
        ("C", r"Optimal mass: slope × $\alpha$", "E3 (G2), validated solutions (kg)", ORANGE, "#FFF7ED", "#F5C6A5"),
        ("D", r"Normalized gain: slope × $\alpha$", r"$100\,G_{\max} / 8.96\%$ (vs. G1 8 m ref.)", PURPLE, "#F5F0FA", "#D2BBE6"),
    ]
    axes = []
    for (cx, cy), (lt, tt_s, sub_s, ac, tint, brd) in zip(positions, specs):
        tt, ts = draw_panel_card(ax_bg, cx, cy, cw, ch, hbar_h, badge_r, lt, tt_s, sub_s, ac, tint, brd)
        tt.set_fontsize(fs(12.2))
        ts.set_fontsize(fs(10.0))
        checked.extend([(f"{lt}_t", tt, cx, cx + cw, cy + ch - hbar_h, cy + ch), (f"{lt}_s", ts, cx, cx + cw, cy + ch - hbar_h, cy + ch)])
        ax_x, ax_y = cx + 0.88, cy + 0.56
        ax_w, ax_h = cw - 1.06, ch - hbar_h - 0.78
        ax = fig.add_axes([ax_x / LOG_W, ax_y / 9.15, ax_w / LOG_W, ax_h / 9.15], zorder=3)
        style_axes(ax)
        axes.append((ax, ax_x, ax_y, ax_w, ax_h, cx, cy))

    slopes = [0.025, 0.05, 0.10, 0.20]
    sl_lbls = ["2.5%", "5%", "10%", "20%"]

    # Panels A & B: Slope curves for E1 and E3 (G2, STRICTLY VALIDATED ONLY)
    ax_a, ax_x, ax_y, ax_w, ax_h, cx, cy = axes[0]
    ax_b, bx_x, bx_y, bx_w, bx_h, bcx, bcy = axes[1]
    ax_a.grid(True, linestyle=":", color=GRID_COLOR, linewidth=lw(0.95), zorder=0)
    ax_b.grid(True, linestyle=":", color=GRID_COLOR, linewidth=lw(0.95), zorder=0)

    for cid, col, ls_v, mk, lbl in [("E1", TEAL, (0, (6, 2, 1.4, 2)), "^", "E1: Draft only"), ("E3", ORANGE, "-", "o", "E3: Draft & drag")]:
        m_opts, g_maxs = [], []
        for s_v in slopes:
            grp_name = f"heatmap_s{s_v:g}_a0.25" if cid == "E3" else f"oat_slope_{s_v:g}"
            sub = df_sens[(df_sens["sweep_group"] == grp_name) & (df_sens["geometry_mode"] == "G2") & (df_sens["configuration_id"] == cid)]
            sv = sub[np.isfinite(sub["dynamic_time_s"]) & sub["validation_status"].isin(["valid", "ode_valid_unflagged_opt"])].sort_values("physical_mass_kg")
            if sv.empty:
                m_opts.append(math.nan)
                g_maxs.append(math.nan)
            else:
                ib = int(sv["dynamic_time_s"].idxmin())
                m_opts.append(float(sv.loc[ib, "physical_mass_kg"]))
                g_maxs.append(float(sv["relative_time_gain_pct"].max()))
        x_idx = np.arange(len(slopes))
        ax_a.plot(x_idx, m_opts, color=col, ls=ls_v, lw=lw(2.25), marker=mk, markersize=5.4 * FS, markerfacecolor=col, markeredgecolor=BG_WHITE, markeredgewidth=lw(0.75), label=lbl)
        ax_b.plot(x_idx, g_maxs, color=col, ls=ls_v, lw=lw(2.25), marker=mk, markersize=5.4 * FS, markerfacecolor=col, markeredgecolor=BG_WHITE, markeredgewidth=lw(0.75), label=lbl)

    ax_a.set_xticks(np.arange(len(slopes)))
    ax_a.set_xticklabels(sl_lbls)
    ax_a.set_ylim(0.0, 1320.0)
    ax_a.tick_params(axis="both", labelsize=fs(10.2), colors=SLATE, pad=3.0 * FS)
    ax_a.set_xlabel("Near-bank bed slope s", fontsize=fs(10.6), fontweight="bold", color=NAVY, labelpad=3.0 * FS)
    ax_a.set_ylabel("Optimal mass m* (kg)", fontsize=fs(10.6), fontweight="bold", color=NAVY, labelpad=3.0 * FS)
    ax_a.legend(loc="center right", frameon=True, facecolor=BG_WHITE, edgecolor=CARD_BORDER, fontsize=fs(9.0))

    ax_b.axhline(0.0, color=SLATE, ls="-", lw=lw(0.9), alpha=0.6, zorder=1.0)
    ax_b.axhline(8.96, color=DARK_SLATE, ls=":", lw=lw(1.3), zorder=1.5)
    ax_b.text(3.0, 9.20, "G1 8 m ref. 8.96%", fontsize=fs(8.4), fontweight="bold", color=DARK_SLATE, ha="right", va="bottom", path_effects=CARD_HALO)
    ax_b.set_xticks(np.arange(len(slopes)))
    ax_b.set_xticklabels(sl_lbls)
    ax_b.set_ylim(-2.6, 10.8)
    ax_b.tick_params(axis="both", labelsize=fs(10.2), colors=SLATE, pad=3.0 * FS)
    ax_b.set_xlabel("Near-bank bed slope s", fontsize=fs(10.6), fontweight="bold", color=NAVY, labelpad=3.0 * FS)
    ax_b.set_ylabel("Max inertial gain G (%)", fontsize=fs(10.6), fontweight="bold", color=NAVY, labelpad=3.0 * FS)
    ax_b.legend(loc="upper left", frameon=True, facecolor=BG_WHITE, edgecolor=CARD_BORDER, fontsize=fs(8.8))

    # Panels C & D: Heatmaps over slope x alpha (STRICTLY CONTINUOUSLY VALIDATED ONLY)
    alphas = [0.0, 0.10, 0.25, 0.50]
    m_mat = np.full((len(alphas), len(slopes)), math.nan)
    r_mat = np.full((len(alphas), len(slopes)), math.nan)
    has_unval = np.zeros((len(alphas), len(slopes)), dtype=bool)
    for i, al in enumerate(alphas):
        for j, s_v in enumerate(slopes):
            sub = df_sens[df_sens["sweep_group"] == f"heatmap_s{s_v:g}_a{al:g}"]
            val_m = np.isfinite(sub["dynamic_time_s"]) & sub["validation_status"].isin(["valid", "ode_valid_unflagged_opt"])
            sv = sub[val_m]
            has_unval[i, j] = bool(np.any(np.isfinite(sub["dynamic_time_s"]) & (~val_m)))
            if not sv.empty:
                ib = int(sv["dynamic_time_s"].idxmin())
                m_mat[i, j] = float(sv.loc[ib, "physical_mass_kg"])
                r_mat[i, j] = 100.0 * float(sv["relative_time_gain_pct"].max()) / 8.95827792081143

    ax_c = axes[2][0]
    ax_d = axes[3][0]
    ax_c.imshow(m_mat, origin="lower", aspect="auto", cmap="YlOrBr", vmin=80.0, vmax=600.0)
    div_norm = mcolors.TwoSlopeNorm(vmin=-35.0, vcenter=0.0, vmax=65.0)
    ax_d.imshow(r_mat, origin="lower", aspect="auto", cmap="RdBu", norm=div_norm)
    for i in range(len(alphas)):
        for j in range(len(slopes)):
            star = "*" if has_unval[i, j] else ""
            if math.isfinite(m_mat[i, j]):
                tc_c = BG_WHITE if m_mat[i, j] > 380 else NAVY
                ax_c.text(j, i, f"{m_mat[i, j]:.0f}{star}", fontsize=fs(10.2), fontweight="bold", color=tc_c, ha="center", va="center")
            else:
                ax_c.text(j, i, "unval.", fontsize=fs(8.8), style="italic", color=SLATE, ha="center", va="center")
            if math.isfinite(r_mat[i, j]):
                tc_d = BG_WHITE if abs(r_mat[i, j]) > 42 else NAVY
                ax_d.text(j, i, f"{r_mat[i, j]:.0f}%{star}", fontsize=fs(10.2), fontweight="bold", color=tc_d, ha="center", va="center")
            else:
                ax_d.text(j, i, "unval.", fontsize=fs(8.8), style="italic", color=SLATE, ha="center", va="center")
    for axh in (ax_c, ax_d):
        axh.grid(False)
        axh.set_xticks(np.arange(len(slopes)))
        axh.set_xticklabels(sl_lbls)
        axh.set_yticks(np.arange(len(alphas)))
        axh.set_yticklabels([f"{a:.2f}" for a in alphas])
        axh.tick_params(axis="both", labelsize=fs(10.2), colors=SLATE, pad=3.0 * FS)
        axh.set_xlabel("Near-bank bed slope s", fontsize=fs(10.6), fontweight="bold", color=NAVY, labelpad=3.0 * FS)
        axh.set_ylabel(r"Drag weight $\alpha$", fontsize=fs(10.6), fontweight="bold", color=NAVY, labelpad=3.0 * FS)

    ax_bg.text(5.0, 0.08, "* Cell contains one unvalidated higher-mass candidate; displayed optima and gains use strictly validated solutions.", fontsize=fs(8.4), style="italic", color=MUTED_SLATE, ha="center", va="center")
    audit_texts(fig, ax_bg, checked, "FIG04_SENS")
    _save(fig, FIG_DIR / "fig04_sensitivity_analysis.png")


def main() -> None:
    cfg = Phase3Config.from_toml(None, mode="standard")
    repo = Phase2BRepository(cfg)
    scen = repo.get_scenario("PY13", "S2Bis", "E3_smooth_hermite")
    L = float(scen.wetted_width_m)
    emp_bath = load_empirical_bathymetry_from_repo(repo, "PY13", "S2Bis")

    df_s1 = pd.read_csv(DATA_DIR / "mass_sensitivity_results.csv")
    df_sens = pd.read_csv(DATA_DIR / "sensitivity_results.csv")
    df_reach = pd.read_csv(DATA_DIR / "reachability_thresholds.csv")
    df_opt = pd.read_csv(DATA_DIR / "mass_optima.csv")
    df_traj = pd.read_parquet(DATA_DIR / "trajectories.parquet")

    build_fig01_physical_dependence(emp_bath, L)
    build_fig02_g1(df_s1, df_reach, df_opt)
    build_fig02b_g2(df_s1, df_reach)
    build_fig03_trajectories(df_traj, repo, scen, emp_bath, L)
    build_fig04_sensitivity(df_sens)


if __name__ == "__main__":
    main()

