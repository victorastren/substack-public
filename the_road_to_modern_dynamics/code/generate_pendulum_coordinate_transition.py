#!/usr/bin/env python3
"""
Generate publication-quality editorial infographic:
"From Cartesian Coordinates & Constraints to Generalized Coordinates"
Pedagogical comparison for the simple pendulum:
Panel 1: Cartesian formulation (x, y) with constraint circle x^2 + y^2 = l^2 and tension T
Panel 2: Generalized coordinate formulation (theta) with automatic constraint satisfaction
"""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OUT = SCRIPT_DIR.parent / "images" / "pendulum_coordinate_transition.png"


def create_figure(output_path=None):
    if output_path is None:
        output_path = DEFAULT_OUT
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Compact width (17.6 in) with generous height (12.0 in) maximizes
    # apparent font size when scaled down to Substack's column width.
    fig_w = 17.6
    fig_h = 12.0
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=220, facecolor='#ffffff')

    # Color Palette matching publication standards
    NAVY = '#0f172a'
    DARK_SLATE = '#1e293b'
    SLATE = '#475569'
    LIGHT_SLATE = '#94a3b8'
    BLUE = '#2563eb'
    RED = '#dc2626'
    EMERALD = '#059669'
    PURPLE = '#7c3aed'
    CARD_BG = '#f8fafc'
    BORDER_COLOR = '#cbd5e1'
    HIGHLIGHT_BG = '#ffffff'

    # Title badge
    fig.text(0.5, 0.950,
             "The Pendulum: Cartesian Coordinates and One Degree of Freedom",
             fontsize=26, weight='bold', color=NAVY, ha='center', va='center',
             bbox=dict(boxstyle="round,pad=0.42,rounding_size=0.28",
                       facecolor=CARD_BG, edgecolor=BORDER_COLOR, lw=1.5))

    w_card = 0.468
    h_card = 0.872
    y_card = 0.025
    x1 = 0.022
    x2 = 0.510

    ax1 = fig.add_axes([x1, y_card, w_card, h_card])
    ax2 = fig.add_axes([x2, y_card, w_card, h_card])

    # Coordinate system setup: pivot shifted slightly right for generous left inset space
    px0 = 0.22
    py0 = 0.36
    theta_deg = 36
    theta_rad = np.radians(theta_deg)
    l_len = 1.08
    bx = px0 + l_len * np.sin(theta_rad)
    by = py0 - l_len * np.cos(theta_rad)

    for ax in (ax1, ax2):
        ax.set_facecolor(CARD_BG)
        ax.axis('off')
        ax.set_xlim(-1.68, 1.68)
        ax.set_ylim(-2.18, 1.48)
        # Outer card frame
        rect = patches.FancyBboxPatch((-1.62, -2.09), 3.24, 3.51,
                                      boxstyle="round,pad=0.03,rounding_size=0.14",
                                      facecolor=CARD_BG, edgecolor=BORDER_COLOR,
                                      lw=1.6, zorder=0)
        ax.add_patch(rect)

    # Shared label anchor along rod (right side)
    mid_rx = px0 + (bx - px0) * 0.50 + 0.09
    mid_ry = py0 + (by - py0) * 0.50 + 0.04

    # =============================================================
    # PANEL 1: CARTESIAN FORMULATION
    # =============================================================
    ax1.text(0, 1.29, "1. Cartesian Coordinates & Constraint",
             fontsize=22, weight='bold', color=NAVY, ha='center', va='center')
    ax1.text(0, 0.99,
             r"Two coordinates $(x, y)$ constrained by $x^2 + y^2 = l^2$" "\n"
             r"Tension $T$ is an unknown constraint force",
             fontsize=18.5, weight='bold', color=DARK_SLATE, ha='center', va='center', linespacing=1.32)

    # Cartesian Axes at Origin (px0, py0)
    ax1.annotate('', xy=(1.46, py0), xytext=(-0.44, py0),
                 arrowprops=dict(arrowstyle="->", color=LIGHT_SLATE, lw=1.8))
    ax1.text(1.51, py0, "$x$", fontsize=18, weight='bold', color=DARK_SLATE, va='center')

    ax1.annotate('', xy=(px0, py0 + 0.24), xytext=(px0, by - 0.42),
                 arrowprops=dict(arrowstyle="->", color=LIGHT_SLATE, lw=1.8))
    ax1.text(px0, py0 + 0.30, "$y$", fontsize=18, weight='bold', color=DARK_SLATE, ha='center')
    ax1.text(px0 - 0.10, py0 + 0.14, "Pivot $(0, 0)$", fontsize=15.0, color=DARK_SLATE, ha='right', weight='bold')

    # Constraint circle arc
    arc_angles = np.linspace(-np.radians(56), np.radians(64), 100)
    arc_x = px0 + l_len * np.sin(arc_angles)
    arc_y = py0 - l_len * np.cos(arc_angles)
    ax1.plot(arc_x, arc_y, '--', color='#94a3b8', lw=1.8, zorder=1)

    # Constraint Callout Badge (prominent 18pt font, wrapped cleanly like Panel 2)
    ax1.text(-1.50, -0.44,
             "Cartesian\n"
             "Description\n"
             r"Coordinates $(x, y)$" "\n"
             "plus constraint:\n"
             r"$x^2 + y^2 = l^2$",
             fontsize=18.0, color=DARK_SLATE, va='center', ha='left', weight='bold', linespacing=1.28,
             bbox=dict(boxstyle="round,pad=0.28", facecolor='#ffffff', edgecolor='#cbd5e1', lw=1.4),
             zorder=4)

    # Projection lines to x and y axes
    ax1.plot([bx, bx], [py0, by], ':', color=SLATE, lw=1.6)
    ax1.plot([px0, bx], [by, by], ':', color=SLATE, lw=1.6)
    ax1.plot(bx, py0, 's', color=SLATE, markersize=5.5)
    ax1.plot(px0, by, 's', color=SLATE, markersize=5.5)
    ax1.text(bx, py0 + 0.08, "$x$", fontsize=17.0, color=DARK_SLATE, ha='center', weight='bold')
    ax1.text(px0 - 0.09, by, "$y$", fontsize=17.0, color=DARK_SLATE, ha='right', va='center', weight='bold')

    # Ceiling mount
    ax1.plot([px0 - 0.34, px0 + 0.34], [py0, py0], color=DARK_SLATE, lw=2.6, zorder=3)
    for hx in np.linspace(px0 - 0.29, px0 + 0.29, 7):
        ax1.plot([hx, hx + 0.06], [py0, py0 + 0.08], color=DARK_SLATE, lw=1.6, zorder=3)

    # Rod
    ax1.plot([px0, bx], [py0, by], color=DARK_SLATE, lw=3.8, zorder=2)
    ax1.plot(px0, py0, 'o', color=DARK_SLATE, markersize=8.5, zorder=4)

    # Fixed length label l
    ax1.text(mid_rx, mid_ry, r"Length $l$", fontsize=16.0, weight='bold', color=DARK_SLATE)

    # Bob (with white m drawn above force vector tails)
    bob_r = 0.135
    bob1 = patches.Circle((bx, by), bob_r, facecolor=BLUE, edgecolor=DARK_SLATE, lw=2.1, zorder=5)
    ax1.add_patch(bob1)
    ax1.text(bx, by, "$m$", fontsize=16.0, weight='bold', color='#ffffff', ha='center', va='center', zorder=8)
    ax1.text(bx + 0.18, by + 0.04, "$(x, y)$", fontsize=17.0, weight='bold', color=BLUE)

    # Force Vectors on Bob (start at bob perimeter):
    # 1. Tension T
    t_len = 0.44
    t_start_x = bx - bob_r * np.sin(theta_rad)
    t_start_y = by + bob_r * np.cos(theta_rad)
    t_end_x = bx - (bob_r + t_len) * np.sin(theta_rad)
    t_end_y = by + (bob_r + t_len) * np.cos(theta_rad)
    ax1.annotate('', xy=(t_end_x, t_end_y), xytext=(t_start_x, t_start_y),
                 arrowprops=dict(arrowstyle="->", color=RED, lw=3.1, mutation_scale=18), zorder=7)
    ax1.text(t_start_x - 0.50 * t_len * np.sin(theta_rad) - 0.11,
             t_start_y + 0.50 * t_len * np.cos(theta_rad),
             r"Tension $\mathbf{T}$" "\n(Constraint force)",
             fontsize=15.0, weight='bold', color=RED, ha='right', va='center', linespacing=1.20,
             zorder=8)

    # 2. Gravity F_g = m g
    g_len = 0.30
    ax1.annotate('', xy=(bx, by - bob_r - g_len), xytext=(bx, by - bob_r),
                 arrowprops=dict(arrowstyle="->", color=PURPLE, lw=3.1, mutation_scale=18), zorder=7)
    ax1.text(bx + 0.17, by - bob_r - g_len * 0.45, r"Gravity" "\n" r"$\mathbf{F}_g = m\,\mathbf{g}$",
             fontsize=15.5, weight='bold', color=PURPLE, va='center', linespacing=1.20)

    # Summary box Panel 1 (large, ultra-legible bullets)
    rect_box1 = patches.FancyBboxPatch((-1.55, -2.03), 3.10, 0.99,
                                       boxstyle="round,pad=0.02,rounding_size=0.09",
                                       facecolor=HIGHLIGHT_BG, edgecolor='#fca5a5',
                                       lw=1.6, zorder=3)
    ax1.add_patch(rect_box1)
    ax1.text(0, -1.17, "Cartesian Description",
             fontsize=22.0, color=DARK_SLATE, ha='center', va='center', weight='bold', zorder=4)
    bullets1 = (
        r"$\bullet$ 2 Coordinates: $x(t),\; y(t)$ subject" "\n"
        r"$\phantom{\bullet\ }$to constraint" "\n"
        r"$\bullet$ 1 Algebraic constraint: $x^2 + y^2 = l^2$" "\n"
        r"$\bullet$ Tension $\mathbf{T}$ must be solved as an" "\n"
        r"$\phantom{\bullet\ }$unknown reaction force"
    )
    ax1.text(-1.46, -1.30, bullets1, fontsize=20.0, color=DARK_SLATE, ha='left', va='top',
             linespacing=1.24, zorder=4)

    # =============================================================
    # PANEL 2: SINGLE ANGULAR COORDINATE
    # =============================================================
    ax2.text(0, 1.29, r"2. Single Angular Coordinate $\theta$",
             fontsize=22, weight='bold', color=NAVY, ha='center', va='center')
    ax2.text(0, 0.97,
             r"Single angular coordinate $\theta$ specifies" "\n"
             r"configuration; one degree of freedom:" "\n"
             r"constraint automatically satisfied",
             fontsize=18.5, weight='bold', color=DARK_SLATE, ha='center', va='center', linespacing=1.26)

    # Ceiling mount
    ax2.plot([px0 - 0.34, px0 + 0.34], [py0, py0], color=DARK_SLATE, lw=2.6, zorder=3)
    for hx in np.linspace(px0 - 0.29, px0 + 0.29, 7):
        ax2.plot([hx, hx + 0.06], [py0, py0 + 0.08], color=DARK_SLATE, lw=1.6, zorder=3)

    # Downward vertical reference line
    ax2.plot([px0, px0], [py0, by - 0.36], '--', color=LIGHT_SLATE, lw=1.8, zorder=1)
    ax2.text(px0 - 0.09, py0 - 0.42, r"Vertical" "\n" r"$\theta = 0$",
             fontsize=15.0, color=SLATE, ha='right', va='center', linespacing=1.20, weight='bold')

    # Angle theta arc
    r_arc = 0.42
    arc_th = np.linspace(-np.pi / 2, -np.pi / 2 + theta_rad, 40)
    ax2.plot(px0 + r_arc * np.cos(arc_th), py0 + r_arc * np.sin(arc_th), color=BLUE, lw=2.5, zorder=2)
    arrow_th = -np.pi / 2 + theta_rad
    ax2.annotate('', xy=(px0 + r_arc * np.cos(arrow_th), py0 + r_arc * np.sin(arrow_th)),
                 xytext=(px0 + r_arc * np.cos(arrow_th - 0.08), py0 + r_arc * np.sin(arrow_th - 0.08)),
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=2.5, mutation_scale=15))

    # Angle theta label
    ax2.text(px0 + 0.34, 0.14, r"Angle $\theta$", fontsize=17.0, weight='bold', color=BLUE, va='center')

    # Rod
    ax2.plot([px0, bx], [py0, by], color=DARK_SLATE, lw=3.8, zorder=2)
    ax2.plot(px0, py0, 'o', color=DARK_SLATE, markersize=8.5, zorder=4)

    # Fixed length label l
    ax2.text(mid_rx + 0.02, mid_ry, r"Length $l$", fontsize=16.0, weight='bold', color=DARK_SLATE)

    # Trajectory arc
    arc_angles2 = np.linspace(-np.radians(56), np.radians(64), 100)
    arc_x2 = px0 + l_len * np.sin(arc_angles2)
    arc_y2 = py0 - l_len * np.cos(arc_angles2)
    ax2.plot(arc_x2, arc_y2, '--', color='#94a3b8', lw=1.8, zorder=1)

    # Bob
    bob2 = patches.Circle((bx, by), bob_r, facecolor=BLUE, edgecolor=DARK_SLATE, lw=2.1, zorder=5)
    ax2.add_patch(bob2)
    ax2.text(bx, by, "$m$", fontsize=16.0, weight='bold', color='#ffffff', ha='center', va='center', zorder=8)

    # Tangential restoring force F_theta = -mg sin(theta)
    ftan_len = 0.42
    ft_start_x = bx - bob_r * np.cos(theta_rad)
    ft_start_y = by - bob_r * np.sin(theta_rad)
    ft_end_x = bx - (bob_r + ftan_len) * np.cos(theta_rad)
    ft_end_y = by - (bob_r + ftan_len) * np.sin(theta_rad)
    ax2.annotate('', xy=(ft_end_x, ft_end_y), xytext=(ft_start_x, ft_start_y),
                 arrowprops=dict(arrowstyle="->", color=EMERALD, lw=3.1, mutation_scale=18), zorder=7)
    ax2.text(ft_end_x - 0.08, ft_end_y - 0.02,
             "Tangential restoring force:\n" r"$F_\theta = -mg\,\sin\theta$",
             fontsize=16.0, weight='bold', color=EMERALD, ha='right', va='center', linespacing=1.22,
             bbox=dict(boxstyle="round,pad=0.25", facecolor='#ffffff', edgecolor='#a7f3d0', lw=1.3), zorder=8)

    # Gravity mg dashed vector
    g_len2 = 0.29
    ax2.annotate('', xy=(bx, by - bob_r - g_len2), xytext=(bx, by - bob_r),
                 arrowprops=dict(arrowstyle="->", color=PURPLE, lw=2.2, linestyle='--'), zorder=6)
    ax2.text(bx + 0.11, by - bob_r - g_len2 * 0.50, r"$m\,\mathbf{g}$",
             fontsize=17.0, color=PURPLE, weight='bold', va='center')

    # Direct Parameterization Badge (prominent 18pt font, cleanly wrapped inside left margin)
    ax2.text(-1.50, -0.44,
             "Single-Coordinate\n"
             "Description\n"
             r"Coordinate: $\theta$" "\n"
             "One degree of freedom",
             fontsize=18.0, color=DARK_SLATE, va='center', ha='left', weight='bold', linespacing=1.30,
             bbox=dict(boxstyle="round,pad=0.28", facecolor='#ffffff', edgecolor='#93c5fd', lw=1.4),
             zorder=4)

    # Summary box Panel 2 (large, ultra-legible bullets, preserving exact original wording)
    rect_box2 = patches.FancyBboxPatch((-1.55, -2.03), 3.10, 0.99,
                                       boxstyle="round,pad=0.02,rounding_size=0.09",
                                       facecolor=HIGHLIGHT_BG, edgecolor='#6ee7b7',
                                       lw=1.6, zorder=3)
    ax2.add_patch(rect_box2)
    ax2.text(0, -1.17, "Single-Coordinate Description",
             fontsize=22.0, color=DARK_SLATE, ha='center', va='center', weight='bold', zorder=4)
    bullets2 = (
        r"$\bullet$ 1 Independent coordinate: $\theta(t)$" "\n"
        r"$\phantom{\bullet\ }$(angle from vertical)" "\n"
        r"$\bullet$ Constraint $x^2 + y^2 = l^2$ automatically" "\n"
        r"$\phantom{\bullet\ }$satisfied" "\n"
        r"$\bullet$ The constraint force $\mathbf{T}$ need not be" "\n"
        r"$\phantom{\bullet\ }$determined for the equation governing $\theta(t)$"
    )
    ax2.text(-1.46, -1.29, bullets2, fontsize=19.2, color=DARK_SLATE, ha='left', va='top',
             linespacing=1.16, zorder=4)

    plt.savefig(output_path, dpi=220, bbox_inches='tight', pad_inches=0.35, facecolor='#ffffff')
    plt.close()
    print(f"[OK] Pendulum coordinate transition infographic generated at: {output_path}")
    return output_path


if __name__ == "__main__":
    create_figure()
