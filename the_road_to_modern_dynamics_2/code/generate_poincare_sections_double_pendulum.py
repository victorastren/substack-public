#!/usr/bin/env python3
r"""
Generate infographic for Article 2:
"From Regular Motion to Chaos: Poincaré Sections of the Double Pendulum"

Matches the visual hierarchy and design of existing figures:
- Canvas: 18.0 x 9.8 inches at 240 DPI
- Editorial Card Containers with colored header accent bars and circular letter badges (A, B, C)
- Typography hierarchy strictly matching CRTBP & Poincaré return map figures:
  * Main title: 22.5 pt bold (Navy #0f172a)
  * Subtitle: 16.5 pt italic (Dark Slate #1e293b)
  * Panel Badge letter: 16.0 pt bold (White on colored badge)
  * Panel Title: 17.5 pt bold (Navy #0f172a)
  * Panel Subtitle / Energy: 15.0 pt bold
  * Axis labels: 16.5 pt bold (Dark Slate #1e293b)
  * Axis ticks: 14.5 pt bold (Slate #334155)
  * Legend text: 15.0 pt bold
  * Minimum font size strictly >= 14.5 pt across the entire figure!
"""

import json
import pickle
import sys
import time
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.patheffects as pe
from matplotlib.lines import Line2D
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_PNG = SCRIPT_DIR.parent / "images" / "poincare_sections_double_pendulum.png"
DEFAULT_JSON = SCRIPT_DIR / "poincare_sections_metadata.json"
CACHE_FILE = SCRIPT_DIR / "poincare_sim_cache.pkl"
ISLAND_CACHE = SCRIPT_DIR / "island_orbits.pkl"

