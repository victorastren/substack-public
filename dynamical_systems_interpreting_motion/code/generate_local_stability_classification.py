#!/usr/bin/env python3
"""
Generate publication-quality editorial infographics:
"Local Geometry Near Fixed Points: Classification of 2D Dynamical Systems"
Supports both the combined 2x2 grid and two landscape 1x2 Substack figures:
- local_stability_classification_1.png: Stable node (real < 0) & Saddle (opposite signs)
- local_stability_classification_2.png: Center (purely imaginary) & Stable spiral (complex, real < 0)
"""

from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OUT = SCRIPT_DIR.parent / "images" / "local_stability_classification.png"
DEFAULT_OUT_1 = SCRIPT_DIR.parent / "images" / "local_stability_classification_1.png"
DEFAULT_OUT_2 = SCRIPT_DIR.parent / "images" / "local_stability_classification_2.png"

TEX_RC = {
    "text.usetex": True,
    "text.latex.preamble": r"\usepackage{amsmath,amssymb}",
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica", "DejaVu Sans"],
}

# Color Palette matching editorial identity
NAVY = '#0f172a'
SLATE = '#334155'
LIGHT_SLATE = '#94a3b8'
BORDER_COLOR = '#cbd5e1'
CARD_BG = '#f8fafc'
PLOT_BG = '#ffffff'

BLUE = '#1d4ed8'
BLUE_DARK = '#1e40af'
RED = '#dc2626'
RED_DARK = '#991b1b'
EMERALD = '#047857'
PURPLE = '#7c3aed'

PILL_BG_BLUE = '#dbeafe'
PILL_BORDER_BLUE = '#60a5fa'
PILL_TEXT_BLUE = '#1e3a8a'

PILL_BG_RED = '#fee2e2'
PILL_BORDER_RED = '#f87171'
PILL_TEXT_RED = '#7f1d1d'

CARD_W_IN = 6.65
CARD_H_IN = 6.75
GAP_X_IN = 0.50
GAP_Y_IN = 0.44
PLOT_SIDE_IN = 4.35
PLOT_X_OFFSET_IN = (CARD_W_IN - PLOT_SIDE_IN) / 2.0
PLOT_Y_OFFSET_IN = 0.74


def _text_bbox():
    return dict(boxstyle="round,pad=0.25", facecolor='#ffffff', edgecolor='#cbd5e1', lw=0.9, alpha=0.95)


def _fp_label_bbox():
    return dict(boxstyle="round,pad=0.08", facecolor='#ffffff', edgecolor='none', alpha=0.88)


def _make_card_and_plot(fig, fig_w, fig_h, cx, cy):
    """Create a bordered card axis and an inner square phase-plane axis."""
    card_ax = fig.add_axes([cx / fig_w, cy / fig_h, CARD_W_IN / fig_w, CARD_H_IN / fig_h])
    card_ax.set_facecolor(CARD_BG)
    card_ax.set_xlim(0, CARD_W_IN)
    card_ax.set_ylim(0, CARD_H_IN)
    card_ax.set_xticks([])
    card_ax.set_yticks([])
    for sp in card_ax.spines.values():
        sp.set_color(BORDER_COLOR)
        sp.set_linewidth(1.3)

    px = cx + PLOT_X_OFFSET_IN
    py = cy + PLOT_Y_OFFSET_IN
    plot_ax = fig.add_axes([px / fig_w, py / fig_h, PLOT_SIDE_IN / fig_w, PLOT_SIDE_IN / fig_h])
    plot_ax.set_facecolor(PLOT_BG)
    plot_ax.set_xlim(-2.05, 2.05)
    plot_ax.set_ylim(-2.05, 2.05)
    plot_ax.set_aspect('equal')
    plot_ax.set_xticks([])
    plot_ax.set_yticks([])
    for sp in plot_ax.spines.values():
        sp.set_color(BORDER_COLOR)
        sp.set_linewidth(1.1)

    plot_ax.axhline(0, color=LIGHT_SLATE, lw=1.1, ls='--', alpha=0.70, zorder=1)
    plot_ax.axvline(0, color=LIGHT_SLATE, lw=1.1, ls='--', alpha=0.70, zorder=1)
    plot_ax.text(1.92, -0.18, r"$x_1$", fontsize=14.5, color=NAVY, ha='right', va='center',
                 bbox=dict(boxstyle="square,pad=0.10", facecolor='#ffffff', edgecolor='none', alpha=0.85), zorder=7)
    plot_ax.text(0.14, 1.92, r"$x_2$", fontsize=14.5, color=NAVY, ha='left', va='top',
                 bbox=dict(boxstyle="square,pad=0.10", facecolor='#ffffff', edgecolor='none', alpha=0.85), zorder=7)
    return card_ax, plot_ax


