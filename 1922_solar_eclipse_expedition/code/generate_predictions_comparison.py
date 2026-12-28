#!/usr/bin/env python3
r"""
Generate high-precision, publication-grade comparative conceptual diagram:
"Two routes to the deflection of starlight" (Newtonian / 1911 vs General Relativity 1915).

Tailored for high legibility on desktop and mobile (matching the font hierarchy of
light_deflection_geometry_2x.png: title 21 pt, subtitle 16.8 pt, body/labels >= 14 pt,
primary equations 22 pt at 2400x2040):
- Two-column comparative layout with side-by-side cards.
- Left panel: Einstein 1911 / Newtonian-style estimate (0.83″ in 1911; 0.87″ modern).
- Right panel: General Relativity 1915 (time + spatial curvature, 1.75″).
- Bottom callout: Three summary boxes (1911 0.83″, modern 0.87″, GR 1.75″).
- Generates standard width (680px) and 2x Retina (2400x2040).
"""

import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyBboxPatch
import matplotlib.patheffects as pe
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
DEFAULT_OUT_DIR = PROJECT_DIR / "images"


def generate_comparison_diagram(out_dir=None, filename_prefix="deflection_predictions_comparison"):
    if out_dir is None:
        out_dir = DEFAULT_OUT_DIR
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_2x = out_dir / f"{filename_prefix}_2x.png"
    out_1x = out_dir / f"{filename_prefix}.png"

    # 12 x 10.2 inches at 200 DPI gives 2400 x 2040 px (53.33 pt per data unit)
    fig = plt.figure(figsize=(12, 10.2), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])

    bg_color = '#0b0f19'  # Cosmic dark slate matching other diagrams
    ax.set_facecolor(bg_color)
    fig.patch.set_facecolor(bg_color)

    x_min, x_max = -8.1, 8.1
    y_min, y_max = -7.25, 6.52  # exact 12 : 10.2 aspect ratio (zero letterboxing)
    ax.set_xlim(x_min, x_max)
    ax.set_ylim(y_min, y_max)
    ax.set_aspect('equal')
    ax.axis('off')

    # Subtle background starfield (masked out of card content)
    np.random.seed(101)
    bg_x = np.random.uniform(x_min, x_max, 160)
    bg_y = np.random.uniform(y_min, y_max, 160)
    bg_s = np.random.uniform(1.5, 5.5, 160)
    bg_a = np.random.uniform(0.12, 0.35, 160)
    mask = (np.abs(bg_x) > 7.75) | (bg_y > 6.32) | (bg_y < -7.02)
    ax.scatter(bg_x[mask], bg_y[mask], s=bg_s[mask], color='#ffffff', alpha=bg_a[mask], zorder=1)

    pe_text = [pe.withStroke(linewidth=3.8, foreground='#0b0f19')]
    pe_bold = [pe.withStroke(linewidth=4.6, foreground='#0b0f19')]
    pe_halo_gold = [pe.withStroke(linewidth=3.6, foreground='#0b0f19')]

    # =========================================================================
    # TOP HEADER: TITLE BADGE (21 pt title, 16.8 pt subtitle)
    # =========================================================================
    top_w = 15.30
    top_h = 1.40
    top_x = -top_w / 2.0
    top_y = 4.90

    rect_top = FancyBboxPatch((top_x, top_y), top_w, top_h, boxstyle="round,pad=0.06,rounding_size=0.16",
                              facecolor='#1e293b', edgecolor='#475569', linewidth=1.5, zorder=3)
    ax.add_patch(rect_top)

    ax.text(0, top_y + 0.96, "TWO ROUTES TO THE DEFLECTION OF STARLIGHT", color='#ffffff',
            fontsize=21.0, fontweight='bold', ha='center', va='center', zorder=5)
    ax.text(0, top_y + 0.36, "Why general relativity predicts a larger deflection",
            color='#7dd3fc', fontsize=16.8, fontweight='bold', ha='center', va='center', zorder=5)

    # =========================================================================
    # CARD COORDINATES
    # =========================================================================
    card_w = 7.46
    card_h = 9.42
    card_y = -4.82
    banner_h = 1.32
    banner_y = card_y + card_h - banner_h  # 3.28

    left_x = -7.65
    right_x = 0.19

    # Shared vertical anchors inside cards
    sun_y = 1.24
    r_sun = 0.90
    ray_y0 = sun_y + r_sun + 0.48  # 2.62

    res_top = -0.10
    res_h = 2.02
    res_bot = res_top - res_h  # -2.12
    badge_h = 0.62
    badge_bot = -1.96
    badge_center = badge_bot + badge_h / 2.0  # -1.65

    note_bot = -4.64
    note_h = 2.34  # top = -2.30

    # =========================================================================
    # LEFT PANEL: EINSTEIN 1911 / NEWTONIAN-STYLE ESTIMATE
    # =========================================================================
    rect_left = FancyBboxPatch((left_x, card_y), card_w, card_h, boxstyle="round,pad=0.04,rounding_size=0.16",
                               facecolor='#0f172a', edgecolor='#0284c7', linewidth=1.6, zorder=2)
    ax.add_patch(rect_left)

    rect_left_ban = FancyBboxPatch((left_x, banner_y), card_w, banner_h, boxstyle="round,pad=0.06,rounding_size=0.18",
                                   facecolor='#0369a1', edgecolor='#38bdf8', linewidth=1.3, zorder=3)
    ax.add_patch(rect_left_ban)
    ax.text(left_x + card_w / 2, banner_y + 0.92, "EINSTEIN 1911 / NEWTONIAN-STYLE ESTIMATE",
            color='#ffffff', fontsize=14.0, fontweight='bold', ha='center', va='center', zorder=4)
    ax.text(left_x + card_w / 2, banner_y + 0.36, "Light treated without spatial curvature",
            color='#bae6fd', fontsize=14.0, fontweight='bold', ha='center', va='center', zorder=4)

    # Left Schematic: Sun & Ray
    sun_L_x = left_x + 1.28

    for r_scale, alpha_val in [(1.48, 0.05), (1.26, 0.10), (1.12, 0.20)]:
        ax.add_patch(Circle((sun_L_x, sun_y), r_sun * r_scale, facecolor='#f59e0b',
                            edgecolor='none', alpha=alpha_val, zorder=3))
    ax.add_patch(Circle((sun_L_x, sun_y), r_sun, facecolor='#f59e0b', edgecolor='#fbbf24',
                        linewidth=2.0, zorder=4))
    ax.add_patch(Circle((sun_L_x, sun_y), r_sun * 0.78, facecolor='#fef08a', edgecolor='none',
                        alpha=0.88, zorder=5))
    ax.scatter([sun_L_x], [sun_y], color='#b45309', s=28, zorder=6)
    ax.text(sun_L_x, sun_y + 0.30, "SUN", color='#78350f', fontsize=14.0,
            fontweight='bold', ha='center', va='center', zorder=7)
    ax.text(sun_L_x, sun_y - 0.34, "Mass\n" + r"$\mathbf{M_\odot}$", color='#78350f', fontsize=14.0,
            fontweight='bold', ha='center', va='center', zorder=7, linespacing=1.05)

    # Impact parameter b arrow
    ax.plot([sun_L_x, sun_L_x], [sun_y, ray_y0], color='#fde047', linestyle=':', linewidth=1.6, zorder=5)
    ax.annotate('', xy=(sun_L_x, ray_y0), xytext=(sun_L_x, sun_y),
                arrowprops=dict(arrowstyle='<->', color='#fde047', lw=2.2), zorder=6)
    ax.text(sun_L_x + 0.22, sun_y + r_sun + 0.20, r"$\mathbf{b}$", color='#fde047', fontsize=15.5,
            fontweight='bold', va='center', zorder=7, path_effects=pe_halo_gold)

    # Trajectory
    x_ray_in = left_x + 0.28
    x_ray_out = left_x + card_w - 0.28

    alpha_N_deg = 5.4
    alpha_N = np.radians(alpha_N_deg)

    def y_path_L(x):
        return ray_y0 - alpha_N * 0.5 * (
            (x - x_ray_in)
            + np.sqrt((x - sun_L_x)**2 + 0.55**2)
            - np.sqrt((x_ray_in - sun_L_x)**2 + 0.55**2)
        )

    x_pts_L = np.linspace(x_ray_in, x_ray_out, 200)
    y_pts_L = y_path_L(x_pts_L)

    ax.plot([x_ray_in, x_ray_out], [ray_y0, ray_y0], color='#64748b', linestyle='--', linewidth=1.5, zorder=4)
    ax.plot(x_pts_L, y_pts_L, color='#38bdf8', linewidth=4.8, alpha=0.30, zorder=6)
    ax.plot(x_pts_L, y_pts_L, color='#38bdf8', linewidth=2.6, zorder=7)

    ax.annotate('', xy=(sun_L_x + 1.45, y_path_L(sun_L_x + 1.45) - 0.05),
                xytext=(sun_L_x + 0.95, y_path_L(sun_L_x + 0.95)),
                arrowprops=dict(arrowstyle='->', color='#38bdf8', lw=2.3, mutation_scale=14), zorder=8)

    ax.text(x_ray_in + 0.04, ray_y0 + 0.28, r"Incoming starlight (speed $\mathbf{c}$)",
            color='#cbd5e1', fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=7)

    # Transverse acceleration badge
    box_acc_x = sun_L_x + 1.28
    box_acc_y = 0.84
    box_acc_w = 3.20
    box_acc_h = 0.94

    ax.annotate('', xy=(box_acc_x + 0.45, box_acc_y + box_acc_h + 0.04),
                xytext=(box_acc_x + 0.45, y_path_L(box_acc_x + 0.45) - 0.02),
                arrowprops=dict(arrowstyle='->', color='#fb7185', lw=2.3, mutation_scale=14), zorder=8)

    rect_acc = FancyBboxPatch((box_acc_x, box_acc_y), box_acc_w, box_acc_h,
                              boxstyle="round,pad=0.05,rounding_size=0.12",
                              facecolor='#1e293b', edgecolor='#fb7185', linewidth=1.4, zorder=8)
    ax.add_patch(rect_acc)
    ax.text(box_acc_x + box_acc_w / 2, box_acc_y + box_acc_h / 2,
            "Transverse pull\n" + r"$a_\perp = GM_\odot b / r^3$",
            color='#fda4af', fontsize=14.5, fontweight='bold', ha='center', va='center',
            zorder=9, linespacing=1.22)

    # Deflection angle exit dimension & label
    y_end_L = y_pts_L[-1]
    x_dim_L = x_ray_out - 0.14
    ax.annotate('', xy=(x_dim_L, y_end_L), xytext=(x_dim_L, ray_y0),
                arrowprops=dict(arrowstyle='<->', color='#38bdf8', lw=2.2), zorder=8)
    ax.text(x_dim_L - 0.12, ray_y0 + 0.28, r"$\mathbf{\delta\theta_{1911} \approx 0.83^{\prime\prime}}$",
            color='#ffffff', fontsize=15.0, fontweight='bold', ha='right', va='center', zorder=9,
            path_effects=pe_bold)

    # Left Formula Card
    rect_res_L = FancyBboxPatch((left_x + 0.30, res_bot), card_w - 0.60, res_h,
                                boxstyle="round,pad=0.05,rounding_size=0.14",
                                facecolor='#0c4a6e', edgecolor='#0284c7', linewidth=1.5, zorder=4)
    ax.add_patch(rect_res_L)

    ax.text(left_x + card_w / 2, -0.36, "1911 ESTIMATE",
            color='#7dd3fc', fontsize=14.5, fontweight='bold', ha='center', va='center', zorder=5)
    ax.text(left_x + card_w / 2, -0.92, r"$\delta\theta_{1911} = \frac{2GM_\odot}{bc^2}$",
            color='#ffffff', fontsize=22.0, fontweight='bold', ha='center', va='center', zorder=5)

    rect_val_L = FancyBboxPatch((left_x + 0.50, badge_bot), card_w - 1.00, badge_h,
                                boxstyle="round,pad=0.04,rounding_size=0.10",
                                facecolor='#082f49', edgecolor='#38bdf8', linewidth=1.3, zorder=5)
    ax.add_patch(rect_val_L)
    ax.text(left_x + card_w / 2, badge_center,
            r"At solar limb ($\mathbf{b = R_\odot}$):   $\mathbf{\delta\theta_{1911} \approx 0.83^{\prime\prime}}$",
            color='#38bdf8', fontsize=14.5, fontweight='bold', ha='center', va='center', zorder=6)

    # Left Notes Box
    rect_note_L = FancyBboxPatch((left_x + 0.28, note_bot), card_w - 0.56, note_h,
                                 boxstyle="round,pad=0.04,rounding_size=0.12",
                                 facecolor='#111827', edgecolor='#1f2937', linewidth=1.3, zorder=4)
    ax.add_patch(rect_note_L)

    lx_dot = left_x + 0.52
    lx_txt = left_x + 0.74
    ax.text(lx_dot, -2.56, "●", color='#38bdf8', fontsize=11.0, ha='center', va='center', zorder=5)
    ax.text(lx_txt, -2.56, "Einstein’s 1911 estimate used the same",
            color='#e2e8f0', fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=5)
    ax.text(lx_txt, -2.86, "first-order formula as a Newtonian-style",
            color='#e2e8f0', fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=5)
    ax.text(lx_txt, -3.16, "treatment of light.",
            color='#e2e8f0', fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=5)

    ax.text(lx_dot, -3.54, "●", color='#38bdf8', fontsize=11.0, ha='center', va='center', zorder=5)
    ax.text(lx_txt, -3.54, "Using the same modern solar mass",
            color='#e2e8f0', fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=5)
    ax.text(lx_txt, -3.84, "gives 0.87″.",
            color='#e2e8f0', fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=5)

    ax.text(lx_dot, -4.18, "●", color='#38bdf8', fontsize=11.0, ha='center', va='center', zorder=5)
    ax.text(lx_txt, -4.18, "No spatial-curvature contribution",
            color='#e2e8f0', fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=5)
    ax.text(lx_txt, -4.46, "is included.",
            color='#e2e8f0', fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=5)

    # =========================================================================
    # RIGHT PANEL: GENERAL RELATIVITY (1915)
    # =========================================================================
    rect_right = FancyBboxPatch((right_x, card_y), card_w, card_h, boxstyle="round,pad=0.04,rounding_size=0.16",
                                facecolor='#0f172a', edgecolor='#d97706', linewidth=1.6, zorder=2)
    ax.add_patch(rect_right)

    rect_right_ban = FancyBboxPatch((right_x, banner_y), card_w, banner_h, boxstyle="round,pad=0.06,rounding_size=0.18",
                                    facecolor='#b45309', edgecolor='#fbbf24', linewidth=1.3, zorder=3)
    ax.add_patch(rect_right_ban)
    ax.text(right_x + card_w / 2, banner_y + 0.94, "GENERAL RELATIVITY (1915)",
            color='#ffffff', fontsize=15.0, fontweight='bold', ha='center', va='center', zorder=4)
    ax.text(right_x + card_w / 2, banner_y + 0.36,
            "Weak-field spacetime geometry\n(time + spatial curvature)",
            color='#fef08a', fontsize=14.0, fontweight='bold', ha='center', va='center',
            zorder=4, linespacing=1.18)

    # Right Schematic: Sun & Ray
    sun_R_x = right_x + 1.28

    for ripple_r, alpha_rip in [(1.04, 0.16), (1.22, 0.08)]:
        ax.add_patch(Circle((sun_R_x, sun_y), ripple_r, facecolor='none',
                            edgecolor='#f59e0b', linestyle=':', linewidth=1.3, alpha=alpha_rip, zorder=3))
    for r_scale, alpha_val in [(1.48, 0.05), (1.26, 0.10), (1.12, 0.20)]:
        ax.add_patch(Circle((sun_R_x, sun_y), r_sun * r_scale, facecolor='#f59e0b',
                            edgecolor='none', alpha=alpha_val, zorder=3))
    ax.add_patch(Circle((sun_R_x, sun_y), r_sun, facecolor='#f59e0b', edgecolor='#fbbf24',
                        linewidth=2.0, zorder=4))
    ax.add_patch(Circle((sun_R_x, sun_y), r_sun * 0.78, facecolor='#fef08a', edgecolor='none',
                        alpha=0.88, zorder=5))
    ax.scatter([sun_R_x], [sun_y], color='#b45309', s=28, zorder=6)
    ax.text(sun_R_x, sun_y + 0.30, "SUN", color='#78350f', fontsize=14.0,
            fontweight='bold', ha='center', va='center', zorder=7)
    ax.text(sun_R_x, sun_y - 0.34, "Mass\n" + r"$\mathbf{M_\odot}$", color='#78350f', fontsize=14.0,
            fontweight='bold', ha='center', va='center', zorder=7, linespacing=1.05)

    # Impact parameter b arrow
    ax.plot([sun_R_x, sun_R_x], [sun_y, ray_y0], color='#fbbf24', linestyle=':', linewidth=1.6, zorder=5)
    ax.annotate('', xy=(sun_R_x, ray_y0), xytext=(sun_R_x, sun_y),
                arrowprops=dict(arrowstyle='<->', color='#f59e0b', lw=2.2), zorder=6)
    ax.text(sun_R_x + 0.22, sun_y + r_sun + 0.20, r"$\mathbf{b}$", color='#fbbf24', fontsize=15.5,
            fontweight='bold', va='center', zorder=7, path_effects=pe_halo_gold)

    # Right Trajectories
    x_ray_R_in = right_x + 0.28
    x_ray_R_out = right_x + card_w - 0.28
    x_pts_R = np.linspace(x_ray_R_in, x_ray_R_out, 200)

    ax.plot([x_ray_R_in, x_ray_R_out], [ray_y0, ray_y0], color='#64748b', linestyle='--', linewidth=1.5, zorder=4)

    def y_path_time(x):
        return ray_y0 - alpha_N * 0.5 * (
            (x - x_ray_R_in)
            + np.sqrt((x - sun_R_x)**2 + 0.55**2)
            - np.sqrt((x_ray_R_in - sun_R_x)**2 + 0.55**2)
        )

    y_pts_time = y_path_time(x_pts_R)
    ax.plot(x_pts_R, y_pts_time, color='#38bdf8', linestyle=':', linewidth=2.2, alpha=0.92, zorder=5)

    alpha_GR_deg = 10.8
    alpha_GR = np.radians(alpha_GR_deg)

    def y_path_GR(x):
        return ray_y0 - alpha_GR * 0.5 * (
            (x - x_ray_R_in)
            + np.sqrt((x - sun_R_x)**2 + 0.55**2)
            - np.sqrt((x_ray_R_in - sun_R_x)**2 + 0.55**2)
        )

    y_pts_GR = y_path_GR(x_pts_R)
    ax.plot(x_pts_R, y_pts_GR, color='#fbbf24', linewidth=4.8, alpha=0.30, zorder=6)
    ax.plot(x_pts_R, y_pts_GR, color='#fbbf24', linewidth=2.6, zorder=7)

    ax.annotate('', xy=(sun_R_x + 1.45, y_path_GR(sun_R_x + 1.45) - 0.10),
                xytext=(sun_R_x + 0.95, y_path_GR(sun_R_x + 0.95)),
                arrowprops=dict(arrowstyle='->', color='#fbbf24', lw=2.3, mutation_scale=14), zorder=8)

    # Exit dimensions & callouts
    y_end_undev = ray_y0
    y_end_time = y_pts_time[-1]
    y_end_full = y_pts_GR[-1]
    x_dim = x_ray_R_out - 0.12

    # Component 1: Time contribution
    ax.annotate('', xy=(x_dim, y_end_time), xytext=(x_dim, y_end_undev),
                arrowprops=dict(arrowstyle='<->', color='#38bdf8', lw=2.2), zorder=8)
    ax.text(x_dim - 0.36, ray_y0 + 0.28, r"Time contribution: $\mathbf{\approx 0.87^{\prime\prime}}$",
            color='#7dd3fc', fontsize=14.0, fontweight='bold', ha='right', va='center', zorder=9,
            path_effects=pe_text)
    ax.annotate('', xy=(x_dim - 0.05, (y_end_undev + y_end_time) / 2),
                xytext=(x_dim - 0.32, ray_y0 + 0.16),
                arrowprops=dict(arrowstyle='->', color='#38bdf8', lw=1.7, mutation_scale=11), zorder=8)

    # Component 2: Spatial-curvature contribution
    ax.annotate('', xy=(x_dim, y_end_full), xytext=(x_dim, y_end_time),
                arrowprops=dict(arrowstyle='<->', color='#fbbf24', lw=2.2), zorder=8)
    ax.text(x_dim - 0.42, 1.06,
            "Spatial-curvature\n" + r"contribution: $\mathbf{\approx 0.87^{\prime\prime}}$",
            color='#fde047', fontsize=14.0, fontweight='bold', ha='right', va='center', zorder=9,
            linespacing=1.18, path_effects=pe_text)
    ax.annotate('', xy=(x_dim - 0.05, (y_end_time + y_end_full) / 2),
                xytext=(x_dim - 0.38, 1.24),
                arrowprops=dict(arrowstyle='->', color='#fbbf24', lw=1.7, mutation_scale=11), zorder=8)

    # Total label below
    ax.text(x_ray_R_out - 0.14, 0.34, r"Total:  $\mathbf{\delta\theta_{\rm GR} \approx 1.75^{\prime\prime}}$",
            color='#fbbf24', fontsize=15.0, fontweight='bold', ha='right', va='center', zorder=8,
            path_effects=pe_bold)

    # Right Formula Card
    rect_res_R = FancyBboxPatch((right_x + 0.30, res_bot), card_w - 0.60, res_h,
                                boxstyle="round,pad=0.05,rounding_size=0.14",
                                facecolor='#78350f', edgecolor='#d97706', linewidth=1.5, zorder=4)
    ax.add_patch(rect_res_R)

    ax.text(right_x + card_w / 2, -0.36, "GENERAL RELATIVITY PREDICTION",
            color='#fde047', fontsize=14.5, fontweight='bold', ha='center', va='center', zorder=5)
    ax.text(right_x + card_w / 2, -0.92, r"$\delta\theta_{\rm GR} = \frac{4GM_\odot}{bc^2}$",
            color='#ffffff', fontsize=22.0, fontweight='bold', ha='center', va='center', zorder=5)

    rect_val_R = FancyBboxPatch((right_x + 0.50, badge_bot), card_w - 1.00, badge_h,
                                boxstyle="round,pad=0.04,rounding_size=0.10",
                                facecolor='#451a03', edgecolor='#f59e0b', linewidth=1.3, zorder=5)
    ax.add_patch(rect_val_R)
    ax.text(right_x + card_w / 2, badge_center,
            r"At solar limb ($\mathbf{b = R_\odot}$):   $\mathbf{\delta\theta_{\rm GR} \approx 1.75^{\prime\prime}}$",
            color='#fde047', fontsize=14.5, fontweight='bold', ha='center', va='center', zorder=6)

    # Right Notes Box
    rect_note_R = FancyBboxPatch((right_x + 0.28, note_bot), card_w - 0.56, note_h,
                                 boxstyle="round,pad=0.04,rounding_size=0.12",
                                 facecolor='#111827', edgecolor='#1f2937', linewidth=1.3, zorder=4)
    ax.add_patch(rect_note_R)

    rx_dot = right_x + 0.52
    rx_txt = right_x + 0.74
    ax.text(rx_dot, -2.62, "●", color='#fde047', fontsize=11.0, ha='center', va='center', zorder=5)
    ax.text(rx_txt, -2.62, "Both the temporal and spatial parts of",
            color='#fef08a', fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=5)
    ax.text(rx_txt, -2.96, "the spacetime geometry contribute to",
            color='#fef08a', fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=5)
    ax.text(rx_txt, -3.30, "the deflection of light rays.",
            color='#fef08a', fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=5)

    ax.text(rx_dot, -3.72, "●", color='#94a3b8', fontsize=11.0, ha='center', va='center', zorder=5)
    ax.text(rx_txt, -3.72, "Prediction is independent of the",
            color='#94a3b8', fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=5)
    ax.text(rx_txt, -4.06, "coordinate system used to describe",
            color='#94a3b8', fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=5)
    ax.text(rx_txt, -4.40, "the weak gravitational field.",
            color='#94a3b8', fontsize=14.0, fontweight='bold', ha='left', va='center', zorder=5)

    # =========================================================================
    # BOTTOM CALLOUT: THREE ESTIMATE BOXES
    # =========================================================================
    bot_w = 15.30
    bot_h = 1.84
    bot_x = -bot_w / 2.0
    bot_y = -6.96

    rect_bot = FancyBboxPatch((bot_x, bot_y), bot_w, bot_h, boxstyle="round,pad=0.04,rounding_size=0.16",
                              facecolor='#0b0f19', edgecolor='#4f46e5', linewidth=1.6, zorder=3)
    ax.add_patch(rect_bot)

    box_y = bot_y + 0.16
    box_h = 1.52

    # Left box: 1911 estimate -> 0.83″
    w_box1 = 4.72
    x_box1 = -7.42
    rect_b1 = FancyBboxPatch((x_box1, box_y), w_box1, box_h, boxstyle="round,pad=0.03,rounding_size=0.11",
                             facecolor='#082f49', edgecolor='#0284c7', linewidth=1.4, zorder=4)
    ax.add_patch(rect_b1)
    ax.text(x_box1 + w_box1 / 2, box_y + 1.04,
            "1911 estimate\n(solar parameters of 1911):",
            color='#bae6fd', fontsize=14.0, fontweight='bold', ha='center', va='center',
            zorder=5, linespacing=1.22)
    ax.text(x_box1 + w_box1 / 2, box_y + 0.34, "0.83″",
            color='#38bdf8', fontsize=22.0, fontweight='bold', ha='center', va='center', zorder=5)

    # Middle box: Modern solar parameters -> ≈ 0.87″
    w_box2 = 4.96
    x_box2 = -2.48
    rect_b2 = FancyBboxPatch((x_box2, box_y), w_box2, box_h, boxstyle="round,pad=0.03,rounding_size=0.11",
                             facecolor='#1e1b4b', edgecolor='#6366f1', linewidth=1.4, zorder=4)
    ax.add_patch(rect_b2)
    ax.text(0.0, box_y + 1.04,
            "Same 1911/Newtonian formula\nwith modern solar parameters:",
            color='#e0e7ff', fontsize=14.0, fontweight='bold', ha='center', va='center',
            zorder=5, linespacing=1.22)
    ax.text(0.0, box_y + 0.34, "≈ 0.87″",
            color='#38bdf8', fontsize=22.0, fontweight='bold', ha='center', va='center', zorder=5)

    # Right box: General relativity -> ≈ 1.75″
    w_box3 = 4.72
    x_box3 = 2.70
    rect_b3 = FancyBboxPatch((x_box3, box_y), w_box3, box_h, boxstyle="round,pad=0.03,rounding_size=0.11",
                             facecolor='#78350f', edgecolor='#d97706', linewidth=1.4, zorder=4)
    ax.add_patch(rect_b3)
    ax.text(x_box3 + w_box3 / 2, box_y + 1.04, "General relativity\n(1915/1916):",
            color='#fef08a', fontsize=14.0, fontweight='bold', ha='center', va='center',
            zorder=5, linespacing=1.22)
    ax.text(x_box3 + w_box3 / 2, box_y + 0.34, "≈ 1.75″",
            color='#fde047', fontsize=22.0, fontweight='bold', ha='center', va='center', zorder=5)

    # Outer border
    rect_border = Rectangle((x_min, y_min), x_max - x_min, y_max - y_min,
                            linewidth=1.5, edgecolor='#1e293b', facecolor='none', zorder=20)
    ax.add_patch(rect_border)

    # Save 2x
    plt.savefig(out_2x, dpi=200, facecolor=bg_color, edgecolor='none')
    plt.close(fig)

    # Downscale to 680px 1x
    with Image.open(out_2x) as img:
        w, h = img.size
        new_h = int(h * (680.0 / w))
        img_680 = img.resize((680, new_h), Image.Resampling.LANCZOS)
        img_680.save(out_1x, optimize=True)

    print(f"Generated {out_1x} ({img_680.size}) and {out_2x} ({w}x{h})")


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else None
    generate_comparison_diagram(out_dir=out_dir)
