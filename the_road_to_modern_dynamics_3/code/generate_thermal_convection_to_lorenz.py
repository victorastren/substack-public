#!/usr/bin/env python3
r"""
generate_thermal_convection_to_lorenz.py

Generates the three-panel scientific illustration for Section 3.1
("From Atmospheric Convection to the Lorenz Equations") of Article 3:
"Order and Chaos: The Road to Modern Dynamics III"

Panel progression:
  - Panel A: Conductive state (rho < 1; threshold rho = 1), linear vertical
             temperature gradient, purely diffusive heat transfer, no circulation.
  - Panel B: Convective state (rho > 1), counter-rotating convection rolls using
             the exact lowest-mode Saltzman-Lorenz streamfunction & temperature
             expansion, introducing spatial mode amplitudes x, y, z plus a
             vertical temperature-profile inset comparing conductive vs. convective.
  - Panel C: Lorenz's reduced mathematical model — the three coupled ODEs,
             state-variable key (spatial mode amplitudes), and dimensionless
             parameter definitions (Prandtl number sigma = nu/kappa, relative
             heating rho = Ra/Ra_c, roll geometry beta).

Output:
  images/thermal_convection_to_lorenz.png (3920 x 2520 px, 19.6 x 12.6 in @ 200 dpi)
"""

from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.colors import LinearSegmentedColormap

matplotlib.rcParams.update({
    "text.usetex": True,
    "text.latex.preamble": (
        r"\usepackage[utf8]{inputenc}"
        r"\usepackage[T1]{fontenc}"
        r"\usepackage{amsmath,amssymb}"
        r"\usepackage{helvet}"
        r"\renewcommand{\familydefault}{\sfdefault}"
    ),
    "font.family": "sans-serif",
    "axes.edgecolor": "#cbd5e1",
    "axes.linewidth": 1.3,
})

SCRIPT_DIR = Path(__file__).resolve().parent
OUTPUT_PNG = SCRIPT_DIR.parent / "images" / "thermal_convection_to_lorenz.png"


def make_thermal_cmap():
    """Soft, high-contrast scientific thermal colormap (cool blue -> neutral -> warm coral)."""
    return LinearSegmentedColormap.from_list(
        "soft_thermal",
        [
            (0.00, "#5b9bd5"),  # cool cerulean (top / sinking)
            (0.25, "#a9d1f2"),  # soft sky blue
            (0.50, "#f5f7fa"),  # crisp neutral mid-layer
            (0.75, "#f8c4a4"),  # warm apricot
            (1.00, "#e25845"),  # warm coral-red (bottom / rising)
        ],
    )


def add_contour_arrow(ax, x_arr, y_arr, idx, reverse=False, color="#1e293b", lw=2.0, head_l=7.5, head_w=5.0, zorder=8):
    """Place a tangent arrowhead along a streamline contour."""
    n = len(x_arr)
    i0 = idx % n
    step = -2 if reverse else 2
    i1 = (idx + step) % n
    dx = x_arr[i1] - x_arr[i0]
    dy = y_arr[i1] - y_arr[i0]
    norm = np.hypot(dx, dy)
    if norm < 1e-8:
        return
    ux, uy = dx / norm, dy / norm
    seg = 0.055
    p0 = (x_arr[i0] - 0.5 * seg * ux, y_arr[i0] - 0.5 * seg * uy)
    p1 = (x_arr[i0] + 0.5 * seg * ux, y_arr[i0] + 0.5 * seg * uy)
    ax.add_patch(patches.FancyArrowPatch(
        p0, p1,
        arrowstyle=f"-|>,head_length={head_l},head_width={head_w}",
        color=color, linewidth=lw, zorder=zorder,
    ))


