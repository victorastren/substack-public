#!/usr/bin/env python3
r"""
Generate publication-quality editorial infographic:
"Lagrangian and Hamiltonian Mechanics: Two Formulations of the Same Dynamics"

Key updates:
1. Exact, clearly non-elliptical nonlinear pendulum phase plane trajectory (amplitude ~146°).
2. Bullet refinement: "Can incorporate geometrical constraints into generalized coordinates".
3. Vertical alignment across both columns (headers, state variables, equations, bullets, and example boxes).
4. Enlarged ≥14.2pt typography across bullets, example equations, phase-plane captions, and Legendre Transformation label,
   harmonized with Figures 1 and 3 on a 17.6 in wide canvas.
"""

from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OUT = SCRIPT_DIR.parent / "images" / "lagrange_vs_hamilton_comparison.png"


def create_figure(output_path=None):
    if output_path is None:
        output_path = DEFAULT_OUT
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    plt.rcParams.update({
        'text.usetex': False,
        'mathtext.fontset': 'dejavuserif',
        'font.family': 'sans-serif',
        'font.sans-serif': ['DejaVu Sans', 'Arial', 'Helvetica'],
    })

    # Same 17.6 in width as Figures 1 & 3; generous 12.6 in height gives enlarged text lush breathing room
    fig_w = 17.6
    fig_h = 12.6
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=220, facecolor='#ffffff')

    # Editorial Color Palette
    NAVY = '#0f172a'
    DARK_SLATE = '#1e293b'
    SLATE = '#334155'
    LIGHT_SLATE = '#64748b'
    MUTED_BORDER = '#cbd5e1'
    CARD_BG = '#f8fafc'
    WHITE = '#ffffff'

    BLUE = '#2563eb'
    BLUE_LIGHT = '#eff6ff'
    BLUE_BORDER = '#93c5fd'

    PURPLE = '#7c3aed'
    PURPLE_LIGHT = '#f5f3ff'
    PURPLE_BORDER = '#c4b5fd'

    # Title badge at top (matching Figure 1 & 3 hierarchy)
    fig.text(0.5, 0.942,
             "Lagrangian and Hamiltonian Mechanics:\nTwo Formulations of the Same Dynamics",
             fontsize=24.0, weight='bold', color=NAVY, ha='center', va='center',
             linespacing=1.18,
             bbox=dict(boxstyle="round,pad=0.38,rounding_size=0.25",
                       facecolor=CARD_BG, edgecolor=MUTED_BORDER, lw=1.5))

    # Column geometry
    col_w = 0.466
    col_h = 0.720
    col_y = 0.168
    col1_x = 0.024
    col2_x = 0.510

    ax_left = fig.add_axes([col1_x, col_y, col_w, col_h])
    ax_right = fig.add_axes([col2_x, col_y, col_w, col_h])

    for ax in (ax_left, ax_right):
        ax.set_facecolor(CARD_BG)
        ax.set_xlim(-0.15, 10.15)
        ax.set_ylim(-0.15, 10.15)
        ax.axis('off')

    card_left = patches.FancyBboxPatch((0.0, 0.0), 10.0, 10.0,
                                       boxstyle="round,pad=0.0,rounding_size=0.25",
                                       facecolor=CARD_BG, edgecolor=BLUE_BORDER, lw=1.8, zorder=0)
    ax_left.add_patch(card_left)

    card_right = patches.FancyBboxPatch((0.0, 0.0), 10.0, 10.0,
                                        boxstyle="round,pad=0.0,rounding_size=0.25",
                                        facecolor=CARD_BG, edgecolor=PURPLE_BORDER, lw=1.8, zorder=0)
    ax_right.add_patch(card_right)

    # =========================================================================
    # ROW 1: HEADER BADGES (y = 8.86, h = 0.98)
    # =========================================================================
    pill_h1 = patches.FancyBboxPatch((0.28, 8.86), 9.44, 0.98,
                                     boxstyle="round,pad=0.03,rounding_size=0.20",
                                     facecolor=BLUE_LIGHT, edgecolor=BLUE, lw=1.5)
    ax_left.add_patch(pill_h1)
    ax_left.text(5.0, 9.52, "LAGRANGIAN MECHANICS", fontsize=22.0, weight='bold', color=BLUE, ha='center', va='center')
    ax_left.text(5.0, 9.09, "Coordinates and Velocities", fontsize=17.5, weight='bold', color=SLATE, ha='center', va='center')

    pill_h2 = patches.FancyBboxPatch((0.28, 8.86), 9.44, 0.98,
                                     boxstyle="round,pad=0.03,rounding_size=0.20",
                                     facecolor=PURPLE_LIGHT, edgecolor=PURPLE, lw=1.5)
    ax_right.add_patch(pill_h2)
    ax_right.text(5.0, 9.52, "HAMILTONIAN MECHANICS", fontsize=22.0, weight='bold', color=PURPLE, ha='center', va='center')
    ax_right.text(5.0, 9.09, "Phase Space • Coordinates and Conjugate Momenta", fontsize=17.5, weight='bold', color=SLATE, ha='center', va='center')

    # =========================================================================
    # ROW 2: STATE VARIABLES BOXES (y = 7.90, h = 0.78)
    # =========================================================================
    pill_var1 = patches.FancyBboxPatch((0.28, 7.90), 9.44, 0.78,
                                       boxstyle="round,pad=0.03,rounding_size=0.18",
                                       facecolor=WHITE, edgecolor=MUTED_BORDER, lw=1.3)
    ax_left.add_patch(pill_var1)
    ax_left.text(1.75, 8.29, "State Variables:", fontsize=17.5, weight='bold', color=DARK_SLATE, ha='center', va='center')
    ax_left.text(6.18, 8.29, r"$(q_1, \ldots, q_n, \; \dot{q}_1, \ldots, \dot{q}_n) \;\; \mathbf{or} \;\; (q_i, \dot{q}_i)$",
                 fontsize=20.0, weight='bold', color=NAVY, ha='center', va='center')

    pill_var2 = patches.FancyBboxPatch((0.28, 7.90), 9.44, 0.78,
                                       boxstyle="round,pad=0.03,rounding_size=0.18",
                                       facecolor=WHITE, edgecolor=MUTED_BORDER, lw=1.3)
    ax_right.add_patch(pill_var2)
    ax_right.text(1.75, 8.29, "State Variables:", fontsize=17.5, weight='bold', color=DARK_SLATE, ha='center', va='center')
    ax_right.text(6.18, 8.29, r"$(q_1, \ldots, q_n, \; p_1, \ldots, p_n) \;\; \mathbf{or} \;\; (q_i, p_i)$",
                  fontsize=20.0, weight='bold', color=NAVY, ha='center', va='center')

    # =========================================================================
    # ROW 3: FUNDAMENTAL EQUATIONS BOXES (y = 5.66, h = 2.06)
    # =========================================================================
    box_flow1 = patches.FancyBboxPatch((0.28, 5.66), 9.44, 2.06,
                                       boxstyle="round,pad=0.03,rounding_size=0.18",
                                       facecolor=WHITE, edgecolor=MUTED_BORDER, lw=1.3)
    ax_left.add_patch(box_flow1)
    ax_left.text(0.56, 7.42, "Fundamental Equations:", fontsize=17.2, weight='bold', color=DARK_SLATE)
    ax_left.text(5.0, 6.84, r"$L(q_i, \dot{q}_i, t) = T - V$",
                 fontsize=22.5, weight='bold', color=NAVY, ha='center', va='center')
    ax_left.text(5.0, 6.06, r"$\frac{d}{dt}\left(\frac{\partial L}{\partial \dot{q}_i}\right) - \frac{\partial L}{\partial q_i} = 0$",
                 fontsize=24.0, weight='bold', color=BLUE, ha='center', va='center')

    box_flow2 = patches.FancyBboxPatch((0.28, 5.66), 9.44, 2.06,
                                       boxstyle="round,pad=0.03,rounding_size=0.18",
                                       facecolor=WHITE, edgecolor=MUTED_BORDER, lw=1.3)
    ax_right.add_patch(box_flow2)
    ax_right.text(0.56, 7.42, "Fundamental Equations:", fontsize=17.2, weight='bold', color=DARK_SLATE)
    ax_right.text(5.0, 6.84, r"$p_i = \frac{\partial L}{\partial \dot{q}_i}, \qquad H(q_i, p_i, t) = \sum_i p_i \dot{q}_i - L$",
                  fontsize=21.2, weight='bold', color=NAVY, ha='center', va='center')
    ax_right.text(5.0, 6.06, r"$\dot{q}_i = \frac{\partial H}{\partial p_i}, \qquad \dot{p}_i = -\frac{\partial H}{\partial q_i}$",
                  fontsize=24.0, weight='bold', color=PURPLE, ha='center', va='center')

    # =========================================================================
    # ROW 4: KEY CHARACTERISTICS BULLETS (enlarged to 17.5pt)
    # =========================================================================
    bullets_left = [
        ("Coordinates and velocities specify the", "instantaneous state of motion"),
        ("Yields one 2nd-order differential equation", "per degree of freedom"),
        ("Can incorporate geometrical constraints", "into generalized coordinates"),
    ]

    bullets_right = [
        ("Coordinates and momenta specify a point", "in a 2n-dimensional phase space"),
        ("Yields two coupled 1st-order differential", "equations per degree of freedom"),
        ("Natural for studying trajectories and flows", "in phase space"),
    ]

    y_starts = [5.18, 4.49, 3.80]
    dy_line = 0.29

    for (l1, l2), y_top in zip(bullets_left, y_starts):
        ax_left.text(0.38, y_top, "•", fontsize=19.5, weight='bold', color=DARK_SLATE, va='center')
        ax_left.text(0.72, y_top, l1, fontsize=17.2, weight='bold', color=DARK_SLATE, va='center')
        ax_left.text(0.72, y_top - dy_line, l2, fontsize=17.2, weight='bold', color=DARK_SLATE, va='center')

    for (l1, l2), y_top in zip(bullets_right, y_starts):
        ax_right.text(0.38, y_top, "•", fontsize=19.5, weight='bold', color=DARK_SLATE, va='center')
        ax_right.text(0.72, y_top, l1, fontsize=17.2, weight='bold', color=DARK_SLATE, va='center')
        ax_right.text(0.72, y_top - dy_line, l2, fontsize=17.2, weight='bold', color=DARK_SLATE, va='center')

    # =========================================================================
    # ROW 5: PENDULUM MINI-EXAMPLE CARDS (y = 0.14, h = 3.08)
    # =========================================================================
    x_align = 0.50

    # Left Card
    box_ex1 = patches.FancyBboxPatch((0.28, 0.14), 9.44, 3.08,
                                     boxstyle="round,pad=0.03,rounding_size=0.18",
                                     facecolor=WHITE, edgecolor=MUTED_BORDER, lw=1.3)
    ax_left.add_patch(box_ex1)
    ax_left.text(0.50, 2.94, "Example: The Simple Pendulum (1 DOF)", fontsize=17.2, weight='bold', color=DARK_SLATE)

    ax_left.text(x_align, 2.40, r"$\mathbf{Coordinate:}\quad q = \theta$", fontsize=19.0, weight='bold', color=NAVY, ha='left', va='center')
    ax_left.text(x_align, 1.88, r"$L = \frac{1}{2}ml^2\dot{\theta}^2 - mgl(1-\cos\theta)$", fontsize=18.2, weight='bold', color=DARK_SLATE, ha='left', va='center')

    pill_l = patches.FancyBboxPatch((x_align - 0.10, 0.76), 3.35, 0.68,
                                    boxstyle="round,pad=0.03,rounding_size=0.14",
                                    facecolor=BLUE_LIGHT, edgecolor=BLUE_BORDER, lw=1.3)
    ax_left.add_patch(pill_l)
    ax_left.text(x_align + 0.04, 1.10, r"$\ddot{\theta} + \frac{g}{l}\sin\theta = 0$", fontsize=22.5, weight='bold', color=BLUE, ha='left', va='center')
    ax_left.text(x_align, 0.41, "One 2nd-order non-linear ODE", fontsize=16.0, weight='bold', color=SLATE, ha='left', va='center')

    # Right half: Inset Pendulum Sketch
    p_x0, p_y0 = 7.72, 2.38
    length = 1.38
    theta_deg = 32.0
    theta_rad = np.radians(theta_deg)
    bob_x = p_x0 + length * np.sin(theta_rad)
    bob_y = p_y0 - length * np.cos(theta_rad)

    ax_left.plot([p_x0 - 0.68, p_x0 + 0.68], [p_y0, p_y0], color=SLATE, lw=2.5)
    for hx in np.linspace(p_x0 - 0.58, p_x0 + 0.58, 5):
        ax_left.plot([hx, hx + 0.18], [p_y0, p_y0 + 0.18], color=LIGHT_SLATE, lw=1.2)

    ax_left.plot([p_x0, p_x0], [p_y0, p_y0 - 1.52], color=LIGHT_SLATE, lw=1.5, ls='--')

    arc_rad = 0.76
    arc_ang = np.linspace(-90, -90 + theta_deg, 40)
    ax_left.plot(p_x0 + arc_rad * np.cos(np.radians(arc_ang)),
                 p_y0 + arc_rad * np.sin(np.radians(arc_ang)),
                 color=BLUE, lw=2.0)

    mid_theta_rad = np.radians(-90 + (theta_deg / 2.0))
    label_rad = arc_rad + 0.28
    ax_left.text(p_x0 + label_rad * np.cos(mid_theta_rad),
                 p_y0 + label_rad * np.sin(mid_theta_rad),
                 r"$\theta$", fontsize=19.0, weight='bold', color=BLUE, ha='center', va='center')

    ax_left.plot([p_x0, bob_x], [p_y0, bob_y], color=SLATE, lw=2.8)
    ax_left.add_patch(plt.Circle((p_x0, p_y0), 0.08, facecolor=NAVY, edgecolor=WHITE, lw=1.5, zorder=4))
    ax_left.add_patch(plt.Circle((bob_x, bob_y), 0.22, facecolor=BLUE, edgecolor=NAVY, lw=1.8, zorder=5))
    ax_left.text(bob_x + 0.36, bob_y, r"$m$", fontsize=17.0, weight='bold', color=DARK_SLATE, va='center')
    ax_left.text(7.72, 0.44, r"Configuration: angle $\theta$", fontsize=16.0, weight='bold', color=DARK_SLATE, ha='center', va='center')

    # Right Card
    box_ex2 = patches.FancyBboxPatch((0.28, 0.14), 9.44, 3.08,
                                     boxstyle="round,pad=0.03,rounding_size=0.18",
                                     facecolor=WHITE, edgecolor=MUTED_BORDER, lw=1.3)
    ax_right.add_patch(box_ex2)
    ax_right.text(0.50, 2.94, "Example: The Simple Pendulum (2D Phase Space)", fontsize=17.2, weight='bold', color=DARK_SLATE)

    ax_right.text(x_align, 2.40, r"$(\theta, \dot{\theta}) \;\longrightarrow\; (\theta, p_\theta), \quad p_\theta = ml^2\dot{\theta}$",
                  fontsize=18.0, weight='bold', color=NAVY, ha='left', va='center')
    ax_right.text(x_align, 1.88, r"$H(\theta, p_\theta) = \frac{p_\theta^2}{2ml^2} + mgl(1-\cos\theta)$",
                  fontsize=18.0, weight='bold', color=DARK_SLATE, ha='left', va='center')

    pill_r = patches.FancyBboxPatch((x_align - 0.10, 0.76), 5.05, 0.68,
                                    boxstyle="round,pad=0.03,rounding_size=0.14",
                                    facecolor=PURPLE_LIGHT, edgecolor=PURPLE_BORDER, lw=1.3)
    ax_right.add_patch(pill_r)
    ax_right.text(x_align + 0.04, 1.10, r"$\dot{\theta} = \frac{p_\theta}{ml^2}, \qquad \dot{p}_\theta = -mgl\sin\theta$",
                  fontsize=20.6, weight='bold', color=PURPLE, ha='left', va='center')
    ax_right.text(x_align, 0.41, "Two coupled 1st-order ODEs", fontsize=16.0, weight='bold', color=SLATE, ha='left', va='center')

    # Right half: True Nonlinear Pendulum Phase Plane Trajectory
    pp_x0, pp_y0 = 7.90, 1.86
    pp_w = 1.38
    pp_h_up = 0.72
    pp_h_down = 0.58

    ax_right.annotate('', xy=(pp_x0 + pp_w, pp_y0), xytext=(pp_x0 - pp_w, pp_y0),
                      arrowprops=dict(arrowstyle="->", color=SLATE, lw=1.6))
    ax_right.annotate('', xy=(pp_x0, pp_y0 + pp_h_up), xytext=(pp_x0, pp_y0 - pp_h_down),
                      arrowprops=dict(arrowstyle="->", color=SLATE, lw=1.6))

    ax_right.text(pp_x0 + pp_w + 0.10, pp_y0 - 0.04, r"$\theta$", fontsize=17.0, weight='bold', color=NAVY, va='center')
    ax_right.text(pp_x0 + 0.08, pp_y0 + pp_h_up + 0.09, r"$p_\theta$", fontsize=17.0, weight='bold', color=NAVY, ha='center')

    def compute_exact_pendulum_orbit(th_max, n_pts=350):
        th_pts = np.linspace(-th_max, th_max, n_pts)
        p_val = np.sqrt(np.maximum(0.0, 2.0 * (np.cos(th_pts) - np.cos(th_max))))
        x_loop = np.concatenate([th_pts, th_pts[::-1], [th_pts[0]]])
        y_loop = np.concatenate([p_val, -p_val[::-1], [p_val[0]]])
        return x_loop, y_loop

    th_nl, p_nl = compute_exact_pendulum_orbit(2.55)
    scale_x = 1.12 / 2.55
    scale_y = 0.60 / np.max(p_nl)

    th_in, p_in = compute_exact_pendulum_orbit(0.60)
    ax_right.plot(pp_x0 + th_in * scale_x, pp_y0 + p_in * scale_y, color='#c4b5fd', lw=1.4, ls='--')

    ox = pp_x0 + th_nl * scale_x
    oy = pp_y0 + p_nl * scale_y
    ax_right.plot(ox, oy, color=PURPLE, lw=2.5)

    top_idx = np.argmax(oy)
    bot_idx = np.argmin(oy)
    ax_right.annotate('', xy=(pp_x0 + 0.18, oy[top_idx]), xytext=(pp_x0 - 0.15, oy[top_idx]),
                      arrowprops=dict(arrowstyle="-|>", color=PURPLE, lw=2.2, mutation_scale=14))
    ax_right.annotate('', xy=(pp_x0 - 0.18, oy[bot_idx]), xytext=(pp_x0 + 0.15, oy[bot_idx]),
                      arrowprops=dict(arrowstyle="-|>", color=PURPLE, lw=2.2, mutation_scale=14))

    ax_right.add_patch(plt.Circle((pp_x0, pp_y0), 0.06, facecolor=NAVY, zorder=5))

    ax_right.text(pp_x0, 0.82, "Phase Plane", fontsize=15.5, weight='bold', color=DARK_SLATE, ha='center', va='center')
    ax_right.text(pp_x0, 0.47, "Constant-Energy\nTrajectory", fontsize=14.8, weight='bold', color=SLATE,
                  ha='center', va='center', linespacing=1.16)

    # =========================================================================
    # COMMON BOTTOM SUMMARY BAND
    # =========================================================================
    band_y = 0.022
    band_h = 0.128
    band_w = 0.952
    band_x = 0.024

    ax_band = fig.add_axes([band_x, band_y, band_w, band_h])
    ax_band.set_facecolor(CARD_BG)
    ax_band.set_xlim(-0.15, 10.15)
    ax_band.set_ylim(-0.15, 10.15)
    ax_band.axis('off')

    band_card = patches.FancyBboxPatch((0.0, 0.0), 10.0, 10.0,
                                       boxstyle="round,pad=0.0,rounding_size=0.25",
                                       facecolor=WHITE, edgecolor='#94a3b8', lw=1.6, zorder=0)
    ax_band.add_patch(band_card)

    ax_band.text(5.0, 7.55,
                 "Same Physical System, Different Mathematical Organization",
                 fontsize=19.0, weight='bold', color=NAVY, ha='center', va='center')

    ax_band.text(2.25, 3.25, r"$\mathbf{Lagrangian:}\quad (q_i, \dot{q}_i)$",
                 fontsize=21.0, weight='bold', color=BLUE, ha='center', va='center')

    ax_band.annotate('', xy=(5.95, 3.25), xytext=(4.05, 3.25),
                     arrowprops=dict(arrowstyle="<|-|>", color=DARK_SLATE, lw=3.0, mutation_scale=20))
    ax_band.text(5.0, 5.00, "Legendre Transformation",
                 fontsize=16.5, weight='bold', color=DARK_SLATE, ha='center', va='center')

    ax_band.text(7.75, 3.25, r"$\mathbf{Hamiltonian:}\quad (q_i, p_i)$",
                 fontsize=21.0, weight='bold', color=PURPLE, ha='center', va='center')

    plt.savefig(output_path, dpi=220, bbox_inches='tight', pad_inches=0.35, facecolor='#ffffff', edgecolor='none')
    plt.close()
    print(f"Generated {output_path}")
    return output_path


if __name__ == "__main__":
    create_figure()