def _decorate_card(card_ax, title, formula, annotation, pendulum_note=None, emphasis=False):
    """Draw card header title, eigenvalue formula, optional pill badge, and footer caption."""
    card_ax.text(0.35, 6.26, rf"\textbf{{{title}}}", fontsize=17.5,
                 color=NAVY if not emphasis else RED_DARK, ha='left', va='center')
    card_ax.text(CARD_W_IN - 0.35, 6.26, formula, fontsize=16.5,
                 color=BLUE_DARK if not emphasis else RED_DARK, ha='right', va='center')

    if pendulum_note:
        pill_w = 5.40
        pill_h = 0.46
        pill_x = (CARD_W_IN - pill_w) / 2.0
        pill_y = 5.43
        pill = patches.FancyBboxPatch((pill_x, pill_y), pill_w, pill_h,
                                      boxstyle="round,pad=0.02,rounding_size=0.10",
                                      facecolor=PILL_BG_RED if emphasis else PILL_BG_BLUE,
                                      edgecolor=PILL_BORDER_RED if emphasis else PILL_BORDER_BLUE,
                                      lw=1.3, zorder=3)
        card_ax.add_patch(pill)
        card_ax.text(CARD_W_IN / 2.0, pill_y + pill_h / 2.0, rf"\textbf{{{pendulum_note}}}",
                     fontsize=13.0,
                     color=PILL_TEXT_RED if emphasis else PILL_TEXT_BLUE,
                     ha='center', va='center', zorder=4)

    card_ax.text(CARD_W_IN / 2.0, 0.37, annotation, fontsize=12.5,
                 color=NAVY, ha='center', va='center', linespacing=1.25)


def _draw_stable_node(card_ax, ax):
    _decorate_card(
        card_ax,
        title="Stable node",
        formula=r"$\lambda_1 < 0, \quad \lambda_2 < 0$",
        annotation=r"\textbf{Perturbations decay}" + "\n" + r"\textbf{without oscillation.}"
    )

    th1 = np.radians(18)
    v1 = np.array([np.cos(th1), np.sin(th1)])
    th2 = np.radians(128)
    v2 = np.array([np.cos(th2), np.sin(th2)])
    lam1 = -1.0
    lam2 = -3.2
    V_mat = np.column_stack([v1, v2])
    V_inv = np.linalg.inv(V_mat)

    t_span = np.linspace(-1.95, 1.95, 100)
    ax.plot(t_span * v1[0], t_span * v1[1], color=BLUE, lw=2.6, ls='-', alpha=0.95, zorder=3)
    ax.plot(t_span * v2[0], t_span * v2[1], color=PURPLE, lw=2.1, ls='--', alpha=0.85, zorder=3)

    for s in [-1.30, 1.30]:
        p_start = s * v1
        p_end = (s - 0.38 * np.sign(s)) * v1
        ax.annotate('', xy=p_end, xytext=p_start,
                    arrowprops=dict(arrowstyle="->,head_width=0.38,head_length=0.50", color=BLUE, lw=2.5), zorder=5)
    for s in [-1.40, 1.40]:
        p_start = s * v2
        p_end = (s - 0.40 * np.sign(s)) * v2
        ax.annotate('', xy=p_end, xytext=p_start,
                    arrowprops=dict(arrowstyle="->,head_width=0.34,head_length=0.46", color=PURPLE, lw=2.1), zorder=5)

    ax.text(1.62 * v1[0] + 0.08, 1.62 * v1[1] - 0.16, r"$\mathbf{v}_1$",
            fontsize=12.5, color=BLUE_DARK, bbox=_text_bbox(), zorder=6)
    ax.text(1.36 * v2[0] - 0.12, 1.36 * v2[1] + 0.10, r"$\mathbf{v}_2$",
            fontsize=12.5, color=PURPLE, bbox=_text_bbox(), zorder=6)

    t_node = np.linspace(0, 3.5, 200)
    for angle in np.linspace(0, 2 * np.pi, 16, endpoint=False):
        x0 = 1.90 * np.cos(angle)
        y0 = 1.90 * np.sin(angle)
        c = V_inv @ np.array([x0, y0])
        xs = c[0] * np.exp(lam1 * t_node) * v1[0] + c[1] * np.exp(lam2 * t_node) * v2[0]
        ys = c[0] * np.exp(lam1 * t_node) * v1[1] + c[1] * np.exp(lam2 * t_node) * v2[1]
        ax.plot(xs, ys, color=SLATE, lw=1.25, alpha=0.65, zorder=2)
        idx = 35
        ax.annotate('', xy=(xs[idx + 4], ys[idx + 4]), xytext=(xs[idx], ys[idx]),
                    arrowprops=dict(arrowstyle="->,head_width=0.20,head_length=0.28", color=SLATE, lw=1.2), zorder=4)

    ax.plot(0, 0, 'o', color=NAVY, markersize=9.0, markeredgecolor='#ffffff', markeredgewidth=2.0, zorder=10)
    ax.text(0.14, -0.25, r"$\mathbf{x}_*$", fontsize=13.0, color=NAVY, bbox=_fp_label_bbox(), zorder=10)


