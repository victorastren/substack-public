#!/usr/bin/env python3
"""
Generate Infographic: Secular Normal Modes of the Planetary System
Visualizing Lagrange-Laplace Secular Theory:
- Panel A: Mode 1 (Aligned Perihelia, joint precession at frequency g1)
- Panel B: Mode 2 (Anti-aligned Perihelia, joint precession at frequency g2)
- Bottom Strip: Compact mathematical bridge from dz/dt = iAz to collective eigenmodes.

Tailored for Medium's 680px width (rendered at 280 DPI) with dark astrophysics aesthetic.
"""

import os
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

# -------------------------------------------------------------------------
# PALETTE & AESTHETICS (Astrophysics Dark Theme)
# -------------------------------------------------------------------------
BG_COLOR       = "#0a0e17"       # Deep cosmic dark
BG_PANEL       = "#111726"       # Panel background
BG_CARD        = "#0d131f"       # Bottom card background
BORDER         = "#1e293b"       # Subtle border
BORDER_LIGHT   = "#334155"       # Card border highlight
TEXT_TITLE     = "#f8fafc"       # Bright white
TEXT_SUB       = "#94a3b8"       # Cool slate grey
TEXT_BODY      = "#cbd5e1"       # Light grey text

SUN_CORE       = "#fbbf24"       # Warm yellow/gold
SUN_GLOW       = "#f59e0b"       # Amber glow

INNER_ORBIT    = "#38bdf8"       # Bright Cyan (Inner Planet)
INNER_GLOW     = "#0284c7"       # Deep Cyan
OUTER_ORBIT    = "#f43f5e"       # Bright Coral/Rose (Outer Planet)
OUTER_GLOW     = "#e11d48"       # Deep Coral

GOLD_ACCENT    = "#fbbf24"       # Highlight gold (angles, labels)
EMERALD_ACCENT = "#34d399"       # Emerald green highlight

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['DejaVu Sans', 'Arial', 'Helvetica'],
    'mathtext.fontset': 'dejavusans',
    'text.color': TEXT_BODY,
    'axes.labelcolor': TEXT_BODY,
    'xtick.color': TEXT_SUB,
    'ytick.color': TEXT_SUB,
})

def get_ellipse_coords(a, e, varpi, n_pts=400):
    """Return (x, y) coordinates of an ellipse with focus at the origin."""
    nu = np.linspace(0, 2 * np.pi, n_pts)
    r = a * (1.0 - e**2) / (1.0 + e * np.cos(nu))
    phi = nu + varpi
    return r * np.cos(phi), r * np.sin(phi)

def get_perihelion_pos(a, e, varpi):
    """Return coordinates of perihelion (closest approach to focus)."""
    r_peri = a * (1.0 - e)
    return r_peri * np.cos(varpi), r_peri * np.sin(varpi)

