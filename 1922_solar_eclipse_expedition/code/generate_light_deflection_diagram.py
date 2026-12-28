#!/usr/bin/env python3
r"""
Generate high-precision, publication-grade geometry diagram for the Gravitational
Deflection of Starlight by the Sun (Einstein's General Relativistic prediction).

Tailored for high legibility on desktop and mobile (all text >= 14 pt at 2400x1320):
- Vibrant, high-contrast palette (bright sky blue and warm yellow on cosmic dark slate).
- Two prominent equations side-by-side in lower panel:
    δθ(b) = (4GM☉)/(c²b)   and   δθ(R☉) ≈ 1.75″
- Clear, bright subtitles:
    "General deflection (arbitrary b)" (bright sky-blue #7dd3fc)
    "Solar limb grazing ray (b = R☉)" (bright warm-yellow #fde047)
- Simplified header: "GENERAL-RELATIVISTIC DEFLECTION"
- Explicit labels:
    "Path without gravitational deflection"
    "Back-projected line of sight"
- Prominent apparent-position construction: star displaced radially AWAY from the Sun.
- Schematic disclaimer in bottom-left in bright sky blue.
- Generates standard width (680px) and 2x Retina (2400x1320).
"""

import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Arc, Rectangle
import matplotlib.patheffects as pe
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
DEFAULT_OUT_DIR = PROJECT_DIR / "images"