def _draw_saddle(card_ax, ax):
    _decorate_card(
        card_ax,
        title="Saddle",
        formula=r"$\lambda_1 < 0 < \lambda_2$",
        annotation=r"\textbf{Stable in one direction,}" + "\n" + r"\textbf{unstable in another.}",
        pendulum_note="Inverted equilibrium of the ideal pendulum",
        emphasis=True
    )

    th_s = np.radians(-35)
    v_s = np.array([np.cos(th_s), np.sin(th_s)])
    th_u = np.radians(45)
    v_u = np.array([np.cos(th_u), np.sin(th_u)])

    t_sep = np.linspace(-1.95, 1.95, 100)
    ax.plot(t_sep * v_s[0], t_sep * v_s[1], color=BLUE, lw=2.6, ls='-', alpha=0.95, zorder=4)
    ax.plot(t_sep * v_u[0], t_sep * v_u[1], color=RED, lw=2.6, ls='-', alpha=0.95, zorder=4)

    for s0, s1 in [(-1.40, -0.92), (1.40, 0.92)]:
        ax.annotate('', xy=s1 * v_s, xytext=s0 * v_s,
                    arrowprops=dict(arrowstyle="->,head_width=0.45,head_length=0.60", color=BLUE_DARK, lw=2.8), zorder=8)
    for s0, s1 in [(-0.80, -1.36), (0.80, 1.36)]:
        ax.annotate('', xy=s1 * v_u, xytext=s0 * v_u,
                    arrowprops=dict(arrowstyle="->,head_width=0.45,head_length=0.60", color=RED_DARK, lw=2.8), zorder=8)

    ax.text(0.35, 1.54, r"\textbf{Unstable direction}",
            fontsize=12.0, color=RED_DARK,
            bbox=dict(boxstyle="round,pad=0.25", facecolor='#ffffff', edgecolor='#fca5a5', lw=1.0, alpha=0.95),
            zorder=9)
    ax.text(0.90, -1.22, r"\textbf{Stable direction}",
            fontsize=12.0, color=BLUE_DARK,
            bbox=dict(boxstyle="round,pad=0.25", facecolor='#ffffff', edgecolor='#93c5fd', lw=1.0, alpha=0.95),
            zorder=9)

    t_hyp = np.linspace(-2.2, 2.2, 220)
    hyp_pairs = [
        (1.1, 0.16), (1.4, 0.42), (1.7, 0.80),
        (-1.1, 0.16), (-1.4, 0.42), (-1.7, 0.80),
        (1.1, -0.16), (1.4, -0.42), (1.7, -0.80),
        (-1.1, -0.16), (-1.4, -0.42), (-1.7, -0.80),
        (0.18, 1.2), (0.45, 1.5), (-0.18, 1.2), (-0.45, 1.5),
        (0.18, -1.2), (0.45, -1.5), (-0.18, -1.2), (-0.45, -1.5),
    ]
    for cs, cu in hyp_pairs:
        xs = cs * np.exp(-t_hyp) * v_s[0] + cu * np.exp(t_hyp) * v_u[0]
        ys = cs * np.exp(-t_hyp) * v_s[1] + cu * np.exp(t_hyp) * v_u[1]
        mask = (np.abs(xs) <= 1.95) & (np.abs(ys) <= 1.95)
        if np.any(mask):
            xs_m = xs[mask]
            ys_m = ys[mask]
            if len(xs_m) > 12:
                ax.plot(xs_m, ys_m, color=SLATE, lw=1.2, alpha=0.6, zorder=2)
                mid = len(xs_m) // 2
                ax.annotate('', xy=(xs_m[mid + 3], ys_m[mid + 3]), xytext=(xs_m[mid], ys_m[mid]),
                            arrowprops=dict(arrowstyle="->,head_width=0.18,head_length=0.25", color=SLATE, lw=1.2), zorder=4)

    ax.plot(0, 0, 'o', color=RED, markersize=9.0, markeredgecolor='#ffffff', markeredgewidth=2.0, zorder=10)
    ax.text(0.14, -0.25, r"$\mathbf{x}_*$", fontsize=13.0, color=RED, bbox=_fp_label_bbox(), zorder=10)