def create_secular_normal_modes_figure(output_path="images/secular_normal_modes.png"):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    
    # 13.2 x 8.5 inches @ 280 DPI gives high resolution and ample breathing space
    fig = plt.figure(figsize=(13.2, 8.5), dpi=280, facecolor=BG_COLOR)
    
    # Header Titles (Overall Figure)
    fig.text(0.05, 0.958, "Secular Normal Modes of the Planetary System",
             fontsize=21.0, fontweight='bold', color=TEXT_TITLE, va='top')
    fig.text(0.05, 0.914,
             "Planetary orbits do not evolve independently; gravitational coupling organizes their long-term variation into collective precessing modes",
             fontsize=13.0, color=TEXT_SUB, va='top')

    # Balanced dimensions so orbits sit with comfortable breathing room
    a1 = 0.78
    e1 = 0.32
    a2 = 1.45
    e2 = 0.28
    
    # Panel setup: [left, bottom, width, height]
    # Panel A: Aligned Mode (Left)
    ax_a = fig.add_axes([0.05, 0.210, 0.435, 0.655], facecolor=BG_PANEL)
    # Panel B: Anti-Aligned Mode (Right)
    ax_b = fig.add_axes([0.515, 0.210, 0.435, 0.655], facecolor=BG_PANEL)
    
    panels = [
        (ax_a, "Mode 1 (Aligned)",
         np.radians(28.0), np.radians(28.0),
         r"$g_1$", True),
        (ax_b, "Mode 2 (Anti-Aligned)",
         np.radians(28.0), np.radians(28.0 + 180.0),
         r"$g_2$", False)
    ]
    
    for ax, title_str, varpi1, varpi2, g_sym, is_aligned in panels:
        ax.set_aspect('equal')
        # Centered coordinate frame with generous margin around aphelion (max r ≈ 1.86)
        ax.set_xlim(-2.55, 2.55)
        ax.set_ylim(-2.55, 2.55)
        ax.set_xticks([])
        ax.set_yticks([])
        
        for spine in ax.spines.values():
            spine.set_edgecolor(BORDER)
            spine.set_linewidth(1.3)
            
        # Subtle reference circular guides
        for r_grid in [0.78, 1.45]:
            grid_c = plt.Circle((0, 0), r_grid, color=BORDER, fill=False,
                                linestyle=':', linewidth=0.8, alpha=0.5, zorder=1)
            ax.add_patch(grid_c)

        # Panel Header: Clean title and stylish precession rate badge
        ax.text(0.045, 0.948, title_str, transform=ax.transAxes,
                fontsize=14.5, fontweight='bold', color=TEXT_TITLE, va='top')
        
        prec_box = dict(boxstyle='round,pad=0.28,rounding_size=0.15',
                        facecolor='#172033', edgecolor=GOLD_ACCENT, lw=0.9)
        ax.text(0.955, 0.948, f"Precession: {g_sym}", transform=ax.transAxes,
                fontsize=12.2, fontweight='bold', color=GOLD_ACCENT,
                ha='right', va='top', bbox=prec_box)

        # -----------------------------------------------------------------
        # 1. ORBIT 1 (Inner Planet - Cyan)
        # -----------------------------------------------------------------
        x1, y1 = get_ellipse_coords(a1, e1, varpi1)
        ax.plot(x1, y1, color=INNER_GLOW, lw=3.2, alpha=0.30, zorder=2)
        ax.plot(x1, y1, color=INNER_ORBIT, lw=1.8, alpha=0.95, zorder=3)
        
        # -----------------------------------------------------------------
        # 2. ORBIT 2 (Outer Planet - Coral)
        # -----------------------------------------------------------------
        x2, y2 = get_ellipse_coords(a2, e2, varpi2)
        ax.plot(x2, y2, color=OUTER_GLOW, lw=3.2, alpha=0.30, zorder=2)
        ax.plot(x2, y2, color=OUTER_ORBIT, lw=1.8, alpha=0.95, zorder=3)

        # -----------------------------------------------------------------
        # 3. ECCENTRICITY VECTORS & APSE LINES
        # -----------------------------------------------------------------
        # Inner eccentricity vector
        px1, py1 = get_perihelion_pos(a1, e1, varpi1)
        ax.plot([0, px1 * 1.12], [0, py1 * 1.12], color=INNER_ORBIT,
                linestyle='--', lw=1.2, alpha=0.65, zorder=4)
        ax.annotate('', xy=(px1, py1), xytext=(0, 0),
                    arrowprops=dict(arrowstyle="-|>", color=INNER_ORBIT,
                                    lw=1.8, mutation_scale=13), zorder=5)
        ax.scatter([px1], [py1], color=INNER_ORBIT, s=36, zorder=6)
        
        # Outer eccentricity vector
        px2, py2 = get_perihelion_pos(a2, e2, varpi2)
        ax.plot([0, px2 * 1.10], [0, py2 * 1.10], color=OUTER_ORBIT,
                linestyle='--', lw=1.2, alpha=0.65, zorder=4)
        ax.annotate('', xy=(px2, py2), xytext=(0, 0),
                    arrowprops=dict(arrowstyle="-|>", color=OUTER_ORBIT,
                                    lw=1.8, mutation_scale=13), zorder=5)
        ax.scatter([px2], [py2], color=OUTER_ORBIT, s=36, zorder=6)
        
        # Explicit labeling as eccentricity vectors e1 and e2 with background bbox
        bbox_inner = dict(boxstyle="round,pad=0.20", facecolor=BG_PANEL, edgecolor=INNER_ORBIT, lw=0.8, alpha=0.92)
        bbox_outer = dict(boxstyle="round,pad=0.20", facecolor=BG_PANEL, edgecolor=OUTER_ORBIT, lw=0.8, alpha=0.92)
        if is_aligned:
            # Mode 1: Both vectors point ~28 deg
            ax.text(0.00, 0.34, r"$\mathbf{e}_1$ — eccentricity vector",
                    fontsize=9.2, color=INNER_ORBIT, fontweight='bold',
                    ha='center', va='center', zorder=12, bbox=bbox_inner)
            ax.text(1.62, 0.68, r"$\mathbf{e}_2$ — eccentricity vector",
                    fontsize=9.0, color=OUTER_ORBIT, fontweight='bold',
                    ha='center', va='center', zorder=12, bbox=bbox_outer)
        else:
            # Mode 2: Opposed vectors (e1 at 28 deg, e2 at 208 deg)
            ax.text(0.00, 0.34, r"$\mathbf{e}_1$ — eccentricity vector",
                    fontsize=9.2, color=INNER_ORBIT, fontweight='bold',
                    ha='center', va='center', zorder=12, bbox=bbox_inner)
            ax.text(-1.62, -0.68, r"$\mathbf{e}_2$ — eccentricity vector",
                    fontsize=9.0, color=OUTER_ORBIT, fontweight='bold',
                    ha='center', va='center', zorder=12, bbox=bbox_outer)

        # -----------------------------------------------------------------
        # 4. PLANET POSITION MARKERS
        # -----------------------------------------------------------------
        # Inner planet
        nu_p1 = np.radians(88.0)
        r_p1 = a1 * (1.0 - e1**2) / (1.0 + e1 * np.cos(nu_p1))
        phi_p1 = nu_p1 + varpi1
        pl1_x, pl1_y = r_p1 * np.cos(phi_p1), r_p1 * np.sin(phi_p1)
        ax.scatter([pl1_x], [pl1_y], color=INNER_ORBIT, s=55, edgecolors='#ffffff', lw=1.2, zorder=8)
        ax.text(pl1_x - 0.04, pl1_y + 0.16, "Planet 1", fontsize=11.2, fontweight='bold',
                color=TEXT_BODY, ha='center', zorder=9)

        # Outer planet
        nu_p2 = np.radians(142.0)
        r_p2 = a2 * (1.0 - e2**2) / (1.0 + e2 * np.cos(nu_p2))
        phi_p2 = nu_p2 + varpi2
        pl2_x, pl2_y = r_p2 * np.cos(phi_p2), r_p2 * np.sin(phi_p2)
        ax.scatter([pl2_x], [pl2_y], color=OUTER_ORBIT, s=65, edgecolors='#ffffff', lw=1.2, zorder=8)
        if is_aligned:
            ax.text(pl2_x - 0.14, pl2_y + 0.10, "Planet 2", fontsize=11.2, fontweight='bold',
                    color=TEXT_BODY, ha='right', zorder=9)
        else:
            ax.text(pl2_x + 0.14, pl2_y + 0.08, "Planet 2", fontsize=11.2, fontweight='bold',
                    color=TEXT_BODY, ha='left', zorder=9)

        # -----------------------------------------------------------------
        # 5. SUN AT FOCUS
        # -----------------------------------------------------------------
        sun_glow = plt.Circle((0, 0), 0.17, color=SUN_GLOW, alpha=0.25, zorder=10)
        sun_mid  = plt.Circle((0, 0), 0.10, color=SUN_CORE, alpha=0.70, zorder=11)
        sun_core = plt.Circle((0, 0), 0.05, color='#ffffff', zorder=12)
        ax.add_patch(sun_glow)
        ax.add_patch(sun_mid)
        ax.add_patch(sun_core)
        ax.text(0.0, -0.24, "Sun", fontsize=11.0, color=GOLD_ACCENT,
                ha='center', va='top', fontweight='bold', zorder=13)

        # -----------------------------------------------------------------
        # 6. JOINT PRECESSION ARROW (In upper-right quadrant)
        # -----------------------------------------------------------------
        arc_radius = 1.95
        theta1 = np.radians(22.0)
        theta2 = np.radians(52.0)
        arc_angles = np.linspace(theta1, theta2, 35)
        arc_x = arc_radius * np.cos(arc_angles)
        arc_y = arc_radius * np.sin(arc_angles)
        ax.plot(arc_x, arc_y, color=GOLD_ACCENT, lw=1.6, linestyle='-', alpha=0.90, zorder=6)
        
        arr_tip_x = arc_radius * np.cos(theta2)
        arr_tip_y = arc_radius * np.sin(theta2)
        arr_dx = -np.sin(theta2) * 0.09
        arr_dy =  np.cos(theta2) * 0.09
        ax.annotate('', xy=(arr_tip_x + arr_dx, arr_tip_y + arr_dy),
                    xytext=(arr_tip_x, arr_tip_y),
                    arrowprops=dict(arrowstyle="-|>", color=GOLD_ACCENT,
                                    lw=1.6, mutation_scale=12), zorder=7)
        
        ax.text(arr_tip_x + 0.08, arr_tip_y + 0.06, "Precession",
                fontsize=11.0, color=GOLD_ACCENT, fontweight='bold',
                ha='left', va='bottom', zorder=8)

        # -----------------------------------------------------------------
        # 7. SIMPLIFIED DESCRIPTIVE BADGE
        # -----------------------------------------------------------------
        if is_aligned:
            badge_line1 = r"$\varpi_1 - \varpi_2 = 0$"
            badge_line2 = r"Both eccentricity vectors precess together at $g_1$"
        else:
            badge_line1 = r"$\varpi_1 - \varpi_2 = \pi$"
            badge_line2 = r"Both eccentricity vectors precess together at $g_2$"
            
        badge_box = patches.FancyBboxPatch((-2.05, -2.40), 4.10, 0.48,
                                           boxstyle="round,pad=0.04,rounding_size=0.08",
                                           edgecolor=BORDER_LIGHT, facecolor="#0f172a",
                                           linewidth=1.0, alpha=0.94, zorder=14)
        ax.add_patch(badge_box)
        
        ax.text(0.0, -2.04, badge_line1, fontsize=12.2, fontweight='bold', color=TEXT_TITLE,
                ha='center', va='center', zorder=15)
        ax.text(0.0, -2.25, badge_line2, fontsize=10.5, color=TEXT_SUB,
                ha='center', va='center', zorder=15)

    # -------------------------------------------------------------------------
    # BOTTOM MATHEMATICAL STRIP: General N-planet Secular Normal Mode Progression
    # Enlarged and clarified for high readability at Medium's 680px width
    # -------------------------------------------------------------------------
    ax_strip = fig.add_axes([0.05, 0.035, 0.90, 0.150], facecolor=BG_CARD)
    for spine in ax_strip.spines.values():
        spine.set_edgecolor(BORDER_LIGHT)
        spine.set_linewidth(1.1)
    ax_strip.set_xticks([])
    ax_strip.set_yticks([])
    ax_strip.set_xlim(0, 1)
    ax_strip.set_ylim(0, 1)

    # Block 1: Coupled secular system
    ax_strip.text(0.025, 0.74, "Coupled System",
                  fontsize=11.5, fontweight='bold', color=TEXT_SUB, va='center')
    ax_strip.text(0.025, 0.30, r"$\frac{d\mathbf{z}}{dt} = i A \mathbf{z}$",
                  fontsize=16.5, color=INNER_ORBIT,
                  fontweight='bold', va='center')

    # Arrow 1: Diagonalize A
    ax_strip.annotate('', xy=(0.280, 0.45), xytext=(0.170, 0.45),
                      arrowprops=dict(arrowstyle="->", color=TEXT_SUB, lw=1.6, mutation_scale=13))
    ax_strip.text(0.225, 0.74, "Diagonalize A", fontsize=11.0, color=GOLD_ACCENT,
                  fontweight='bold', ha='center', va='center')

    # Block 2: Collective eigenmodes (General N-planet formulation)
    ax_strip.text(0.510, 0.74, "Collective Normal Modes",
                  fontsize=11.5, fontweight='bold', color=TEXT_SUB, va='center', ha='center')
    ax_strip.text(0.510, 0.30,
                  r"$\text{Eigenvalues } g_1, g_2, \ldots \quad \longleftrightarrow \quad \text{Eigenmodes } \mathbf{v}_1, \mathbf{v}_2, \ldots$",
                  fontsize=13.5, color=TEXT_TITLE, va='center', ha='center')

    # Arrow 2: Superposition
    ax_strip.annotate('', xy=(0.805, 0.45), xytext=(0.740, 0.45),
                      arrowprops=dict(arrowstyle="->", color=TEXT_SUB, lw=1.6, mutation_scale=13))
    ax_strip.text(0.772, 0.74, "Superposition", fontsize=11.0, color=GOLD_ACCENT,
                  fontweight='bold', ha='center', va='center')

    # Block 3: General solution
    ax_strip.text(0.850, 0.74, "General Evolution",
                  fontsize=11.5, fontweight='bold', color=TEXT_SUB, va='center')
    ax_strip.text(0.850, 0.30,
                  r"$\mathbf{z}_j(t) = \sum_p \mathbf{C}_{jp} e^{i g_p t}$",
                  fontsize=16.5, color=EMERALD_ACCENT, fontweight='bold', va='center')

    # Save figure
    plt.savefig(output_path, facecolor=BG_COLOR, edgecolor='none', dpi=280)
    plt.close()
    print(f"[OK] Successfully created {output_path}")

if __name__ == "__main__":
    create_secular_normal_modes_figure()
