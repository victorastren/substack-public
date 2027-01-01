#!/usr/bin/env python3
"""
Generate Figure A: Geometry of the Disturbing Function
Standalone full-width visualization for Section 2 (Perturbing a Keplerian Orbit):
Shows the Sun at the origin, perturbed planet r, perturbing planet r', separation Delta,
visibly eccentric orbits with perihelion directions, direct attraction, and acceleration of the Sun.

Optimized for 680px Medium reading width with dark astrophysics aesthetic.
Scaled typography for mobile phone readability.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

# -------------------------------------------------------------------------
# GLOBAL AESTHETICS & PALETTE (Astrophysics Dark Theme)
# -------------------------------------------------------------------------
BG_COLOR      = "#0a0e17"       # Deep cosmic dark
BG_PANEL      = "#111726"       # Panel background
BORDER        = "#1e293b"       # Subtle panel border
BORDER_LIGHT  = "#334155"       # Card border
TEXT_TITLE    = "#f8fafc"       # Bright white
TEXT_SUB      = "#94a3b8"       # Cool slate grey
TEXT_BODY     = "#cbd5e1"       # Light grey text

SUN_COLOR     = "#fef08a"       # Sun core
SUN_GLOW      = "#f59e0b"       # Sun corona
PLANET_COLOR  = "#38bdf8"       # Perturbed planet (cyan)
PERT_COLOR    = "#fbbf24"       # Perturber (Jupiter-gold)
ORBIT_INNER   = "#0284c7"       # Inner orbit path
ORBIT_OUTER   = "#a78bfa"       # Outer orbit path
DELTA_COLOR   = "#f43f5e"       # Separation vector Delta (rose/coral)

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['DejaVu Sans', 'Arial', 'Helvetica'],
    'mathtext.fontset': 'dejavusans',
    'text.color': TEXT_BODY,
    'axes.labelcolor': TEXT_BODY,
    'xtick.color': TEXT_SUB,
    'ytick.color': TEXT_SUB,
})

def get_ellipse_coords(x0, y0, a, e, varpi_rad, num_points=700):
    theta = np.linspace(0, 2 * np.pi, num_points)
    r = a * (1 - e**2) / (1 + e * np.cos(theta - varpi_rad))
    x = x0 + r * np.cos(theta)
    y = y0 + r * np.sin(theta)
    return x, y

def get_point_on_orbit(x0, y0, a, e, varpi_rad, true_anomaly_rad):
    r = a * (1 - e**2) / (1 + e * np.cos(true_anomaly_rad))
    theta = varpi_rad + true_anomaly_rad
    return x0 + r * np.cos(theta), y0 + r * np.sin(theta)

def create_disturbing_function_geometry(output_path="images/disturbing_function_geometry.png"):
    fig, ax = plt.subplots(figsize=(12.4, 7.2), dpi=280, facecolor=BG_COLOR)
    plt.subplots_adjust(left=0.03, right=0.97, top=0.95, bottom=0.05)
    ax.set_facecolor(BG_PANEL)
    for spine in ax.spines.values():
        spine.set_color(BORDER)
        spine.set_linewidth(1.3)

    # Coordinate setup: aspect ratio matching 12.4x7.2 layout to eliminate empty gutters
    # Width = 8.6, Height = 5.0 -> ratio 1.72
    ax.set_aspect('equal')
    ax.set_xlim(-3.7, 4.9)
    ax.set_ylim(-2.5, 2.5)
    ax.set_xticks([])
    ax.set_yticks([])

    # -------------------------------------------------------------------------
    # GLOBAL HEADER (Inside panel for unified composition)
    # -------------------------------------------------------------------------
    ax.text(0.035, 0.945, "Geometry of the Disturbing Function",
            transform=ax.transAxes, fontsize=16.5, fontweight='bold',
            color=TEXT_TITLE, va='top', zorder=15)
    ax.text(0.035, 0.885,
            "Heliocentric coordinates, mutual planetary separation, and differential gravitational attraction",
            transform=ax.transAxes, fontsize=12.2, color=TEXT_SUB, va='top', zorder=15)

    # -------------------------------------------------------------------------
    # ORBIT PARAMETERS & COORDINATES (Sun offset to optimize space for right cards)
    # -------------------------------------------------------------------------
    x_sun, y_sun = -0.55, -0.05

    # Inner planet (perturbed): a=1.15, e=0.35, perihelion oriented at 22 deg
    a1, e1, varpi1_deg = 1.15, 0.35, 22.0
    varpi1 = np.radians(varpi1_deg)
    x_orb1, y_orb1 = get_ellipse_coords(x_sun, y_sun, a1, e1, varpi1)

    # Outer planet (perturber): a=2.00, e=0.20, perihelion oriented at 145 deg
    a2, e2, varpi2_deg = 2.00, 0.20, 145.0
    varpi2 = np.radians(varpi2_deg)
    x_orb2, y_orb2 = get_ellipse_coords(x_sun, y_sun, a2, e2, varpi2)

    # Draw elliptical paths
    ax.plot(x_orb1, y_orb1, color=PLANET_COLOR, lw=2.0, ls='--', alpha=0.75, zorder=3,
            label="Inner orbit (perturbed)")
    ax.plot(x_orb2, y_orb2, color=ORBIT_OUTER, lw=2.0, ls='--', alpha=0.70, zorder=3,
            label="Outer orbit (perturber)")

    # -------------------------------------------------------------------------
    # PERIHELION LINES (APSIDES)
    # -------------------------------------------------------------------------
    pill_style_inner = dict(boxstyle='round,pad=0.25', facecolor='#0c1a2e', edgecolor='#0284c7', lw=0.9, alpha=0.92)
    pill_style_outer = dict(boxstyle='round,pad=0.25', facecolor='#190c2e', edgecolor='#8b5cf6', lw=0.9, alpha=0.92)

    # Inner orbit perihelion
    r_peri1 = a1 * (1 - e1)
    dx_p1, dy_p1 = r_peri1 * np.cos(varpi1), r_peri1 * np.sin(varpi1)
    ax.plot([x_sun, x_sun + dx_p1 * 1.35], [y_sun, y_sun + dy_p1 * 1.35],
            color='#0284c7', ls=':', lw=1.4, alpha=0.75, zorder=2)
    ax.text(x_sun + dx_p1 * 1.40, y_sun + dy_p1 * 1.40, r"Perihelion $\varpi$", color='#38bdf8', fontsize=11.6,
            va='center', ha='left', style='italic', fontweight='bold', bbox=pill_style_inner, zorder=5)

    # Outer orbit perihelion
    r_peri2 = a2 * (1 - e2)
    dx_p2, dy_p2 = r_peri2 * np.cos(varpi2), r_peri2 * np.sin(varpi2)
    ax.plot([x_sun, x_sun + dx_p2 * 1.25], [y_sun, y_sun + dy_p2 * 1.25],
            color='#8b5cf6', ls=':', lw=1.4, alpha=0.75, zorder=2)
    ax.text(x_sun + dx_p2 * 1.22, y_sun + dy_p2 * 1.22 - 0.12, r"Perihelion $\varpi'$", color='#c084fc', fontsize=11.6,
            va='top', ha='right', style='italic', fontweight='bold', bbox=pill_style_outer, zorder=5)

    # -------------------------------------------------------------------------
    # PLANETARY POSITIONS
    # -------------------------------------------------------------------------
    # Planet at true anomaly ~ 50 deg
    xp, yp = get_point_on_orbit(x_sun, y_sun, a1, e1, varpi1, np.radians(50.0))
    # Perturber at true anomaly ~ -28 deg relative to varpi2
    xpert, ypert = get_point_on_orbit(x_sun, y_sun, a2, e2, varpi2, np.radians(-28.0))

    # Sun at (x_sun, y_sun)
    for rad, alpha in [(0.32, 0.10), (0.20, 0.22), (0.11, 0.45)]:
        ax.add_patch(plt.Circle((x_sun, y_sun), rad, color=SUN_GLOW, alpha=alpha, zorder=5))
    ax.add_patch(plt.Circle((x_sun, y_sun), 0.08, color=SUN_COLOR, zorder=6))
    ax.text(x_sun, y_sun - 0.28, r"Sun ($M_\odot$)", color=SUN_COLOR, fontsize=12.2,
            fontweight='bold', ha='center', va='top', zorder=7)

    # Vector label pill style
    vec_pill = dict(boxstyle='round,pad=0.18', facecolor='#0b1322', edgecolor='none', alpha=0.88)

    # Position vector r (Sun -> planet)
    ax.annotate("", xy=(xp, yp), xytext=(x_sun, y_sun),
                arrowprops=dict(arrowstyle="-|>", color=PLANET_COLOR, lw=2.4, mutation_scale=16), zorder=6)
    r_mid_x = (x_sun + xp) / 2
    r_mid_y = (y_sun + yp) / 2
    ax.text(r_mid_x - 0.16, r_mid_y + 0.08, r"$\mathbf{r}$",
            color=PLANET_COLOR, fontsize=14.5, fontweight='bold', bbox=vec_pill, zorder=7)

    # Position vector r' (Sun -> perturber)
    ax.annotate("", xy=(xpert, ypert), xytext=(x_sun, y_sun),
                arrowprops=dict(arrowstyle="-|>", color=ORBIT_OUTER, lw=2.4, mutation_scale=16), zorder=6)
    rp_mid_x = (x_sun + xpert) / 2
    rp_mid_y = (y_sun + ypert) / 2
    ax.text(rp_mid_x - 0.22, rp_mid_y - 0.06, r"$\mathbf{r}'$",
            color='#c084fc', fontsize=14.5, fontweight='bold', bbox=vec_pill, zorder=7)

    # Separation vector Delta = r' - r
    ax.annotate("", xy=(xpert, ypert), xytext=(xp, yp),
                arrowprops=dict(arrowstyle="-|>", color=DELTA_COLOR, lw=2.8, mutation_scale=18, ls='-'), zorder=7)
    mid_x = (xp + xpert) / 2
    mid_y = (yp + ypert) / 2
    ax.text(mid_x + 0.06, mid_y + 0.20, r"$\mathbf{\Delta} = \mathbf{r}' - \mathbf{r}$",
            color=DELTA_COLOR, fontsize=12.8, fontweight='bold', ha='center',
            bbox=dict(boxstyle='round,pad=0.32', facecolor='#1f0710', edgecolor=DELTA_COLOR, lw=1.2, alpha=0.95),
            zorder=8)

    # Planet marker & label
    ax.add_patch(plt.Circle((xp, yp), 0.11, color='#0284c7', zorder=8))
    ax.add_patch(plt.Circle((xp, yp), 0.065, color=PLANET_COLOR, zorder=9))
    ax.text(xp + 0.15, yp + 0.10, "Perturbed Planet\n($m$, position $\\mathbf{r}$)",
            color=PLANET_COLOR, fontsize=11.6, fontweight='bold', va='bottom', ha='left', zorder=9,
            bbox=dict(boxstyle='round,pad=0.25', facecolor='#0a1424', edgecolor='none', alpha=0.85))

    # Perturber marker & label (Placed cleanly to the left of the body, clear of header and perihelion)
    ax.add_patch(plt.Circle((xpert, ypert), 0.14, color='#b45309', zorder=8))
    ax.add_patch(plt.Circle((xpert, ypert), 0.085, color=PERT_COLOR, zorder=9))
    ax.text(xpert - 0.20, ypert + 0.05, "Perturbing Planet\n($m'$, position $\\mathbf{r}'$)",
            color=PERT_COLOR, fontsize=11.6, fontweight='bold', va='center', ha='right', zorder=9,
            bbox=dict(boxstyle='round,pad=0.25', facecolor='#1c1305', edgecolor='none', alpha=0.88))

    # -------------------------------------------------------------------------
    # DIRECT AND INDIRECT FORCE VECTORS (ON BODIES)
    # -------------------------------------------------------------------------
    # Direct force on planet towards perturber
    dir_dx = (xpert - xp)
    dir_dy = (ypert - yp)
    dist = np.hypot(dir_dx, dir_dy)
    u_dx = dir_dx / dist
    u_dy = dir_dy / dist
    f_dir_len = 0.70
    ax.annotate("", xy=(xp + u_dx * f_dir_len, yp + u_dy * f_dir_len), xytext=(xp, yp),
                arrowprops=dict(arrowstyle="-|>", color='#fb7185', lw=3.0, mutation_scale=16), zorder=8)
    ax.text(xp + u_dx * 0.38 - 0.12, yp + u_dy * 0.38 - 0.15,
            r"$\mathbf{F}_{\mathrm{dir}}$", color='#fecdd3', fontsize=13.0, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.2', facecolor='#200710', edgecolor='#f43f5e', lw=0.9, alpha=0.92),
            zorder=9)

    # Sun's acceleration towards perturber
    s_dx = xpert - x_sun
    s_dy = ypert - y_sun
    s_dist = np.hypot(s_dx, s_dy)
    us_dx = s_dx / s_dist
    us_dy = s_dy / s_dist
    a_sun_len = 0.60
    ax.annotate("", xy=(x_sun + us_dx * a_sun_len, y_sun + us_dy * a_sun_len), xytext=(x_sun, y_sun),
                arrowprops=dict(arrowstyle="-|>", color='#f59e0b', lw=2.6, mutation_scale=15), zorder=8)
    ax.text(x_sun + us_dx * 0.40 - 0.14, y_sun + us_dy * 0.40 - 0.12,
            r"$\mathbf{a}_{\odot}$", color='#fef08a', fontsize=13.0, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.2', facecolor='#1f1505', edgecolor='#f59e0b', lw=0.9, alpha=0.92),
            zorder=9)

    # -------------------------------------------------------------------------
    # SIDE EXPLANATION CARDS (RIGHT COLUMN)
    # -------------------------------------------------------------------------
    # Card 1: Direct Attraction
    direct_card_text = (
        r"$\mathbf{Direct\ Gravitational\ Attraction}$:" "\n"
        r"• Force on planet $m$ toward perturber $m'$:" "\n"
        r"  $\mathbf{F}_{\mathrm{dir}} = +G m m' \frac{\mathbf{r}' - \mathbf{r}}{|\mathbf{r}' - \mathbf{r}|^3}$" "\n"
        r"• Relative separation: $\mathbf{\Delta} = \mathbf{r}' - \mathbf{r}$" "\n"
        r"• Direct potential term: $\mathcal{R}_{\mathrm{dir}} = \frac{G m'}{|\mathbf{r}' - \mathbf{r}|}$"
    )
    ax.text(4.75, 0.85, direct_card_text, color='#ffe4e6', fontsize=11.6,
            va='top', ha='right', ma='left', zorder=11, linespacing=1.35,
            bbox=dict(boxstyle='round,pad=0.48,rounding_size=0.3',
                      facecolor='#220712', edgecolor='#f43f5e', lw=1.3, alpha=0.95))

    # Card 2: Indirect Acceleration of the Sun
    indirect_card_text = (
        r"$\mathbf{Indirect\ Term\ (Sun\ Acceleration)}$:" "\n"
        r"• Perturber accelerates the Sun ($M_\odot$):" "\n"
        r"  $\mathbf{a}_{\odot} = +G m' \frac{\mathbf{r}'}{{r'}^3}$" "\n"
        r"• Induces heliocentric inertial force $-m\,\mathbf{a}_{\odot}$" "\n"
        r"• Indirect potential: $\mathcal{R}_{\mathrm{ind}} = -G m' \frac{\mathbf{r} \cdot \mathbf{r}'}{{r'}^3}$"
    )
    ax.text(4.75, -0.22, indirect_card_text, color='#fef3c7', fontsize=11.6,
            va='top', ha='right', ma='left', zorder=11, linespacing=1.35,
            bbox=dict(boxstyle='round,pad=0.48,rounding_size=0.3',
                      facecolor='#221706', edgecolor='#f59e0b', lw=1.3, alpha=0.95))

    # -------------------------------------------------------------------------
    # EXPLANATORY BOTTOM CARD (Retaining full disturbing function equation)
    # -------------------------------------------------------------------------
    bot_card = (
        r"$\mathbf{The\ Heliocentric\ Disturbing\ Function}$:" r"$\quad \mathcal{R} = G m' \left( \frac{1}{|\mathbf{r}' - \mathbf{r}|} - \frac{\mathbf{r} \cdot \mathbf{r}'}{{r'}^3} \right) = \mathcal{R}_{\mathrm{direct}} + \mathcal{R}_{\mathrm{indirect}}$" "\n"
        r"• In heliocentric coordinates, the perturbation includes the direct gravitational attraction on the planet" "\n"
        r"  and the indirect term arising from the acceleration of the Sun (coordinate origin) by the perturber."
    )
    ax.text(0.035, 0.040, bot_card, transform=ax.transAxes,
            fontsize=11.6, color='#e2e8f0', va='bottom', ha='left', ma='left', linespacing=1.35,
            bbox=dict(boxstyle='round,pad=0.50,rounding_size=0.3',
                      facecolor='#0d1422', edgecolor=BORDER_LIGHT, lw=1.2, alpha=0.95), zorder=12)

    plt.savefig(output_path, dpi=280, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    print(f"[OK] Successfully created: {output_path}")

if __name__ == "__main__":
    create_disturbing_function_geometry()