def draw_plates(ax, show_heat_arrows=True):
    """Draw the cool upper plate and heated lower plate around fluid domain [0, 2] x [0, 1]."""
    # Cool upper plate: Z in [1.00, 1.11]
    ax.add_patch(patches.Rectangle(
        (0.0, 1.00), 2.0, 0.11,
        facecolor="#dbeafe", edgecolor="#2563eb", linewidth=1.4,
        hatch="///", zorder=6,
    ))
    ax.plot([0.0, 2.0], [1.00, 1.00], color="#1d4ed8", lw=1.6, zorder=7)
    ax.text(
        1.0, 1.188, r"\textbf{Cool upper plate}",
        fontsize=15.0, color="#1e40af",
        ha="center", va="center", zorder=8,
    )

    # Heated lower plate: Z in [-0.11, 0.00]
    ax.add_patch(patches.Rectangle(
        (0.0, -0.11), 2.0, 0.11,
        facecolor="#fee2e2", edgecolor="#dc2626", linewidth=1.4,
        hatch="///", zorder=6,
    ))
    ax.plot([0.0, 2.0], [0.00, 0.00], color="#b91c1c", lw=1.6, zorder=7)

    # Side walls of the fluid cross-section
    ax.plot([0.0, 0.0], [0.0, 1.0], color="#64748b", lw=1.3, zorder=7)
    ax.plot([2.0, 2.0], [0.0, 1.0], color="#64748b", lw=1.3, zorder=7)

    ax.text(
        1.0, -0.212, r"\textbf{Heated lower plate}",
        fontsize=15.0, color="#b91c1c",
        ha="center", va="center", zorder=8,
    )
    if show_heat_arrows:
        for hx in (0.20, 0.40, 1.60, 1.80):
            ax.add_patch(patches.FancyArrowPatch(
                (hx, -0.258), (hx, -0.125),
                arrowstyle="-|>,head_length=5.5,head_width=3.8",
                color="#dc2626", linewidth=1.6, zorder=8,
            ))


def draw_temp_profile_inset(ax, convective=False):
    """Draw a clean vertical temperature profile inset T(height)."""
    NAVY = "#0f172a"
    SLATE = "#475569"

    ax.set_facecolor("#ffffff")
    zeta = np.linspace(0.0, 1.0, 300)
    T_cond = 1.0 - zeta

    ax.set_xlim(-0.04, 1.12)
    ax.set_ylim(0.0, 1.0)
    ax.set_xticks([0.0, 1.0])
    ax.set_xticklabels([r"\textbf{Cool}", r"\textbf{Hot}"], fontsize=14.0, color=SLATE)
    ax.set_yticks([0.0, 1.0])
    ax.set_yticklabels([r"\textbf{Bottom}", r"\textbf{Top}"], fontsize=13.8, color=SLATE)
    ax.tick_params(axis="both", which="major", length=3.5, width=1.1, colors=SLATE, pad=4)
    ax.text(
        -0.072, 0.50, r"\textbf{Height}",
        transform=ax.transAxes, rotation=90,
        fontsize=14.0, color=NAVY,
        ha="center", va="center", zorder=6,
    )

    ax.axhline(0.5, color="#f1f5f9", lw=1.0, zorder=1)
    ax.axvline(0.5, color="#f1f5f9", lw=1.0, zorder=1)

    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("bottom", "left"):
        ax.spines[sp].set_edgecolor("#94a3b8")
        ax.spines[sp].set_linewidth(1.2)

    if not convective:
        ax.plot(T_cond, zeta, color="#2563eb", lw=2.8, zorder=4)
        ax.scatter([1.0, 0.0], [0.0, 1.0], s=36, color=["#dc2626", "#2563eb"], zorder=5)
        ax.set_title(r"\textbf{Vertical temperature profile}", fontsize=15.4, color=NAVY, pad=6)
        ax.text(
            0.53, 0.67,
            r"\begin{tabular}{@{}l@{}}\textbf{Linear conductive}\\[-1pt]\textbf{profile}\end{tabular}",
            fontsize=13.8, color="#1e40af",
            ha="left", va="center",
            bbox=dict(boxstyle="round,pad=0.26", facecolor="#eff6ff", edgecolor="#93c5fd", lw=1.0),
            zorder=6,
        )
        ax.annotate(
            "", xy=(0.39, 0.61), xytext=(0.52, 0.65),
            arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.28", color="#2563eb", lw=1.5),
            zorder=6,
        )
    else:
        a_z = 0.145
        T_conv = T_cond - a_z * np.sin(2.0 * np.pi * zeta)
        ax.fill_betweenx(zeta, T_cond, T_conv, color="#5eead4", alpha=0.48, zorder=2)
        ax.plot(T_cond, zeta, color="#64748b", lw=1.9, ls="--", zorder=3)
        ax.plot(T_conv, zeta, color="#0f766e", lw=2.8, zorder=4)
        ax.scatter([1.0, 0.0], [0.0, 1.0], s=36, color=["#dc2626", "#2563eb"], zorder=5)
        ax.set_title(r"\textbf{Vertical temperature profile (mean)}", fontsize=15.4, color=NAVY, pad=6)

        ax.text(
            0.015, 0.34,
            r"\begin{tabular}{@{}l@{}}\textbf{Conductive}\\[-1pt]\textbf{(dashed)}\end{tabular}",
            fontsize=12.8, color="#475569",
            ha="left", va="center",
            zorder=6,
        )
        ax.annotate(
            "", xy=(0.41, 0.58), xytext=(0.24, 0.45),
            arrowprops=dict(arrowstyle="-|>,head_length=0.45,head_width=0.24", color="#64748b", lw=1.4),
            zorder=6,
        )

        # Double-headed horizontal arrow illustrating separation at z_ref = 0.77
        z_ref = 0.77
        t_cond_ref = 1.0 - z_ref
        t_conv_ref = t_cond_ref - a_z * np.sin(2.0 * np.pi * z_ref)
        ax.add_patch(patches.FancyArrowPatch(
            (t_cond_ref, z_ref), (t_conv_ref, z_ref),
            arrowstyle="<|-|>,head_length=4.6,head_width=3.2",
            color="#c2410c", linewidth=2.1, zorder=8,
        ))

        ax.text(
            0.50, 0.77,
            r"\begin{tabular}{@{}l@{}}$\boldsymbol{z}$\textbf{: amplitude of the}\\[-1pt]\textbf{deviation from the}\\[-1pt]\textbf{conductive profile}\end{tabular}",
            fontsize=12.4, color="#0f766e",
            ha="left", va="center",
            bbox=dict(boxstyle="round,pad=0.24", facecolor="#f0fdfa", edgecolor="#14b8a6", lw=1.1),
            zorder=7,
        )
        ax.annotate(
            "", xy=(0.35, 0.67), xytext=(0.49, 0.68),
            arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.28", color="#0f766e", lw=1.6),
            zorder=9,
        )