def _draw_center(card_ax, ax):
    _decorate_card(
        card_ax,
        title="Center",
        formula=r"$\lambda = \pm i\beta$",
        annotation=r"\textbf{Nearby trajectories form closed orbits}" + "\n" + r"\textbf{around the equilibrium.}",
        pendulum_note="Downward equilibrium of the ideal pendulum"
    )

    theta_circ = np.linspace(0, 2 * np.pi, 250)
    radii_a = [0.42, 0.82, 1.22, 1.62]
    aspect = 0.85

    for r in radii_a:
        rx = r
        ry = r * aspect
        xs = rx * np.cos(theta_circ)
        ys = -ry * np.sin(theta_circ)
        ax.plot(xs, ys, color=EMERALD, lw=1.6, alpha=0.9, zorder=3)

        for angle in [np.pi / 4, 5 * np.pi / 4]:
            x_arr = rx * np.cos(angle)
            y_arr = -ry * np.sin(angle)
            dx = 0.15 * np.sin(angle)
            dy = 0.15 * np.cos(angle)
            ax.annotate('', xy=(x_arr + dx, y_arr + dy), xytext=(x_arr - dx, y_arr - dy),
                        arrowprops=dict(arrowstyle="->,head_width=0.24,head_length=0.32", color=EMERALD, lw=1.6), zorder=5)

    ax.plot(0, 0, 'o', color=NAVY, markersize=9.0, markeredgecolor='#ffffff', markeredgewidth=2.0, zorder=10)
    ax.text(0.14, -0.24, r"$\mathbf{x}_*$", fontsize=13.0, color=NAVY, bbox=_fp_label_bbox(), zorder=10)


def _draw_stable_spiral(card_ax, ax):
    _decorate_card(
        card_ax,
        title="Stable spiral",
        formula=r"$\lambda = \alpha \pm i\beta, \quad \alpha < 0$",
        annotation=r"\textbf{Oscillations decay as trajectories}" + "\n" + r"\textbf{approach the fixed point.}"
    )

    alpha = -0.20
    beta = 1.65
    t_spiral = np.linspace(0, 9.5, 300)
    r0 = 1.88

    for th0 in [0, np.pi / 2, np.pi, 3 * np.pi / 2]:
        r_t = r0 * np.exp(alpha * t_spiral)
        th_t = th0 - beta * t_spiral
        xs = r_t * np.cos(th_t)
        ys = r_t * np.sin(th_t)
        ax.plot(xs, ys, color=BLUE, lw=1.5, alpha=0.9, zorder=3)

        for step in [25, 95, 175]:
            if step + 4 < len(xs) and r_t[step] > 0.22:
                ax.annotate('', xy=(xs[step + 4], ys[step + 4]), xytext=(xs[step], ys[step]),
                            arrowprops=dict(arrowstyle="->,head_width=0.22,head_length=0.30", color=BLUE, lw=1.4), zorder=5)

    ax.plot(0, 0, 'o', color=NAVY, markersize=9.0, markeredgecolor='#ffffff', markeredgewidth=2.0, zorder=10)
    ax.text(0.14, -0.25, r"$\mathbf{x}_*$", fontsize=13.0, color=NAVY, bbox=_fp_label_bbox(), zorder=10)