def generate_figure(output_png=DEFAULT_PNG, output_json=DEFAULT_JSON):
    output_png = Path(output_png)
    output_json = Path(output_json)
    output_png.parent.mkdir(parents=True, exist_ok=True)
    
    if not CACHE_FILE.exists():
        print(f"Error: Cache file {CACHE_FILE} not found. Please run with simulation first.")
        sys.exit(1)
        
    print(f"Loading simulation data from cache: {CACHE_FILE}")
    with open(CACHE_FILE, 'rb') as f:
        cached_data = pickle.load(f)
        all_results = cached_data['all_results']
        metadata = cached_data['metadata']

    # Curated Editorial Palette matching Article 2 style
    NAVY = '#0f172a'          # Deep slate navy for main headings
    DARK_SLATE = '#1e293b'    # Body text & subheaders
    SLATE = '#334155'         # Secondary text & tick labels
    BORDER_CARD = '#cbd5e1'   # Card border
    BG_CARD = '#f8fafc'       # Light background for panels
    BG_BOX = '#ffffff'        # Pure white for plot areas

    # Panel accent themes
    EMERALD_ACCENT = '#059669' # Emerald for Regular regime (Panel A)
    EMERALD_LIGHT = '#ecfdf5'  # Soft emerald tint
    EMERALD_BORDER = '#6ee7b7' # Emerald border

    BLUE_ACCENT = '#2563eb'   # Primary blue for Mixed dynamics (Panel B)
    BLUE_LIGHT = '#eff6ff'    # Soft blue tint
    BLUE_BORDER = '#93c5fd'   # Blue border

    PURPLE_ACCENT = '#6366f1' # Indigo / Purple for Chaotic regions (Panel C)
    PURPLE_LIGHT = '#eef2ff'  # Soft purple tint
    PURPLE_BORDER = '#a5b4fc' # Purple border

    # Trajectory point colors
    COLOR_REG = '#059669'      # Rich Emerald for regular invariant curves
    COLOR_CHAOS = '#475569'    # Deep Slate for chaotic point clouds
    COLOR_BOUND = '#94a3b8'    # Subtle dashed boundary line

    # Matplotlib styling for publication quality (real TeX rendering)
    plt.rcParams.update({
        'text.usetex': True,
        'text.latex.preamble': (
            r'\usepackage[utf8]{inputenc}'
            r'\usepackage[T1]{fontenc}'
            r'\usepackage{amsmath,amssymb}'
            r'\usepackage{helvet}'
            r'\renewcommand{\familydefault}{\sfdefault}'
        ),
        'font.family': 'sans-serif',
        'axes.edgecolor': '#94a3b8',
        'axes.linewidth': 1.3,
    })

    # High-resolution widescreen canvas (18.0 x 10.8 in at 240 DPI)
    fig_w = 18.0
    fig_h = 10.8
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=240, facecolor='#ffffff')

    # Main Header
    fig.text(0.5, 0.955,
             r"\textbf{Poincaré Sections of the Double Pendulum at Different Energies}",
             fontsize=27.0, color=NAVY, ha='center', va='center')

    # Background axis for panel cards, header accent bars, and badges
    ax_bg = fig.add_axes([0, 0, 1, 1], zorder=0)
    ax_bg.set_xlim(0, 1)
    ax_bg.set_ylim(0, 1)
    ax_bg.axis('off')

    # 3 equal cards of width 0.304 each (matching CRTBP and return map layout)
    y_card = 0.144
    h_card = 0.766

    x1 = 0.024
    w1 = 0.304
    x2 = 0.348
    w2 = 0.304
    x3 = 0.672
    w3 = 0.304

    panels_spec = [
        (x1, w1, 0.5, "A", r"\textbf{Low Energy}", r"$\boldsymbol{\mathcal{E} = 0.5}$",
         '#047857', EMERALD_LIGHT, EMERALD_BORDER,
         {'xlim': (-0.85, 0.85), 'ylim': (-1.65, 1.65)}),
        (x2, w2, 1.2, "B", r"\textbf{Intermediate Energy}", r"$\boldsymbol{\mathcal{E} = 1.2}$",
         '#1d4ed8', BLUE_LIGHT, BLUE_BORDER,
         {'xlim': (-1.35, 1.35), 'ylim': (-2.65, 2.65)}),
        (x3, w3, 2.0, "C", r"\textbf{Higher Energy}", r"$\boldsymbol{\mathcal{E} = 2.0}$",
         '#4338ca', PURPLE_LIGHT, PURPLE_BORDER,
         {'xlim': (-1.85, 1.85), 'ylim': (-3.55, 3.55)}),
    ]

    for px, pw, E, num, title, subtitle, acc_color, bg_tint, bdr_color, lim in panels_spec:
        # 1. Card container
        card_rect = patches.FancyBboxPatch(
            (px, y_card), pw, h_card,
            boxstyle="round,pad=0.0,rounding_size=0.014",
            facecolor=BG_CARD, edgecolor=BORDER_CARD, linewidth=1.4,
            zorder=1
        )
        ax_bg.add_patch(card_rect)

        # 2. Header accent bar
        hbar_h = 0.098
        hbar_y = y_card + h_card - hbar_h
        hbar_rect = patches.FancyBboxPatch(
            (px, hbar_y), pw, hbar_h,
            boxstyle="round,pad=0.0,rounding_size=0.014",
            facecolor=bg_tint, edgecolor=bdr_color, linewidth=1.2,
            zorder=2
        )
        ax_bg.add_patch(hbar_rect)

        # 3. True circular Badge (A, B, C) using aspect-corrected Ellipse
        badge_d = 0.042
        badge_x = px + 0.025
        badge_y = hbar_y + hbar_h / 2
        badge_c = patches.Ellipse(
            (badge_x, badge_y),
            width=badge_d * (fig_h / fig_w), height=badge_d,
            facecolor=acc_color, edgecolor='none',
            zorder=3
        )
        ax_bg.add_patch(badge_c)
        ax_bg.text(badge_x, badge_y, rf"\textbf{{{num}}}", fontsize=19.5,
                   color='#ffffff', ha='center', va='center', zorder=4)

        # 4. Title & Subtitle with enlarged bold hierarchy
        text_x = badge_x + 0.021
        ax_bg.text(text_x, badge_y + 0.021, title,
                   fontsize=21.0, color=NAVY, ha='left', va='center', zorder=4)
        ax_bg.text(text_x, badge_y - 0.022, subtitle,
                   fontsize=22.0, color=acc_color, ha='left', va='center', zorder=4)

        # 5. Dedicated Plot Axis inside the Card
        # Generous left padding so enlarged y-axis label clears card border cleanly
        ax_left = px + 0.068
        ax_width = pw - 0.084
        ax_bottom = y_card + 0.088
        ax_height = hbar_y - ax_bottom - 0.024

        ax = fig.add_axes([ax_left, ax_bottom, ax_width, ax_height], facecolor=BG_BOX, zorder=3)
        res_list = all_results[E]

        # Accessible boundary curve
        th1_grid = np.linspace(-np.pi, np.pi, 600)
        T_grid = E - 2.0 * (1.0 - np.cos(th1_grid))
        valid = T_grid >= 0
        if np.any(valid):
            th_v = th1_grid[valid]
            p_bound = np.sqrt(4.0 * T_grid[valid])
            ax.plot(th_v, p_bound, color=COLOR_BOUND, linestyle='--', lw=1.3, zorder=2)
            ax.plot(th_v, -p_bound, color=COLOR_BOUND, linestyle='--', lw=1.3, zorder=2)

        # Chaotic trajectories (background layer)
        chaos_alpha = 0.35 if E == 1.2 else 0.45
        chaos_s = 1.0 if E == 1.2 else 1.1
        for r in res_list:
            if r['is_chaotic']:
                pts = r['pts']
                ax.scatter(pts[:, 0], pts[:, 1], s=chaos_s, color=COLOR_CHAOS,
                           alpha=chaos_alpha, edgecolors='none', rasterized=True, zorder=3)

        # Regular trajectories (foreground layer)
        reg_alpha = 0.48 if E == 1.2 else 0.85
        reg_s = 1.8 if E == 1.2 else 2.2
        for r in res_list:
            if not r['is_chaotic']:
                pts = r['pts']
                ax.scatter(pts[:, 0], pts[:, 1], s=reg_s, color=COLOR_REG,
                           alpha=reg_alpha, edgecolors='none', rasterized=True, zorder=4)

        # In Panel B, highlight the numerically verified period-3 resonance chain
        if E == 1.2:
            # 1. Targeted sampling around the period-3 elliptic orbit to display nested island curves
            if ISLAND_CACHE.exists():
                with open(ISLAND_CACHE, 'rb') as f:
                    island_orbits = pickle.load(f)
                for orb in island_orbits:
                    ax.scatter(orb[:, 0], orb[:, 1], s=2.5, color='#d97706',
                               alpha=0.92, edgecolors='none', rasterized=True, zorder=6)

            ell_pts = np.array([
                [0.330966, -0.341879],
                [-0.820423, -0.324816],
                [0.540800, -1.461239]
            ])
            hyp_pts = np.array([
                [0.000000, -0.393529],
                [-0.846369, -0.873638],
                [0.846369, -0.873638]
            ])
            # Periodic points: slightly smaller, crisp markers
            ax.scatter(ell_pts[:, 0], ell_pts[:, 1], s=42, color='#f59e0b',
                       edgecolors=NAVY, linewidth=1.3, zorder=9)
            ax.scatter(hyp_pts[:, 0], hyp_pts[:, 1], s=48, marker='x',
                       color='#dc2626', linewidth=2.0, zorder=9)

            # Explicit labels for elliptic periodic centers E_1, E_2, E_3 (white halo bbox for TeX)
            e_bbox = dict(boxstyle='round,pad=0.10', facecolor='#ffffff', edgecolor='none', alpha=0.88)
            ax.text(0.45, -0.32, r'$\boldsymbol{E_1}$', fontsize=16.5, color=NAVY,
                    ha='left', va='center', bbox=e_bbox, zorder=11)
            ax.text(-0.96, -0.26, r'$\boldsymbol{E_2}$', fontsize=16.5, color=NAVY,
                    ha='right', va='center', bbox=e_bbox, zorder=11)
            ax.text(0.67, -1.48, r'$\boldsymbol{E_3}$', fontsize=16.5, color=NAVY,
                    ha='left', va='center', bbox=e_bbox, zorder=11)

            # Enlarged callout in the upper-right whitespace explaining the period-3 cycle
            callout_text = (
                r"\textbf{Period-3 resonance chain}" "\n"
                r"$E_1 \to E_2 \to E_3 \to E_1$"
            )
            ax.text(1.30, 2.58, callout_text,
                    ha='right', va='top',
                    fontsize=14.5, color=NAVY, linespacing=1.22,
                    bbox=dict(boxstyle='round,pad=0.24', facecolor='#ffffff',
                              edgecolor='#cbd5e1', alpha=0.96, lw=1.1),
                    zorder=12)

        ax.set_xlim(lim['xlim'])
        ax.set_ylim(lim['ylim'])
        ax.grid(True, linestyle=':', alpha=0.40, color='#cbd5e1', zorder=1)

        # Clean, well-spaced tick intervals
        if E == 0.5:
            ax.set_xticks([-0.6, -0.3, 0.0, 0.3, 0.6])
            ax.set_yticks([-1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5])
        elif E == 1.2:
            ax.set_xticks([-1.0, -0.5, 0.0, 0.5, 1.0])
            ax.set_yticks([-2.0, -1.0, 0.0, 1.0, 2.0])
        elif E == 2.0:
            ax.set_xticks([-1.5, -0.75, 0.0, 0.75, 1.5])
            ax.set_yticks([-3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0])

        # Axis typography strictly matching enlarged hierarchy
        ax.set_xlabel(r"$\theta_1$ \textbf{(rad)}", fontsize=19.5, color=DARK_SLATE, labelpad=6)
        ax.set_ylabel(r"$p_1$ \textbf{(normalized)}", fontsize=19.5, color=DARK_SLATE, labelpad=5)
        ax.tick_params(axis='both', which='major', labelsize=16.0, colors=SLATE, length=5, width=1.3)

    # Shared bottom legend plaque spanning beneath cards (enlarged 19.5 pt typography)
    leg_x = 0.024
    leg_w = 0.952
    leg_h = 0.118
    leg_y = 0.014

    leg_rect = patches.FancyBboxPatch(
        (leg_x, leg_y), leg_w, leg_h,
        boxstyle="round,pad=0.0,rounding_size=0.012",
        facecolor='#f8fafc', edgecolor=BORDER_CARD, linewidth=1.2,
        zorder=2
    )
    ax_bg.add_patch(leg_rect)

    # Balanced vertical positions for 2-row layout (Row 2 col 1 wraps onto 2 lines)
    y_row1 = leg_y + leg_h * 0.75
    y_row2 = leg_y + leg_h * 0.30

    # Column 1 (Left-aligned for both rows)
    x_c1 = leg_x + 0.022
    # Row 1 Col 1: Regular trajectories
    ax_bg.plot(x_c1, y_row1, marker='o', markersize=10.5, color=COLOR_REG, markeredgecolor='none', zorder=4)
    ax_bg.text(x_c1 + 0.016, y_row1, r"\textbf{Regular trajectories}",
               fontsize=19.5, color=DARK_SLATE, va='center', zorder=4)

    # Row 2 Col 1: Resonance islands (wrapped onto 2 balanced lines for generous spacing)
    ell_patch = patches.Ellipse(
        (x_c1, y_row2), width=0.017, height=0.030, angle=0,
        edgecolor='#d97706', facecolor='#fef3c7', alpha=0.45, linewidth=1.9,
        zorder=4
    )
    ax_bg.add_patch(ell_patch)
    ax_bg.plot(x_c1, y_row2, marker='o', markersize=6.5, color='#f59e0b',
               markeredgecolor=NAVY, markeredgewidth=1.2, zorder=5)
    ax_bg.text(x_c1 + 0.016, y_row2,
               r"\textbf{Resonance islands (amber curves}" "\n"
               r"\textbf{surrounding elliptic periodic points)}",
               fontsize=19.5, color=DARK_SLATE, va='center', linespacing=1.20, zorder=4)

    # Column 2 (Left-aligned for both rows)
    x_c2 = leg_x + 0.435
    # Row 1 Col 2: Chaotic trajectories
    ax_bg.plot(x_c2, y_row1, marker='o', markersize=10.5, color=COLOR_CHAOS, markeredgecolor='none', zorder=4)
    ax_bg.text(x_c2 + 0.016, y_row1, r"\textbf{Chaotic trajectories}",
               fontsize=19.5, color=DARK_SLATE, va='center', zorder=4)

    # Row 2 Col 2: Hyperbolic periodic points
    ax_bg.plot(x_c2, y_row2, marker='x', markersize=11.5, color='#dc2626', markeredgewidth=2.6, zorder=4)
    ax_bg.text(x_c2 + 0.016, y_row2, r"\textbf{Hyperbolic periodic points}",
               fontsize=19.5, color=DARK_SLATE, va='center', zorder=4)

    # Column 3 (Centered vertically across both rows, wrapped on 2 balanced lines)
    x_c3 = leg_x + 0.755
    y_c3 = leg_y + leg_h * 0.50
    ax_bg.plot([x_c3 - 0.010, x_c3 + 0.010], [y_c3, y_c3], color=COLOR_BOUND, linestyle='--', lw=2.4, zorder=4)
    ax_bg.text(x_c3 + 0.018, y_c3,
               r"\textbf{Accessible boundary}" "\n"
               r"$\boldsymbol{(\dot{\theta}_2 = 0)}$",
               fontsize=19.5, color=DARK_SLATE, ha='left', va='center', linespacing=1.24, zorder=4)

    print("Saving PNG to", output_png)
    fig.savefig(output_png, dpi=240, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close(fig)
    print("Generation complete!")

if __name__ == "__main__":
    generate_figure()