def create_figure(output_path=None):
    out_path = Path(output_path) if output_path is not None else OUTPUT_PNG

    # Standard 19.6 in width matching Figures 1-10, taller height for 23 pt 2-line
    # panel subtitles and 19 pt bottom descriptions with explicit TeX line spacing.
    fig_w, fig_h = 19.6, 12.6
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=200, facecolor="#ffffff")

    NAVY = "#0f172a"
    DARK_SLATE = "#1e293b"
    MUTED_SLATE = "#475569"
    BORDER_CARD = "#cbd5e1"
    BG_CARD = "#f8fafc"
    BG_BOX = "#ffffff"

    BLUE_ACCENT = "#2563eb"
    BLUE_LIGHT = "#eff6ff"
    BLUE_BORDER = "#93c5fd"

    TEAL_ACCENT = "#0d9488"
    TEAL_DARK = "#0f766e"
    TEAL_LIGHT = "#f0fdfa"
    TEAL_BORDER = "#5eead4"

    PURPLE_ACCENT = "#6366f1"
    PURPLE_DARK = "#4338ca"
    PURPLE_LIGHT = "#eef2ff"
    PURPLE_BORDER = "#a5b4fc"

    halo_bbox = dict(boxstyle="round,pad=0.14", facecolor="#ffffff", edgecolor="none", alpha=0.88)

    # -------------------------------------------------------------------------
    # Global Title & Subtitle (matching Figures 1-10: 32.0 / 27.0 pt)
    # -------------------------------------------------------------------------
    fig.text(
        0.5, 0.966,
        r"\textbf{From Thermal Convection to the Lorenz Equations}",
        fontsize=32.0, color=NAVY, ha="center", va="center",
    )
    fig.text(
        0.5, 0.924,
        r"\textit{Physical mechanism, reduced mode variables, and governing differential equations}",
        fontsize=27.0, color=DARK_SLATE, ha="center", va="center",
    )

    ax_bg = fig.add_axes([0.0, 0.0, 1.0, 1.0], zorder=0)
    ax_bg.set_xlim(0.0, 1.0)
    ax_bg.set_ylim(0.0, 1.0)
    ax_bg.axis("off")

    # -------------------------------------------------------------------------
    # Three Equal-Width Parallel Panel Cards (A, B, C)
    # -------------------------------------------------------------------------
    y_card = 0.016
    h_card = 0.880
    x1, w1 = 0.010, 0.318
    x2, w2 = 0.341, 0.318
    x3, w3 = 0.672, 0.318

    hbar_h = 0.144
    hbar_bot = y_card + h_card - hbar_h
    badge_y = hbar_bot + hbar_h / 2.0
    row1_y = hbar_bot + 0.106
    sub1_y = hbar_bot + 0.056
    sub2_y = hbar_bot + 0.024

    y_box = 0.026
    h_box = 0.200
    dy_line = 0.032

    panels_spec = [
        (
            x1, w1, "A",
            r"\textbf{Conductive state}",
            (
                r"\textbf{Temperature difference}",
                r"\textbf{below onset threshold}",
            ),
            BLUE_ACCENT, BLUE_LIGHT, BLUE_BORDER,
            [
                r"\textbf{Heat transfers purely by}",
                r"\textbf{conduction; the fluid remains}",
                r"\textbf{motionless with a linear}",
                r"\textbf{vertical temperature gradient.}",
            ],
        ),
        (
            x2, w2, "B",
            r"\textbf{Convective state}",
            (
                r"\textbf{Temperature difference}",
                r"\textbf{above onset threshold}",
            ),
            TEAL_ACCENT, TEAL_LIGHT, TEAL_BORDER,
            [
                r"\textbf{Warm fluid rises and cool fluid}",
                r"\textbf{sinks, forming rolls whose}",
                r"\textbf{evolution is tracked by spatial}",
                r"\textbf{mode amplitudes }$\boldsymbol{x}$\textbf{, }$\boldsymbol{y}$\textbf{, and }$\boldsymbol{z}$\textbf{.}",
            ],
        ),
        (
            x3, w3, "C",
            r"\textbf{Lorenz’s reduced model}",
            (
                r"\textbf{Coupled ODEs and}",
                r"\textbf{dimensionless parameters}",
            ),
            PURPLE_ACCENT, PURPLE_LIGHT, PURPLE_BORDER,
            [
                r"\textbf{The three coupled equations}",
                r"\textbf{describe convection onset and,}",
                r"\textbf{via nonlinear coupling (}$\boldsymbol{xz}$\textbf{, }$\boldsymbol{xy}$\textbf{),}",
                r"\textbf{can produce chaotic motion for}",
                r"\textbf{suitable parameter values.}",
            ],
        ),
    ]

    for px, pw, letter, title, sub_lines, acc_color, bg_tint, bdr_color, box_lines in panels_spec:
        # Card container
        ax_bg.add_patch(patches.FancyBboxPatch(
            (px, y_card), pw, h_card,
            boxstyle="round,pad=0.0,rounding_size=0.014",
            facecolor=BG_CARD, edgecolor=BORDER_CARD, linewidth=1.4, zorder=1,
        ))
        # Header band
        ax_bg.add_patch(patches.FancyBboxPatch(
            (px, hbar_bot), pw, hbar_h,
            boxstyle="round,pad=0.0,rounding_size=0.014",
            facecolor=bg_tint, edgecolor=bdr_color, linewidth=1.2, zorder=2,
        ))

        badge_d = 0.041
        badge_x = px + 0.026
        r_x = (badge_d / 2.0) * (fig_h / fig_w)
        ax_bg.add_patch(patches.Ellipse(
            (badge_x, row1_y), width=2.0 * r_x, height=badge_d,
            facecolor=acc_color, edgecolor="none", zorder=3,
        ))
        ax_bg.text(
            badge_x, row1_y, rf"\textbf{{{letter}}}",
            fontsize=20.0, color="#ffffff",
            ha="center", va="center", zorder=4,
        )

        # Row 1: Single-line title aligned beside circular badge across A, B, C
        ax_bg.text(
            badge_x + 0.020, row1_y, title,
            fontsize=22.5, color=NAVY, ha="left", va="center", zorder=4,
        )
        # Rows 2-3: 23 pt 2-line subtitle left-aligned cleanly under circular badge
        sub_x = badge_x - r_x
        ax_bg.text(
            sub_x, sub1_y, sub_lines[0],
            fontsize=23.0, color=MUTED_SLATE, ha="left", va="center", zorder=4,
        )
        ax_bg.text(
            sub_x, sub2_y, sub_lines[1],
            fontsize=23.0, color=MUTED_SLATE, ha="left", va="center", zorder=4,
        )

        # Bottom summary box (19.0 pt with explicit per-line vertical coordinates)
        ax_bg.add_patch(patches.FancyBboxPatch(
            (px + 0.008, y_box), pw - 0.016, h_box,
            boxstyle="round,pad=0.0,rounding_size=0.014",
            facecolor=BG_BOX, edgecolor=bdr_color, linewidth=1.3, zorder=3,
        ))
        n_lines = len(box_lines)
        y_mid = y_box + h_box / 2.0
        for i, line in enumerate(box_lines):
            ly = y_mid + ((n_lines - 1) / 2.0 - i) * dy_line
            ax_bg.text(
                px + pw / 2.0, ly, line,
                fontsize=19.0, color=DARK_SLATE,
                ha="center", va="center", zorder=4,
            )

    # Progression arrows between panel headers (A -> B -> C)
    for gap_x0, gap_x1 in ((x1 + w1 + 0.002, x2 - 0.002), (x2 + w2 + 0.002, x3 - 0.002)):
        ax_bg.add_patch(patches.FancyArrowPatch(
            (gap_x0, badge_y), (gap_x1, badge_y),
            arrowstyle="-|>,head_length=6.5,head_width=4.2",
            color="#64748b", linewidth=2.0, zorder=5,
        ))

    cmap = make_thermal_cmap()

    # =========================================================================
    # PANEL A — Conductive state (rho < 1)
    # =========================================================================
    ax_bg.add_patch(patches.FancyBboxPatch(
        (x1 + 0.012, 0.700), w1 - 0.024, 0.042,
        boxstyle="round,pad=0.0,rounding_size=0.010",
        facecolor=BLUE_LIGHT, edgecolor=BLUE_BORDER, linewidth=1.1, zorder=3,
    ))
    ax_bg.text(
        x1 + w1 / 2.0, 0.721,
        r"\textbf{Subcritical: }$\boldsymbol{\rho < 1}$\textbf{\ \ (threshold }$\boldsymbol{\rho = 1}$\textbf{)}",
        fontsize=16.2, color="#1e3a8a",
        ha="center", va="center", zorder=4,
    )

    # Fluid layer cross-section (Panel A)
    ax_fa = fig.add_axes([x1 + 0.015, 0.448, w1 - 0.030, 0.244], zorder=5)
    ax_fa.set_xlim(-0.04, 2.04)
    ax_fa.set_ylim(-0.28, 1.26)
    ax_fa.axis("off")

    xi = np.linspace(0.0, 2.0, 320)
    ze = np.linspace(0.0, 1.0, 180)
    XI, ZE = np.meshgrid(xi, ze)
    T_a = 1.0 - ZE
    ax_fa.imshow(
        T_a, extent=[0.0, 2.0, 0.0, 1.0], origin="lower",
        cmap=cmap, vmin=0.0, vmax=1.0, aspect="auto", zorder=2,
    )
    for iso_z in (0.25, 0.50, 0.75):
        ax_fa.plot([0.02, 1.98], [iso_z, iso_z], color="#ffffff", lw=1.1, ls=":", alpha=0.80, zorder=3)

    for ax_x in (0.11, 0.41, 1.59, 1.89):
        ax_fa.add_patch(patches.FancyArrowPatch(
            (ax_x, 0.09), (ax_x, 0.91),
            arrowstyle="-|>,head_length=7.0,head_width=4.6",
            color="#9a3412", linewidth=2.2, zorder=5,
        ))
    ax_fa.text(
        0.26, 0.26,
        r"\begin{tabular}{@{}c@{}}\textbf{Heat}\\[-1pt]\textbf{flux}\end{tabular}",
        fontsize=14.2, color="#7c2d12",
        ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.20", facecolor="#ffffff", edgecolor="#fdba74", alpha=0.95, lw=1.0),
        zorder=8,
    )

    ax_fa.text(
        1.00, 0.52,
        r"\begin{tabular}{@{}c@{}}\textbf{Heat transfer by conduction}\\[-1pt]\textbf{(no fluid circulation)}\end{tabular}",
        fontsize=14.4, color=NAVY,
        ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#ffffff", edgecolor="#94a3b8", alpha=0.96, lw=1.2),
        zorder=9,
    )
    draw_plates(ax_fa, show_heat_arrows=True)

    # Panel A vertical temperature profile inset
    ax_pa = fig.add_axes([x1 + 0.056, 0.254, w1 - 0.086, 0.150], zorder=5)
    draw_temp_profile_inset(ax_pa, convective=False)

    # =========================================================================
    # PANEL B — Convective state (rho > 1)
    # =========================================================================
    ax_bg.add_patch(patches.FancyBboxPatch(
        (x2 + 0.012, 0.700), w2 - 0.024, 0.042,
        boxstyle="round,pad=0.0,rounding_size=0.010",
        facecolor=TEAL_LIGHT, edgecolor=TEAL_BORDER, linewidth=1.1, zorder=3,
    ))
    ax_bg.text(
        x2 + w2 / 2.0, 0.721,
        r"\textbf{Supercritical: }$\boldsymbol{\rho > 1}$\textbf{\ \ (modes }$\boldsymbol{x, y, z}$\textbf{)}",
        fontsize=16.2, color=TEAL_DARK,
        ha="center", va="center", zorder=4,
    )

    # Fluid layer cross-section (Panel B) — exact Saltzman-Lorenz spatial modes
    ax_fb = fig.add_axes([x2 + 0.015, 0.448, w2 - 0.030, 0.244], zorder=5)
    ax_fb.set_xlim(-0.04, 2.04)
    ax_fb.set_ylim(-0.28, 1.26)
    ax_fb.axis("off")

    T_b = (1.0 - ZE) + 0.34 * (-np.cos(np.pi * XI)) * np.sin(np.pi * ZE) - 0.11 * np.sin(2.0 * np.pi * ZE)
    T_b = np.clip(T_b, 0.0, 1.0)
    ax_fb.imshow(
        T_b, extent=[0.0, 2.0, 0.0, 1.0], origin="lower",
        cmap=cmap, vmin=0.0, vmax=1.0, aspect="auto", zorder=2,
    )

    PSI = -np.sin(np.pi * XI) * np.sin(np.pi * ZE)
    levels = [-0.82, -0.55, -0.28, 0.28, 0.55, 0.82]
    cs = ax_fb.contour(
        XI, ZE, PSI, levels=levels,
        colors="#1e293b", linewidths=1.55, linestyles="solid", alpha=0.80, zorder=4,
    )

    for level_idx, is_left in ((1, True), (4, False)):
        segs = cs.allsegs[level_idx]
        if not segs:
            continue
        seg = max(segs, key=len)
        xs_c, ys_c = seg[:, 0], seg[:, 1]
        area = 0.5 * np.sum(xs_c * np.roll(ys_c, -1) - np.roll(xs_c, -1) * ys_c)
        want_ccw = is_left
        rev = (area < 0) if want_ccw else (area > 0)
        idx_top = int(np.argmax(ys_c))
        idx_bot = int(np.argmin(ys_c))
        idx_in = int(np.argmax(xs_c)) if is_left else int(np.argmin(xs_c))
        idx_out = int(np.argmin(xs_c)) if is_left else int(np.argmax(xs_c))
        add_contour_arrow(ax_fb, xs_c, ys_c, idx_top, reverse=rev, color="#1e293b", lw=1.9)
        add_contour_arrow(ax_fb, xs_c, ys_c, idx_bot, reverse=rev, color="#1e293b", lw=1.9)
        add_contour_arrow(ax_fb, xs_c, ys_c, idx_in, reverse=rev, color="#b91c1c", lw=2.2, head_l=8.0, head_w=5.4)
        add_contour_arrow(ax_fb, xs_c, ys_c, idx_out, reverse=rev, color="#1d4ed8", lw=2.2, head_l=8.0, head_w=5.4)

    ax_fb.add_patch(patches.FancyArrowPatch(
        (1.00, 0.12), (1.00, 0.70),
        arrowstyle="-|>,head_length=8.0,head_width=5.4",
        color="#b91c1c", linewidth=2.6, zorder=6,
    ))
    for sx in (0.07, 1.93):
        ax_fb.add_patch(patches.FancyArrowPatch(
            (sx, 0.72), (sx, 0.14),
            arrowstyle="-|>,head_length=7.0,head_width=4.8",
            color="#1d4ed8", linewidth=2.2, zorder=6,
        ))

    # Crisp plume labels with opaque white bbox masks (avoids usetex path_effects crash)
    ax_fb.text(
        1.00, 0.955,
        r"\begin{tabular}{@{}c@{}}\textbf{Warm}\\[-1.5pt]\textbf{rising}\end{tabular}",
        fontsize=13.6, color="#991b1b",
        ha="center", va="top", bbox=halo_bbox, zorder=9,
    )
    ax_fb.text(
        1.945, 0.955,
        r"\begin{tabular}{@{}r@{}}\textbf{Cool}\\[-1.5pt]\textbf{sinking}\end{tabular}",
        fontsize=13.6, color="#1e3a8a",
        ha="right", va="top", bbox=halo_bbox, zorder=9,
    )

    ax_fb.text(
        0.50, 0.49,
        r"\begin{tabular}{@{}c@{}}$\boldsymbol{x}$\textbf{: circulation}\\[-1pt]\textbf{mode}\end{tabular}",
        fontsize=13.8, color=NAVY,
        ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.26", facecolor="#ffffff", edgecolor="#0f766e", alpha=0.96, lw=1.2),
        zorder=10,
    )
    ax_fb.annotate(
        "", xy=(0.50, 0.80), xytext=(0.50, 0.65),
        arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.28", color="#0f766e", lw=1.6),
        zorder=10,
    )

    ax_fb.text(
        1.48, 0.48,
        r"\begin{tabular}{@{}c@{}}$\boldsymbol{y}$\textbf{: horizontal}\\[-1pt]$\boldsymbol{\Delta T}$\textbf{ mode}\end{tabular}",
        fontsize=13.8, color="#9a3412",
        ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.26", facecolor="#ffffff", edgecolor="#ea580c", alpha=0.96, lw=1.2),
        zorder=10,
    )
    # White backing arrow + foreground orange arrow (avoids path_effects under usetex)
    ax_fb.add_patch(patches.FancyArrowPatch(
        (1.06, 0.21), (1.88, 0.21),
        arrowstyle="<|-|>,head_length=6.4,head_width=4.0",
        color="#ffffff", linewidth=4.8, alpha=0.90, zorder=9,
    ))
    ax_fb.add_patch(patches.FancyArrowPatch(
        (1.06, 0.21), (1.88, 0.21),
        arrowstyle="<|-|>,head_length=6.2,head_width=3.8",
        color="#c2410c", linewidth=2.2, zorder=10,
    ))

    draw_plates(ax_fb, show_heat_arrows=True)

    # Panel B vertical temperature profile inset (shows z mode distortion)
    ax_pb = fig.add_axes([x2 + 0.056, 0.254, w2 - 0.086, 0.150], zorder=5)
    draw_temp_profile_inset(ax_pb, convective=True)

    # =========================================================================
    # PANEL C — Lorenz's reduced model (ODEs, mode variables, parameters)
    # =========================================================================
    cx_pad = 0.011
    c_left = x3 + cx_pad
    c_w = w3 - 2.0 * cx_pad

    # --- Sub-card 1: Lorenz differential equations ---
    eq_y, eq_h = 0.598, 0.144
    ax_bg.add_patch(patches.FancyBboxPatch(
        (c_left, eq_y), c_w, eq_h,
        boxstyle="round,pad=0.0,rounding_size=0.012",
        facecolor="#ffffff", edgecolor=PURPLE_BORDER, linewidth=1.4, zorder=3,
    ))
    ax_bg.text(
        c_left + 0.013, eq_y + eq_h - 0.017,
        r"\textbf{LORENZ EQUATIONS}",
        fontsize=14.0, color=PURPLE_DARK, ha="left", va="center", zorder=4,
    )

    x_eq = x3 + w3 * 0.345
    ode_rows = [
        (eq_y + 0.092, r"$\dot{x}$", r"$\sigma(y - x)$"),
        (eq_y + 0.056, r"$\dot{y}$", r"$x(\rho - z) - y$"),
        (eq_y + 0.020, r"$\dot{z}$", r"$xy - \beta z$"),
    ]
    for ry, lhs, rhs in ode_rows:
        ax_bg.text(x_eq - 0.013, ry, lhs, fontsize=21.5, color=NAVY, ha="right", va="center", zorder=5)
        ax_bg.text(x_eq, ry, r"$=$", fontsize=21.5, color=NAVY, ha="center", va="center", zorder=5)
        ax_bg.text(x_eq + 0.013, ry, rhs, fontsize=21.5, color=NAVY, ha="left", va="center", zorder=5)

    # --- Sub-card 2: State variables (spatial mode amplitudes) ---
    sv_y, sv_h = 0.448, 0.140
    ax_bg.add_patch(patches.FancyBboxPatch(
        (c_left, sv_y), c_w, sv_h,
        boxstyle="round,pad=0.0,rounding_size=0.012",
        facecolor="#ffffff", edgecolor=TEAL_BORDER, linewidth=1.3, zorder=3,
    ))
    ax_bg.text(
        c_left + 0.013, sv_y + sv_h - 0.017,
        r"\textbf{STATE VARIABLES (MODE AMPLITUDES)}",
        fontsize=13.4, color=TEAL_DARK, ha="left", va="center", zorder=4,
    )
    sv_rows = [
        (sv_y + 0.095, r"$\boldsymbol{x}$", [r"\textbf{Convective circulation intensity}"]),
        (sv_y + 0.064, r"$\boldsymbol{y}$", [r"\textbf{Horizontal temperature contrast}"]),
        (sv_y + 0.026, r"$\boldsymbol{z}$", [r"\textbf{Amplitude of vertical}", r"\textbf{temperature-profile distortion}"]),
    ]
    for ry, sym, lines in sv_rows:
        ax_bg.add_patch(patches.FancyBboxPatch(
            (c_left + 0.010, ry - 0.0115), 0.025, 0.023,
            boxstyle="round,pad=0.0,rounding_size=0.005",
            facecolor=TEAL_LIGHT, edgecolor=TEAL_BORDER, linewidth=1.0, zorder=4,
        ))
        ax_bg.text(
            c_left + 0.0225, ry, sym,
            fontsize=16.5, color=TEAL_DARK, ha="center", va="center", zorder=5,
        )
        if len(lines) == 1:
            ax_bg.text(
                c_left + 0.043, ry, lines[0],
                fontsize=15.6, color=DARK_SLATE, ha="left", va="center", zorder=5,
            )
        else:
            ax_bg.text(
                c_left + 0.043, ry + 0.010, lines[0],
                fontsize=15.2, color=DARK_SLATE, ha="left", va="center", zorder=5,
            )
            ax_bg.text(
                c_left + 0.043, ry - 0.011, lines[1],
                fontsize=15.2, color=DARK_SLATE, ha="left", va="center", zorder=5,
            )

    # --- Sub-card 3: Dimensionless parameters ---
    pm_y, pm_h = 0.236, 0.204
    ax_bg.add_patch(patches.FancyBboxPatch(
        (c_left, pm_y), c_w, pm_h,
        boxstyle="round,pad=0.0,rounding_size=0.012",
        facecolor="#ffffff", edgecolor=PURPLE_BORDER, linewidth=1.3, zorder=3,
    ))
    ax_bg.text(
        c_left + 0.013, pm_y + pm_h - 0.015,
        r"\textbf{DIMENSIONLESS PARAMETERS}",
        fontsize=13.4, color=PURPLE_DARK, ha="left", va="center", zorder=4,
    )

    param_rows = [
        (
            pm_y + 0.143,
            r"$\sigma = \dfrac{\nu}{\kappa}$",
            r"\textbf{Prandtl number}",
            [r"kinematic viscosity $\nu$ /", r"thermal diffusivity $\kappa$"],
            0.000,
        ),
        (
            pm_y + 0.086,
            r"$\rho = \dfrac{\mathrm{Ra}}{\mathrm{Ra}_c}$",
            r"\textbf{Normalized Rayleigh number}",
            [r"Rayleigh number $\mathrm{Ra}$ / onset $\mathrm{Ra}_c$"],
            0.000,
        ),
        (
            pm_y + 0.034,
            r"$\beta$",
            r"\textbf{Roll geometry}",
            [r"parameter determined by the", r"aspect ratio of the convection rolls"],
            0.000,
        ),
    ]
    pill_x0 = c_left + 0.009
    pill_w = 0.068
    text_left_x = pill_x0 + pill_w + 0.010
    for ry, formula, label, detail_lines, y_nudge in param_rows:
        has_frac = "dfrac" in formula
        pill_h = 0.048 if has_frac else 0.036
        ax_bg.add_patch(patches.FancyBboxPatch(
            (pill_x0, ry - pill_h / 2.0), pill_w, pill_h,
            boxstyle="round,pad=0.0,rounding_size=0.006",
            facecolor=PURPLE_LIGHT, edgecolor=PURPLE_BORDER, linewidth=1.0, zorder=4,
        ))
        ax_bg.text(
            pill_x0 + pill_w / 2.0,
            ry + y_nudge,
            formula,
            fontsize=15.0 if has_frac else 18.6,
            color=NAVY,
            ha="center",
            va="center",
            zorder=5,
        )
        if len(detail_lines) == 2:
            ax_bg.text(
                text_left_x, ry + 0.017, label,
                fontsize=15.4, color=NAVY, ha="left", va="center", zorder=5,
            )
            ax_bg.text(
                text_left_x, ry - 0.002, detail_lines[0],
                fontsize=14.4, color=DARK_SLATE, ha="left", va="center", zorder=5,
            )
            ax_bg.text(
                text_left_x, ry - 0.019, detail_lines[1],
                fontsize=14.4, color=DARK_SLATE, ha="left", va="center", zorder=5,
            )
        else:
            ax_bg.text(
                text_left_x, ry + 0.010, label,
                fontsize=15.4, color=NAVY, ha="left", va="center", zorder=5,
            )
            ax_bg.text(
                text_left_x, ry - 0.011, detail_lines[0],
                fontsize=14.4, color=DARK_SLATE, ha="left", va="center", zorder=5,
            )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=200)
    plt.close(fig)
    print(f"Saved {out_path}")


if __name__ == "__main__":
    create_figure()