def generate_deflection_diagram(out_dir=None, filename_prefix="light_deflection_geometry"):
    if out_dir is None:
        out_dir = DEFAULT_OUT_DIR
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_2x = out_dir / f"{filename_prefix}_2x.png"
    out_1x = out_dir / f"{filename_prefix}.png"

    # figsize 12 x 6.6 at 200 DPI gives 2400x1320 (exact aspect ratio with data limits below)
    fig = plt.figure(figsize=(12, 6.6), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])

    bg_color = '#0b0f19'  # Cosmic dark slate
    ax.set_facecolor(bg_color)
    fig.patch.set_facecolor(bg_color)

    # Coordinate limits match 12:6.6 exactly (48 pt per data unit, zero letterboxing)
    x_min, x_max = -9.2, 8.8
    y_min, y_max = -4.55, 5.35
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)
    ax.set_aspect('equal')
    ax.axis('off')

    # Subtle background starfield (avoiding main text & graphic regions)
    np.random.seed(101)
    bg_x = np.random.uniform(x_min, x_max, 130)
    bg_y = np.random.uniform(y_min, y_max, 130)
    bg_s = np.random.uniform(1.5, 9, 130)
    bg_a = np.random.uniform(0.12, 0.40, 130)
    mask = ~((np.abs(bg_x - (-0.8)) < 2.8) & (bg_y < 1.5)) & \
           ~((bg_x > -2.3) & (bg_y < -1.8)) & \
           ~((bg_x < 3.6) & (bg_y > 3.5)) & \
           ~((bg_x < -2.4) & (bg_y < -2.6))
    ax.scatter(bg_x[mask], bg_y[mask], s=bg_s[mask], color='#ffffff', alpha=bg_a[mask], zorder=1)

    # Path effects for crisp text readability over lines/corona
    pe_text = [pe.withStroke(linewidth=4.0, foreground='#0b0f19')]
    pe_bold = [pe.withStroke(linewidth=4.8, foreground='#0b0f19')]

    # -------------------------------------------------------------------------
    # GEOMETRY DEFINITION
    # -------------------------------------------------------------------------
    sun_x, sun_y = -0.80, -0.78
    r_sun = 1.28

    # Exaggerated deflection angle for visual clarity: 12.0 degrees
    alpha_deg = 12.0
    alpha = np.radians(alpha_deg)

    x_star = -4.90
    y_star_true = 1.38

    d = 2.15

    def slope(x):
        dx = x - sun_x
        return -alpha * 0.5 * (1.0 + dx / np.sqrt(dx**2 + d**2))

    def y_func(x):
        dx = x - sun_x
        dx_star = x_star - sun_x
        return y_star_true - alpha * 0.5 * ((x - x_star) + np.sqrt(dx**2 + d**2) - np.sqrt(dx_star**2 + d**2))

    x_E = 5.95
    y_E = y_func(x_E)
    m_E = slope(x_E)

    x_vals = np.linspace(x_star, x_E, 500)
    y_vals = y_func(x_vals)

    y_closest = y_func(sun_x)
    b = y_closest - sun_y  # impact parameter

    # Back-projected line of sight (straight tangent extending backward from observer)
    y_star_app = y_E + m_E * (x_star - x_E)
    x_app_line = np.linspace(x_star, x_E, 300)
    y_app_line = y_E + m_E * (x_app_line - x_E)

    # Undeviated path (continuation of incoming straight ray forward past the Sun)
    x_undev_line = np.linspace(x_star, 5.4, 300)
    y_undev_line = np.full_like(x_undev_line, y_star_true)

    # -------------------------------------------------------------------------
    # 1. THE SUN (Glowing celestial disc with corona)
    # -------------------------------------------------------------------------
    for r_scale, alpha_val in [(2.15, 0.04), (1.68, 0.08), (1.35, 0.16), (1.16, 0.25)]:
        corona = Circle((sun_x, sun_y), r_sun * r_scale, facecolor='#f59e0b', edgecolor='none',
                        alpha=alpha_val, zorder=2)
        ax.add_patch(corona)

    sun_base = Circle((sun_x, sun_y), r_sun, facecolor='#f59e0b', edgecolor='#fbbf24',
                      linewidth=2.2, zorder=3)
    ax.add_patch(sun_base)
    sun_core = Circle((sun_x, sun_y), r_sun * 0.86, facecolor='#fbbf24', edgecolor='none',
                      alpha=0.7, zorder=4)
    ax.add_patch(sun_core)
    sun_center = Circle((sun_x, sun_y), r_sun * 0.62, facecolor='#fef08a', edgecolor='none',
                        alpha=0.9, zorder=4)
    ax.add_patch(sun_center)

    ax.scatter([sun_x], [sun_y], color='#b45309', s=38, zorder=5)

    # Sun label: centered cleanly in lower hemisphere of core below center dot
    ax.text(sun_x, sun_y - 0.54, "SUN\n" + r"Mass $\mathbf{M_\odot}$", color='#78350f', fontsize=14.5,
            fontweight='bold', ha='center', va='center', zorder=8, linespacing=1.18)

    # Radius R_☉ dimension arrow: horizontal East (0 deg)
    rx_limb = sun_x + r_sun
    ry_limb = sun_y
    ax.annotate('', xy=(rx_limb, ry_limb), xytext=(sun_x, sun_y),
                arrowprops=dict(arrowstyle='<->', color='#d97706', lw=2.3), zorder=7)
    pe_sun_label = [pe.withStroke(linewidth=3.4, foreground='#fef08a')]
    ax.text((sun_x + rx_limb) / 2, sun_y + 0.28, r"$\mathbf{R_\odot}$",
            color='#78350f', fontsize=16.0, fontweight='bold', zorder=9,
            path_effects=pe_sun_label, ha='center', va='center')

    # -------------------------------------------------------------------------
    # 2. IMPACT PARAMETER b
    # -------------------------------------------------------------------------
    ax.plot([sun_x, sun_x], [sun_y, y_closest], color='#7dd3fc', linestyle=':', linewidth=1.6,
            alpha=0.85, zorder=5)
    ax.annotate('', xy=(sun_x, y_closest), xytext=(sun_x, sun_y),
                arrowprops=dict(arrowstyle='<->', color='#38bdf8', lw=2.4), zorder=6)
    ax.scatter([sun_x], [y_closest], color='#38bdf8', s=48, zorder=7, edgecolors='#ffffff', linewidths=1.5)

    b_mid_y = (sun_y + y_closest) / 2 + 0.16
    ax.text(sun_x - 0.28, b_mid_y + 0.10, r"Impact parameter $\mathbf{b}$",
            color='#38bdf8', fontsize=14.2, fontweight='bold', ha='right', va='bottom',
            zorder=10, path_effects=pe_bold)
    ax.text(sun_x - 0.28, b_mid_y - 0.06, r"($\mathbf{b \approx R_\odot}$ for limb ray)",
            color='#bae6fd', fontsize=14.0, fontweight='bold', ha='right', va='top',
            zorder=10, path_effects=pe_text)

    # -------------------------------------------------------------------------
    # 3. RAYS & LINES OF SIGHT
    # -------------------------------------------------------------------------
    # A. Path without gravitational deflection (placed cleanly right of the arc callout)
    ax.plot(x_undev_line, y_undev_line, color='#94a3b8', linestyle='--', linewidth=1.9,
            alpha=0.85, zorder=4)
    ax.text(4.80, y_star_true + 0.20,
            "Path without gravitational deflection", color='#f8fafc', fontsize=14.0,
            fontweight='bold', ha='center', va='bottom', zorder=6, path_effects=pe_text)

    # B. Back-projected line of sight (shifted left so it clears the deflection path label)
    ax.plot(x_app_line, y_app_line, color='#fbbf24', linestyle='--', linewidth=2.1,
            alpha=0.92, zorder=5)
    bp_x = -2.10
    ax.text(bp_x, y_E + m_E * (bp_x - x_E) + 0.34,
            "Back-projected line of sight", color='#fbbf24',
            fontsize=14.2, fontweight='bold', rotation=np.degrees(m_E), ha='center', va='bottom',
            zorder=6, path_effects=pe_text)

    # C. Actual curved light ray
    ax.plot(x_vals, y_vals, color='#38bdf8', linewidth=5.5, alpha=0.30, zorder=7)
    ax.plot(x_vals, y_vals, color='#0284c7', linewidth=2.9, zorder=8)
    ax.plot(x_vals, y_vals, color='#e0f2fe', linewidth=1.3, zorder=9)

    for x_arr in [-3.4, -1.7, 2.2, 4.4]:
        idx = np.argmin(np.abs(x_vals - x_arr))
        xa, ya = x_vals[idx], y_vals[idx]
        dx = 0.24
        dy = slope(xa) * dx
        ax.annotate('', xy=(xa + dx, ya + dy), xytext=(xa, ya),
                    arrowprops=dict(arrowstyle='->', color='#38bdf8', lw=2.3, mutation_scale=15),
                    zorder=10)

    # Placed cleanly in the spacious dark area below the curved ray & right of the Sun
    ax.text(3.25, y_func(3.25) - 0.56,
            "Actual curved path of starlight\n(General Relativity)",
            color='#38bdf8', fontsize=14.0, fontweight='bold', ha='center', va='top',
            linespacing=1.18, zorder=10, path_effects=pe_text)

    # -------------------------------------------------------------------------
    # 4. DEFLECTION ANGLE δθ
    # -------------------------------------------------------------------------
    x_int = x_E + (y_star_true - y_E) / m_E
    y_int = y_star_true

    arc_rad = 1.65
    theta1 = np.degrees(m_E)
    theta2 = 0.0
    arc = Arc((x_int, y_int), arc_rad * 2, arc_rad * 2, angle=0, theta1=theta1, theta2=theta2,
              color='#f43f5e', linewidth=2.8, zorder=8)
    ax.add_patch(arc)

    arc_mid_x = x_int + arc_rad * np.cos(np.radians((theta1 + theta2) / 2))
    arc_mid_y = y_int + arc_rad * np.sin(np.radians((theta1 + theta2) / 2))

    callout_x = 1.55
    callout_y = 3.02
    ax.plot([arc_mid_x, callout_x + 0.08], [arc_mid_y, callout_y - 0.68],
            color='#f43f5e', linestyle=':', linewidth=1.7, zorder=9)

    ax.text(callout_x, callout_y, r"Deflection angle $\mathbf{\delta\theta}$", color='#f43f5e', fontsize=14.8,
            fontweight='bold', ha='left', va='center', zorder=10, path_effects=pe_bold)
    ax.text(callout_x, callout_y - 0.44, r"$\mathbf{\approx 1.75^{\prime\prime}}$ for solar limb ray ($\mathbf{b = R_\odot}$)", color='#fecdd3',
            fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=10, path_effects=pe_text)

    # -------------------------------------------------------------------------
    # 5. STARS: TRUE POSITION & APPARENT POSITION
    # -------------------------------------------------------------------------
    ax.scatter([x_star], [y_star_app], color='#fbbf24', s=320, marker='*', zorder=11,
               edgecolors='#ffffff', linewidths=1.4)
    ax.scatter([x_star], [y_star_app], color='#fbbf24', s=740, marker='o', alpha=0.25, zorder=10)

    ax.scatter([x_star], [y_star_true], color='#38bdf8', s=280, marker='*', zorder=11,
               edgecolors='#ffffff', linewidths=1.4)
    ax.scatter([x_star], [y_star_true], color='#38bdf8', s=640, marker='o', alpha=0.25, zorder=10)

    ax.text(x_star - 0.40, y_star_app, "APPARENT POSITION\nOF STAR", color='#fbbf24',
            fontsize=14.0, fontweight='bold', ha='right', va='center', zorder=12,
            linespacing=1.15, path_effects=pe_bold)

    ax.text(x_star - 0.40, y_star_true, "TRUE POSITION\nOF STAR", color='#38bdf8',
            fontsize=14.0, fontweight='bold', ha='right', va='center', zorder=12,
            linespacing=1.15, path_effects=pe_bold)

    ax.annotate('', xy=(x_star + 0.34, y_star_app), xytext=(x_star + 0.34, y_star_true),
                arrowprops=dict(arrowstyle='<->', color='#f43f5e', lw=2.5), zorder=11)

    ax.text(x_star + 0.56, (y_star_app + y_star_true) / 2 - 0.04,
            "Apparent displacement\n" + r"AWAY from Sun ($\mathbf{\delta\theta}$)", color='#f43f5e',
            fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=12,
            linespacing=1.15, path_effects=pe_bold)

    # -------------------------------------------------------------------------
    # 6. OBSERVER ON EARTH
    # -------------------------------------------------------------------------
    earth_r = 0.62
    earth_x = x_E + 0.70
    earth_y = y_E - 0.12
    earth = Circle((earth_x, earth_y), earth_r, facecolor='#1e3a8a', edgecolor='#60a5fa',
                   linewidth=2.0, zorder=8)
    ax.add_patch(earth)
    c1 = Circle((earth_x - 0.14, earth_y + 0.12), 0.26, facecolor='#22c55e', alpha=0.6, zorder=9)
    ax.add_patch(c1)
    c2 = Circle((earth_x + 0.16, earth_y - 0.14), 0.21, facecolor='#22c55e', alpha=0.6, zorder=9)
    ax.add_patch(c2)

    t_angle = m_E
    t_len = 0.58
    tx1 = x_E - 0.05
    ty1 = y_E
    tx0 = tx1 + t_len * np.cos(t_angle)
    ty0 = ty1 + t_len * np.sin(t_angle)
    ax.plot([tx0, tx1], [ty0, ty1], color='#cbd5e1', linewidth=4.8, zorder=10, solid_capstyle='round')
    ax.plot([tx0, tx1], [ty0, ty1], color='#0f172a', linewidth=1.7, zorder=11)

    ax.text(earth_x + 0.05, earth_y + earth_r + 0.22, "OBSERVER\n(Earth / Wallal)",
            color='#93c5fd', fontsize=14.0, fontweight='bold', ha='center', va='bottom',
            zorder=12, linespacing=1.15, path_effects=pe_bold)

    # -------------------------------------------------------------------------
    # 7. LOWER PANEL: PROMINENT & HIGHLY READABLE (FULLY INSIDE BORDER)
    # -------------------------------------------------------------------------
    card_x = -2.60
    card_y = -4.32
    card_w = 11.15
    card_h = 2.12

    rect_card = Rectangle((card_x, card_y), card_w, card_h, facecolor='#111827',
                          edgecolor='#374151', linewidth=1.5, alpha=0.96, zorder=8)
    ax.add_patch(rect_card)

    banner_h = 0.48
    rect_banner = Rectangle((card_x, card_y + card_h - banner_h), card_w, banner_h,
                            facecolor='#1f2937', edgecolor='#374151', linewidth=1.1, zorder=9)
    ax.add_patch(rect_banner)
    ax.text(card_x + 0.38, card_y + card_h - banner_h / 2, "GENERAL-RELATIVISTIC DEFLECTION",
            color='#facc15', fontsize=14.5, fontweight='bold', ha='left', va='center', zorder=10)

    div_x = card_x + card_w / 2.0
    ax.plot([div_x, div_x], [card_y + 0.16, card_y + card_h - banner_h - 0.16],
            color='#374151', linewidth=1.4, linestyle='-', zorder=9)

    # Left column: General relation (centered inside left half)
    left_cx = card_x + card_w * 0.25
    formula_gen = r"$\delta\theta(b) = \frac{4GM_\odot}{c^2 b}$"
    ax.text(left_cx, card_y + 1.04, formula_gen, color='#38bdf8', fontsize=22.0,
            fontweight='bold', ha='center', va='center', zorder=10)
    ax.text(left_cx, card_y + 0.34, r"General deflection (arbitrary $\mathbf{b}$)",
            color='#7dd3fc', fontsize=14.0, fontweight='bold', ha='center', va='center', zorder=10)

    # Right column: Solar limb value (centered inside right half)
    right_cx = card_x + card_w * 0.75
    formula_limb = r"$\delta\theta(R_\odot) \approx 1.75^{\prime\prime}$"
    ax.text(right_cx, card_y + 1.04, formula_limb, color='#fbbf24', fontsize=22.0,
            fontweight='bold', ha='center', va='center', zorder=10)
    ax.text(right_cx, card_y + 0.34, r"Solar limb grazing ray ($\mathbf{b = R_\odot}$)",
            color='#fde047', fontsize=14.0, fontweight='bold', ha='center', va='center', zorder=10)

    # -------------------------------------------------------------------------
    # 8. TITLE BADGE (Top Left) - EXPANDED BOX & PERFECTLY CONTAINED TEXT
    # -------------------------------------------------------------------------
    title_x = -8.88
    title_y_bot = 3.74
    title_w = 14.35
    title_h = 1.38
    rect_title = Rectangle((title_x, title_y_bot), title_w, title_h,
                           facecolor='#1e293b', edgecolor='#475569', linewidth=1.4,
                           alpha=0.96, zorder=8)
    ax.add_patch(rect_title)
    ax.text(title_x + 0.38, title_y_bot + 0.94, "GRAVITATIONAL DEFLECTION OF STARLIGHT",
            color='#ffffff', fontsize=21.0, fontweight='bold', ha='left', va='center', zorder=10)
    ax.text(title_x + 0.38, title_y_bot + 0.36,
            "Light bending by the Sun's spacetime curvature in General Relativity",
            color='#7dd3fc', fontsize=16.8, fontweight='bold', ha='left', va='center', zorder=10)

    # -------------------------------------------------------------------------
    # 9. SCHEMATIC DISCLAIMER (Bottom Left)
    # -------------------------------------------------------------------------
    ax.text(-8.82, -2.98, "* Schematic diagram (not to scale)",
            color='#7dd3fc', fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=10,
            path_effects=pe_text)
    ax.text(-8.82, -3.46, "  Deflection angle and curvature",
            color='#7dd3fc', fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=10,
            path_effects=pe_text)
    ax.text(-8.82, -3.94, "  exaggerated for clarity",
            color='#7dd3fc', fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=10,
            path_effects=pe_text)

    # Outer border
    rect_border = Rectangle((x_min, y_min), x_max - x_min, y_max - y_min,
                            linewidth=1.5, edgecolor='#1e293b', facecolor='none', zorder=20)
    ax.add_patch(rect_border)

    # Save high-res 2x
    plt.savefig(out_2x, dpi=200, facecolor=bg_color, edgecolor='none')
    plt.close(fig)

    # Generate 680px 1x version
    with Image.open(out_2x) as img:
        w, h = img.size
        new_h = int(h * (680.0 / w))
        img_680 = img.resize((680, new_h), Image.Resampling.LANCZOS)
        img_680.save(out_1x, optimize=True)

    print(f"Generated {out_1x} ({img_680.size}) and {out_2x} ({w}x{h})")


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else None
    generate_deflection_diagram(out_dir=out_dir)
