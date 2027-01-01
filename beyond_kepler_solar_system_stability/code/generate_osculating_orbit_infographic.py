#!/usr/bin/env python3
"""
Generate an infographic illustrating the concept of the Osculating Orbit:
- Panel 1: The instantaneous osculating orbit (tangency at planet position r(t) with velocity v(t)).
- Panel 2: The gradual secular evolution of the osculating ellipse over time (a(t), e(t), ϖ(t)).

Styling strictly adheres to:
- Dark theme matching workspace (#0c1017)
- Professional astrophysics color palette
- No global title, descriptive panel subtitles
- Zero overlapping text / callout boxes / legends
- High-contrast, clean typography (no LaTeX in captions/subtexts)
"""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

def get_kepler_ellipse(a, e, varpi, n_points=500):
    theta = np.linspace(0, 2 * np.pi, n_points)
    r = a * (1.0 - e**2) / (1.0 + e * np.cos(theta - varpi))
    x = r * np.cos(theta)
    y = r * np.sin(theta)
    return x, y


def generate_osculating_orbit_infographic(output_path=None):
    # -------------------------------------------------------------------------
    # STYLING & PALETTE
    # -------------------------------------------------------------------------
    plt.style.use('dark_background')

    BG_MAIN = '#0a0e17'
    BG_PANEL = '#111726'
    BORDER = '#222f46'
    BORDER_LIGHT = '#334360'

    TEXT_TITLE = '#f8fafc'
    TEXT_SUB = '#94a3b8'
    TEXT_MUTED = '#64748b'

    SUN_CORE = '#fef08a'
    SUN_GLOW = '#f59e0b'

    TRAJ_COLOR = '#38bdf8'      # True perturbed trajectory (cyan)
    OSC_COLOR_0 = '#f43f5e'     # Osculating ellipse at t0 (coral)
    OSC_COLOR_1 = '#a78bfa'     # Osculating ellipse at t1 (lavender)
    OSC_COLOR_2 = '#34d399'     # Osculating ellipse at t2 (emerald)

    VEL_COLOR = '#fbbf24'       # Velocity vector (gold)
    POS_COLOR = '#60a5fa'       # Position vector (blue)
    APSIS_LINE = '#475569'      # Line of apsides

    fig = plt.figure(figsize=(14.2, 7.4), dpi=280)
    fig.patch.set_facecolor(BG_MAIN)

    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.0], wspace=0.10,
                          left=0.03, right=0.97, top=0.95, bottom=0.05)

    # =========================================================================
    # HELPER FUNCTIONS
    # =========================================================================
    box_card_props = dict(boxstyle='round,pad=0.5', facecolor='#0d1422', edgecolor=BORDER_LIGHT, lw=1.1)

    # =========================================================================
    # PANEL 1: INSTANTANEOUS OSCULATING ORBIT
    # =========================================================================
    ax1 = fig.add_subplot(gs[0])
    ax1.set_facecolor(BG_PANEL)
    for s in ax1.spines.values():
        s.set_edgecolor(BORDER)
        s.set_linewidth(1.3)

    ax1.set_xlim(-3.1, 2.7)
    ax1.set_ylim(-2.55, 2.45)
    ax1.set_aspect('equal')
    ax1.set_xticks([])
    ax1.set_yticks([])

    # Panel Titles
    ax1.text(0.04, 0.95, "The Instantaneous Osculating Orbit", transform=ax1.transAxes,
             fontsize=16.5, fontweight='bold', color=TEXT_TITLE, va='top')
    ax1.text(0.04, 0.88, "Tangent Keplerian ellipse matching true position and velocity",
             transform=ax1.transAxes, fontsize=12.2, color=TEXT_SUB, va='top')

    # Parameters at t0
    a0 = 1.58
    e0 = 0.40
    varpi0 = np.radians(20.0)

    # Osculating ellipse at t0
    x_osc, y_osc = get_kepler_ellipse(a0, e0, varpi0)
    ax1.plot(x_osc, y_osc, color=OSC_COLOR_0, lw=2.4, ls='--', zorder=4,
             label="Osculating orbit (at t₀)")

    # True perturbed trajectory
    theta_traj = np.linspace(np.radians(-50.0), np.radians(160.0), 400)
    perturb_rad = 0.15 * np.sin(1.8 * (theta_traj - np.radians(60.0)))**2
    r_traj = (a0 * (1.0 - e0**2) / (1.0 + e0 * np.cos(theta_traj - varpi0))) + perturb_rad
    x_traj = r_traj * np.cos(theta_traj)
    y_traj = r_traj * np.sin(theta_traj)

    # Tangency point at theta0 = 60 degrees
    theta0 = np.radians(60.0)
    r0 = a0 * (1.0 - e0**2) / (1.0 + e0 * np.cos(theta0 - varpi0))
    xp0 = r0 * np.cos(theta0)
    yp0 = r0 * np.sin(theta0)

    # Velocity unit tangent
    dr_dtheta = a0 * (1.0 - e0**2) * e0 * np.sin(theta0 - varpi0) / (1.0 + e0 * np.cos(theta0 - varpi0))**2
    v_xt = dr_dtheta * np.cos(theta0) - r0 * np.sin(theta0)
    v_yt = dr_dtheta * np.sin(theta0) + r0 * np.cos(theta0)
    v_norm = np.hypot(v_xt, v_yt)
    vx_unit = v_xt / v_norm
    vy_unit = v_yt / v_norm

    # Plot true trajectory
    ax1.plot(x_traj, y_traj, color=TRAJ_COLOR, lw=2.5, zorder=3,
             label="Perturbed trajectory")

    # Direction arrows along trajectory
    for th_arrow in [np.radians(-20.0), np.radians(120.0)]:
        r_arr = (a0 * (1.0 - e0**2) / (1.0 + e0 * np.cos(th_arrow - varpi0))) + 0.15 * np.sin(1.8 * (th_arrow - np.radians(60.0)))**2
        xa = r_arr * np.cos(th_arrow)
        ya = r_arr * np.sin(th_arrow)
        th_next = th_arrow + 0.04
        r_next = (a0 * (1.0 - e0**2) / (1.0 + e0 * np.cos(th_next - varpi0))) + 0.15 * np.sin(1.8 * (th_next - np.radians(60.0)))**2
        xa_next = r_next * np.cos(th_next)
        ya_next = r_next * np.sin(th_next)
        ax1.annotate('', xy=(xa_next, ya_next), xytext=(xa, ya),
                     arrowprops=dict(arrowstyle='->', color=TRAJ_COLOR, lw=2.2, mutation_scale=16), zorder=4)

    # Line of Apsides
    per_x0 = a0 * (1.0 - e0) * np.cos(varpi0)
    per_y0 = a0 * (1.0 - e0) * np.sin(varpi0)
    apo_x0 = -a0 * (1.0 + e0) * np.cos(varpi0)
    apo_y0 = -a0 * (1.0 + e0) * np.sin(varpi0)
    ax1.plot([apo_x0, per_x0], [apo_y0, per_y0], color=APSIS_LINE, lw=1.3, ls=':', zorder=2)
    ax1.text(per_x0 + 0.12, per_y0 + 0.02, "Perihelion (t₀)", color=OSC_COLOR_0, fontsize=12.2, fontweight='bold')

    # Perihelion angle arc ϖ(t0)
    arc_r = 0.62
    arc_th = np.linspace(0, varpi0, 40)
    ax1.plot(arc_r * np.cos(arc_th), arc_r * np.sin(arc_th), color=TEXT_SUB, lw=1.4, zorder=2)
    ax1.text(arc_r * 1.38 * np.cos(varpi0 * 0.5), arc_r * 1.38 * np.sin(varpi0 * 0.5),
             "ϖ(t₀)", color='#e2e8f0', fontsize=12.5, fontweight='bold', ha='center', va='center')

    # Sun at Focus
    sun_glow = plt.Circle((0, 0), 0.20, color=SUN_GLOW, alpha=0.30, zorder=6)
    sun_core = plt.Circle((0, 0), 0.09, color=SUN_CORE, zorder=7)
    ax1.add_patch(sun_glow)
    ax1.add_patch(sun_core)
    ax1.text(0.0, -0.28, "Sun (Focus)", color=SUN_CORE, fontsize=12.5, ha='center', fontweight='bold', zorder=8)

    # Position Vector r(t0)
    ax1.annotate('', xy=(xp0, yp0), xytext=(0, 0),
                 arrowprops=dict(arrowstyle='->', color=POS_COLOR, lw=2.0, mutation_scale=14), zorder=8)
    ax1.text(xp0 * 0.45 - 0.22, yp0 * 0.45 + 0.10, r"$\mathbf{r}(t_0)$", color=POS_COLOR, fontsize=14.0, fontweight='bold', zorder=9)

    # Velocity Vector v(t0)
    v_draw_len = 0.82
    ax1.annotate('', xy=(xp0 + vx_unit * v_draw_len, yp0 + vy_unit * v_draw_len), xytext=(xp0, yp0),
                 arrowprops=dict(arrowstyle='->', color=VEL_COLOR, lw=2.5, mutation_scale=18), zorder=10)
    ax1.text(xp0 + vx_unit * v_draw_len + 0.10, yp0 + vy_unit * v_draw_len + 0.02, r"$\mathbf{v}(t_0)$",
             color=VEL_COLOR, fontsize=14.5, fontweight='bold', zorder=10)

    # Planet marker
    pl_glow = plt.Circle((xp0, yp0), 0.15, color=TRAJ_COLOR, alpha=0.45, zorder=8)
    pl_core = plt.Circle((xp0, yp0), 0.075, color='#ffffff', zorder=9)
    ax1.add_patch(pl_glow)
    ax1.add_patch(pl_core)
    ax1.text(xp0 - 0.15, yp0 + 0.18, r"Planet at $t_0$", color='#ffffff', fontsize=13.2, fontweight='bold', zorder=11)

    # Osculating Condition Card (bottom left)
    condition_text = (
        "Osculating Orbit Condition (at t₀):\n"
        r"• $\mathbf{r}_{\mathrm{osc}}(t_0) = \mathbf{r}_{\mathrm{true}}(t_0)$  (shared position)" "\n"
        r"• $\mathbf{v}_{\mathrm{osc}}(t_0) = \mathbf{v}_{\mathrm{true}}(t_0)$  (shared velocity)" "\n"
        r"Orbit if perturbations ceased at $t_0$"
    )
    ax1.text(0.04, 0.04, condition_text,
             transform=ax1.transAxes, fontsize=11.6, color='#cbd5e1',
             linespacing=1.35, va='bottom', bbox=box_card_props, zorder=12)

    # Legend (bottom right)
    leg1 = ax1.legend(loc='lower right', frameon=True, facecolor='#0d1422',
                      edgecolor=BORDER_LIGHT, fontsize=11.6, framealpha=0.95,
                      borderpad=0.6, labelspacing=0.45)

    # =========================================================================
    # PANEL 2: SECULAR EVOLUTION OF THE OSCULATING ELLIPSE
    # =========================================================================
    ax2 = fig.add_subplot(gs[1])
    ax2.set_facecolor(BG_PANEL)
    for s in ax2.spines.values():
        s.set_edgecolor(BORDER)
        s.set_linewidth(1.3)

    ax2.set_xlim(-3.1, 2.7)
    ax2.set_ylim(-2.55, 2.45)
    ax2.set_aspect('equal')
    ax2.set_xticks([])
    ax2.set_yticks([])

    # Panel Titles
    ax2.text(0.04, 0.95, "Secular Evolution of Orbital Elements", transform=ax2.transAxes,
             fontsize=16.5, fontweight='bold', color=TEXT_TITLE, va='top')
    ax2.text(0.04, 0.88, "Precession of perihelion ϖ(t) and variation of shape e(t)",
             transform=ax2.transAxes, fontsize=12.2, color=TEXT_SUB, va='top')

    # Multi-revolution rosette trajectory
    th_rosette = np.linspace(0, 2.4 * 2 * np.pi, 1200)
    varpi_drift = np.radians(42.0) * (th_rosette / (2 * np.pi))
    r_rosette = 1.58 * (1.0 - 0.38**2) / (1.0 + 0.38 * np.cos(th_rosette - varpi_drift))
    xr = r_rosette * np.cos(th_rosette)
    yr = r_rosette * np.sin(th_rosette)
    ax2.plot(xr, yr, color=TRAJ_COLOR, lw=1.2, alpha=0.32, zorder=2,
             label="Perturbed orbit")

    # Snapshots of osculating ellipses: t0, t1, t2
    snaps = [
        {"label": "Osculating orbit (t₀)", "color": OSC_COLOR_0, "a": 1.58, "e": 0.40, "varpi": np.radians(18.0), "name": "t₀"},
        {"label": "Osculating orbit (t₁)", "color": OSC_COLOR_1, "a": 1.57, "e": 0.40, "varpi": np.radians(68.0), "name": "t₁"},
        {"label": "Osculating orbit (t₂)", "color": OSC_COLOR_2, "a": 1.58, "e": 0.36, "varpi": np.radians(118.0), "name": "t₂"}
    ]

    peri_offsets = [
        (0.20, -0.05),   # t0: outside perihelion
        (0.18, -0.15),   # t1: shifted down/inward along ray
        (-0.20, 0.08),   # t2: outside perihelion
    ]

    for s_idx, sp in enumerate(snaps):
        xe, ye = get_kepler_ellipse(sp["a"], sp["e"], sp["varpi"])
        ax2.plot(xe, ye, color=sp["color"], lw=2.0, ls=(0, (4, 3)), zorder=3, label=sp["label"])
    
        # Perihelion ray from Sun
        px = sp["a"] * (1.0 - sp["e"]) * np.cos(sp["varpi"])
        py = sp["a"] * (1.0 - sp["e"]) * np.sin(sp["varpi"])
        ax2.plot([0, px], [0, py], color=sp["color"], lw=1.4, ls='-', alpha=0.85, zorder=4)
        ax2.plot(px, py, 'o', color=sp["color"], ms=6, zorder=5)
    
        # Label near perihelion with subtle backdrop for perfect readability
        dx, dy = peri_offsets[s_idx]
        ax2.text(px + dx, py + dy, f"ϖ({sp['name']})", color=sp["color"],
                 fontsize=12.5, fontweight='bold', ha='center', va='center',
                 bbox=dict(boxstyle='round,pad=0.2', facecolor='#0d1422', edgecolor='none', alpha=0.85),
                 zorder=9)

    # Perihelion precession rotation arc & arrow
    prec_r = 1.18
    th_arc = np.linspace(np.radians(18.0), np.radians(118.0), 60)
    ax2.plot(prec_r * np.cos(th_arc), prec_r * np.sin(th_arc), color=VEL_COLOR, lw=2.2, zorder=6)
    end_th = np.radians(118.0)
    ax2.annotate('', xy=(prec_r * np.cos(end_th), prec_r * np.sin(end_th)),
                 xytext=(prec_r * np.cos(end_th - 0.08), prec_r * np.sin(end_th - 0.08)),
                 arrowprops=dict(arrowstyle='->', color=VEL_COLOR, lw=2.2, mutation_scale=18), zorder=7)

    # Perihelion Precession Badge (top right, placed cleanly below subtitle and outside orbits)
    ax2.text(0.96, 0.78, "Perihelion Precession\nΔϖ > 0 (Apsidal drift)",
             transform=ax2.transAxes, color=VEL_COLOR, fontsize=12.2, fontweight='bold',
             ha='right', va='top', linespacing=1.3,
             bbox=dict(boxstyle='round,pad=0.5', facecolor='#0d1422', edgecolor=BORDER_LIGHT, lw=1.0), zorder=12)

    # Sun at focus
    sun_glow2 = plt.Circle((0, 0), 0.20, color=SUN_GLOW, alpha=0.30, zorder=6)
    sun_core2 = plt.Circle((0, 0), 0.09, color=SUN_CORE, zorder=7)
    ax2.add_patch(sun_glow2)
    ax2.add_patch(sun_core2)
    ax2.text(0.0, -0.28, "Sun (Focus)", color=SUN_CORE, fontsize=12.5, ha='center', fontweight='bold', zorder=8)

    # Compact explanatory card (bottom left)
    ax2.text(0.04, 0.04,
             "Slowly Evolving Elements:\n"
             "• a(t) : size (nearly constant)\n"
             "• e(t) : shape (eccentricity)\n"
             "• ϖ(t) : perihelion precession",
             transform=ax2.transAxes, fontsize=11.6, color='#cbd5e1',
             linespacing=1.35, va='bottom', bbox=box_card_props, zorder=12)

    # Legend placed cleanly at lower-right (matching Panel 1)
    leg2 = ax2.legend(loc='lower right', frameon=True, facecolor='#0d1422',
                      edgecolor=BORDER_LIGHT, fontsize=11.6, framealpha=0.95,
                      borderpad=0.6, labelspacing=0.4)

    # -------------------------------------------------------------------------
    # SAVE HIGH-RESOLUTION FIGURE
    # -------------------------------------------------------------------------
    if output_path is None:
        output_path = Path(__file__).resolve().parent.parent / "images" / "osculating_orbit_concept.png"
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=260, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    print(f"[OK] Successfully saved {output_path}")
    return output_path


if __name__ == "__main__":
    generate_osculating_orbit_infographic()