def _create_pair_figure(output_path, title, subtitle, drawers):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fig_w = 15.0
    fig_h = 8.65
    left_margin_in = (fig_w - (2 * CARD_W_IN + GAP_X_IN)) / 2.0
    col1_x_in = left_margin_in
    col2_x_in = col1_x_in + CARD_W_IN + GAP_X_IN
    row_y_in = 0.35

    with plt.rc_context(TEX_RC):
        fig = plt.figure(figsize=(fig_w, fig_h), dpi=240, facecolor='#ffffff')
        fig.text(0.5, 0.935, rf"\textbf{{{title}}}",
                 fontsize=19.0, color=NAVY, ha='center', va='center',
                 bbox=dict(boxstyle="round,pad=0.42,rounding_size=0.30",
                           facecolor=CARD_BG, edgecolor=BORDER_COLOR, lw=1.3))
        fig.text(0.5, 0.870, rf"\textbf{{{subtitle}}}",
                 fontsize=14.5, color=NAVY, ha='center', va='center')

        for cx, drawer in zip((col1_x_in, col2_x_in), drawers):
            card_ax, plot_ax = _make_card_and_plot(fig, fig_w, fig_h, cx, row_y_in)
            drawer(card_ax, plot_ax)

        plt.savefig(output_path, dpi=240, bbox_inches='tight', pad_inches=0.18, facecolor='#ffffff')
        plt.close(fig)

    print(f"[OK] Generated {output_path}")
    return output_path


def create_figure_part_1(output_path=None):
    """Generate landscape 1x2 figure for real eigenvalues: stable node and saddle."""
    return _create_pair_figure(
        output_path or DEFAULT_OUT_1,
        title="Local Geometry Near Fixed Points: Real Eigenvalues",
        subtitle="Non-oscillatory linearized flow determined by the signs of two real Jacobian eigenvalues.",
        drawers=(_draw_stable_node, _draw_saddle),
    )


def create_figure_part_2(output_path=None):
    """Generate landscape 1x2 figure for imaginary/complex eigenvalues: center and stable spiral."""
    return _create_pair_figure(
        output_path or DEFAULT_OUT_2,
        title=r"Local Geometry Near Fixed Points: Imaginary \& Complex Eigenvalues",
        subtitle="Oscillatory linearized flow: closed orbits for zero real part and decaying spirals for negative real part.",
        drawers=(_draw_center, _draw_stable_spiral),
    )


def create_split_figures(out_path_1=None, out_path_2=None):
    """Generate both landscape 1x2 figures for Substack."""
    p1 = create_figure_part_1(out_path_1)
    p2 = create_figure_part_2(out_path_2)
    return p1, p2


def create_figure(output_path=None):
    """Generate the combined 2x2 classification infographic."""
    output_path = Path(output_path or DEFAULT_OUT)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fig_w = 15.0
    fig_h = 15.8
    left_margin_in = (fig_w - (2 * CARD_W_IN + GAP_X_IN)) / 2.0
    col1_x_in = left_margin_in
    col2_x_in = col1_x_in + CARD_W_IN + GAP_X_IN
    row2_y_in = 0.50
    row1_y_in = row2_y_in + CARD_H_IN + GAP_Y_IN

    coords_and_drawers = [
        (col1_x_in, row1_y_in, _draw_stable_node),
        (col2_x_in, row1_y_in, _draw_saddle),
        (col1_x_in, row2_y_in, _draw_center),
        (col2_x_in, row2_y_in, _draw_stable_spiral),
    ]

    with plt.rc_context(TEX_RC):
        fig = plt.figure(figsize=(fig_w, fig_h), dpi=240, facecolor='#ffffff')
        fig.text(0.5, 0.967, r"\textbf{Local Geometry Near Fixed Points}",
                 fontsize=19.5, color=NAVY, ha='center', va='center',
                 bbox=dict(boxstyle="round,pad=0.45,rounding_size=0.30",
                           facecolor=CARD_BG, edgecolor=BORDER_COLOR, lw=1.3))
        fig.text(0.5, 0.936,
                 r"\textbf{The eigenvalues of the Jacobian characterize the linearized flow near an equilibrium.}",
                 fontsize=15.0, color=NAVY, ha='center', va='center')

        for cx, cy, drawer in coords_and_drawers:
            card_ax, plot_ax = _make_card_and_plot(fig, fig_w, fig_h, cx, cy)
            drawer(card_ax, plot_ax)

        plt.savefig(output_path, dpi=240, bbox_inches='tight', facecolor='#ffffff')
        plt.close(fig)

    print(f"[OK] Generated {output_path}")
    return output_path


if __name__ == "__main__":
    create_split_figures()

