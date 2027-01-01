#!/usr/bin/env python3
"""
Generate Infographic: Why the 5:2 Near-Commensurability Produces a Slow Variation
Visualizing the Great Inequality of Jupiter and Saturn:
Left Panel: Orbital commensurability (5 P_J ≈ 2 P_S) and phase mismatch.
Right Panel: Slow angular combination phi = 2*lambda_J - 5*lambda_S, rate dphi/dt = 2*n_J - 5*n_S,
             and the resulting ~900-year long-period modulation.

Medium 680px width @ 280 DPI, Dark Astrophysics aesthetic.
"""

import os
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.patheffects as pe
import numpy as np

# -------------------------------------------------------------------------
# PALETTE & AESTHETICS (Dark Astrophysics Theme)
# -------------------------------------------------------------------------
BG_COLOR       = "#0a0e17"       # Cosmic deep background
BG_PANEL       = "#111726"       # Panel plot canvas
BG_CARD        = "#0d1422"       # Bottom / callout card
BORDER         = "#1e293b"       # Panel border
BORDER_LIGHT   = "#334155"       # Highlight border
TEXT_TITLE     = "#f8fafc"       # Pure white
TEXT_SUB       = "#94a3b8"       # Cool slate grey
TEXT_BODY      = "#cbd5e1"       # Light body text

SUN_CORE       = "#fef08a"       # Bright yellow
SUN_GLOW       = "#f59e0b"       # Warm amber glow
JUPITER_COLOR  = "#38bdf8"       # Cyan for Jupiter
JUPITER_GLOW   = "#0284c7"       # Cyan glow
SATURN_COLOR   = "#fbbf24"       # Warm Gold for Saturn
SATURN_GLOW    = "#d97706"       # Amber glow
GOLD_ACCENT    = "#fbbf24"       # Warm Gold accent
ROSE_ACCENT    = "#f43f5e"       # Coral Rose for mismatch / beats
EMERALD        = "#10b981"       # Emerald green for period / coherence

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['DejaVu Sans', 'Arial', 'Helvetica'],
    'mathtext.fontset': 'dejavusans',
    'text.color': TEXT_BODY,
    'axes.labelcolor': TEXT_BODY,
    'xtick.color': TEXT_SUB,
    'ytick.color': TEXT_SUB,
})

def generate_figure(output_path="images/great_inequality_commensurability.png"):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    
    # 14.2 x 8.0 inches @ 280 DPI: spacious widescreen for Medium 680px display & mobile
    fig = plt.figure(figsize=(14.2, 8.0), dpi=280, facecolor=BG_COLOR)
    
    # Header Titles
    fig.text(0.045, 0.960, "Why the 5:2 Near-Commensurability Produces a Slow Variation",
             fontsize=20.5, fontweight='bold', color=TEXT_TITLE, va='top')
    fig.text(0.045, 0.916,
             "How Jupiter and Saturn’s near 5:2 commensurability underlies the ~900-year Great Inequality",
             fontsize=13.0, color=TEXT_SUB, va='top')

    # Panel dimensions: 2 equal panels with comfortable spacing
    p_bottom = 0.065
    p_height = 0.815
    p_width  = 0.440
    p_gap    = 0.035
    p_left1  = 0.045
    p_left2  = p_left1 + p_width + p_gap

    ax1 = fig.add_axes([p_left1, p_bottom, p_width, p_height], facecolor=BG_PANEL)
    ax2 = fig.add_axes([p_left2, p_bottom, p_width, p_height], facecolor=BG_PANEL)

    for ax in [ax1, ax2]:
        for spine in ax.spines.values():
            spine.set_color(BORDER)
            spine.set_linewidth(1.3)

    # =========================================================================
    # LEFT PANEL: ORBITAL COMMENSURABILITY (5 P_J ≈ 2 P_S)
    # =========================================================================
    ax1.set_xlim(-3.1, 3.55)
    ax1.set_ylim(-3.0, 3.1)
    ax1.set_aspect('equal')
    ax1.set_xticks([])
    ax1.set_yticks([])

    # Panel Header
    ax1.text(0.045, 0.952, "(a) Orbital Commensurability: Near 5:2 Ratio",
             transform=ax1.transAxes, fontsize=14.5, fontweight='bold', color=TEXT_TITLE, va='top')
    ax1.text(0.045, 0.902, "5 Jupiter revolutions ≈ 2 Saturn revolutions (small accumulated mismatch)",
             transform=ax1.transAxes, fontsize=11.5, color=TEXT_SUB, va='top')

    # Orbit parameters
    r_j = 1.35
    r_s = 2.30
    theta = np.linspace(0, 2*np.pi, 360)

    # Orbit paths
    ax1.plot(r_j * np.cos(theta), r_j * np.sin(theta), color=JUPITER_GLOW, lw=1.5, ls='--', alpha=0.60)
    ax1.plot(r_s * np.cos(theta), r_s * np.sin(theta), color=SATURN_GLOW, lw=1.5, ls='--', alpha=0.60)

    # Orbit directional arrows
    for r_orb, col, th_arr in [(r_j, JUPITER_COLOR, np.pi * 0.58), (r_s, SATURN_COLOR, np.pi * 0.48)]:
        x_a = r_orb * np.cos(th_arr)
        y_a = r_orb * np.sin(th_arr)
        dx_a = -0.18 * np.sin(th_arr)
        dy_a = 0.18 * np.cos(th_arr)
        ax1.annotate("", xy=(x_a + dx_a, y_a + dy_a), xytext=(x_a, y_a),
                     arrowprops=dict(arrowstyle="->", color=col, lw=2.0, mutation_scale=14))

    # Central Sun with multi-layer glow
    for rad, alph in [(0.34, 0.08), (0.24, 0.18), (0.15, 0.35)]:
        glow = patches.Circle((0, 0), rad, facecolor=SUN_GLOW, edgecolor='none', alpha=alph)
        ax1.add_patch(glow)
    sun = patches.Circle((0, 0), 0.095, facecolor=SUN_CORE, edgecolor=SUN_GLOW, lw=1.2)
    ax1.add_patch(sun)
    ax1.text(0, -0.26, "Sun", color=SUN_CORE, fontsize=11.0, ha='center', fontweight='bold')

    # Reference axis: Initial conjunction line at theta = 0
    ax1.plot([0, 2.55], [0, 0], color="#64748b", lw=1.3, ls=':', alpha=0.75)
    
    # Initial planet positions at t = 0 (ghost markers)
    ax1.plot(r_j, 0, 'o', color=JUPITER_COLOR, ms=7, alpha=0.35)
    ax1.plot(r_s, 0, 'o', color=SATURN_COLOR, ms=8, alpha=0.35)

    # Initial conjunction callout (cleanly to the right, well clear of Jupiter)
    ax1.annotate("Initial alignment\n(t = 0)",
                 xy=(r_s, 0.0), xytext=(2.45, -0.44),
                 arrowprops=dict(arrowstyle="->", color="#94a3b8", lw=1.1, shrinkA=3, shrinkB=4),
                 fontsize=9.6, color="#94a3b8", va='top', ha='center', style='italic')

    # State after ~59 years:
    th_mismatch = np.radians(16.0)

    # Line showing Saturn's position after 5 Jupiter periods
    x_s_new = r_s * np.cos(th_mismatch)
    y_s_new = r_s * np.sin(th_mismatch)
    ax1.plot([0, x_s_new * 1.14], [0, y_s_new * 1.14], color=ROSE_ACCENT, lw=1.3, ls='-', alpha=0.80)

    # Mismatch arc between theta=0 and th_mismatch at Saturn's orbit
    arc_theta = np.linspace(0, th_mismatch, 50)
    r_arc = r_s * 0.86
    ax1.plot(r_arc * np.cos(arc_theta), r_arc * np.sin(arc_theta), color=ROSE_ACCENT, lw=1.6)
    ax1.annotate("", xy=(r_arc * np.cos(th_mismatch), r_arc * np.sin(th_mismatch)),
                 xytext=(r_arc * np.cos(th_mismatch * 0.4), r_arc * np.sin(th_mismatch * 0.4)),
                 arrowprops=dict(arrowstyle="->", color=ROSE_ACCENT, lw=1.5, mutation_scale=11))

    # Callout for mismatch (centered in upper empty quadrant, well inside panel border)
    ax1.annotate("Small accumulated\nphase mismatch (~16°)",
                 xy=(r_arc * np.cos(th_mismatch * 0.5), r_arc * np.sin(th_mismatch * 0.5)),
                 xytext=(1.10, 1.55),
                 arrowprops=dict(arrowstyle="->", color=ROSE_ACCENT, lw=1.3, shrinkA=3, shrinkB=4),
                 fontsize=10.5, color=ROSE_ACCENT, ha='center', va='center', fontweight='bold',
                 bbox=dict(boxstyle='round,pad=0.40', facecolor='#260f16', edgecolor='#9f1239', alpha=0.92, lw=1.1))

    # Planet positions after cycle:
    # Jupiter completed 5 full revs (placed lower with ample clearance from both Sun and Jupiter)
    p_j = patches.Circle((r_j, 0), 0.10, facecolor=JUPITER_COLOR, edgecolor="#e0f2fe", lw=1.4, zorder=5)
    ax1.add_patch(p_j)
    ax1.text(1.20, -0.38, "Jupiter\n(5 full revs)", color=JUPITER_COLOR, fontsize=10.2,
             ha='center', va='top', fontweight='bold')

    # Saturn after 5 Jupiter revs (at theta = th_mismatch, label shifted slightly right with ample breathing room)
    p_s = patches.Circle((x_s_new, y_s_new), 0.115, facecolor=SATURN_COLOR, edgecolor="#fef08a", lw=1.4, zorder=5)
    ax1.add_patch(p_s)
    # Saturn ring schematic
    ring = patches.Ellipse((x_s_new, y_s_new), 0.42, 0.13, angle=24, facecolor='none',
                           edgecolor=SATURN_COLOR, lw=1.3, alpha=0.85, zorder=6)
    ax1.add_patch(ring)
    ax1.text(x_s_new + 0.32, y_s_new + 0.16, "Saturn\n(≈ 2 revs)", color=SATURN_COLOR, fontsize=10.5,
             ha='left', va='center', fontweight='bold')

    # Info card in bottom-left corner
    info_text = (
        "Orbital Periods:\n"
        "• Jupiter:  P_J ≈ 11.86 yr   (5 P_J ≈ 59.3 yr)\n"
        "• Saturn:   P_S ≈ 29.46 yr   (2 P_S ≈ 58.9 yr)\n"
        "• 5 P_J ≈ 2 P_S : Configuration almost repeats,\n"
        "  leaving a small accumulated phase mismatch"
    )
    ax1.text(0.04, 0.04, info_text, transform=ax1.transAxes, fontsize=10.2, color=TEXT_BODY,
             va='bottom', ha='left', family='monospace',
             bbox=dict(boxstyle='round,pad=0.50', facecolor=BG_CARD, edgecolor=BORDER_LIGHT, alpha=0.96, lw=1.1))

    # =========================================================================
    # RIGHT PANEL: SLOW BEAT & THE GREAT INEQUALITY
    # =========================================================================
    ax2.set_xticks([])
    ax2.set_yticks([])

    # Panel Header
    ax2.text(0.045, 0.952, "(b) Slow Beat: The Great Inequality",
             transform=ax2.transAxes, fontsize=14.5, fontweight='bold', color=TEXT_TITLE, va='top')
    ax2.text(0.045, 0.902, "Slow angular combination and centuries-long perturbation",
             transform=ax2.transAxes, fontsize=11.5, color=TEXT_SUB, va='top')

    # Top Box: Mathematical variable representation & note
    math_box_text = (
        r"$\mathbf{Slow\ orbital\text{-}angle\ combination:}\quad \phi = 2\lambda_{\mathrm{J}} - 5\lambda_{\mathrm{S}}$" "\n"
        r"$\mathbf{Rate\ of\ change:}\quad \dot{\phi} \simeq 2n_{\mathrm{J}} - 5n_{\mathrm{S}} \approx -0.4^\circ / \mathrm{year}$" "\n"
        r"$\mathit{(slow\ resonance\ angle\ produces\ centuries\text{-}long\ perturbation)}$"
    )
    ax2.text(0.045, 0.835, math_box_text, transform=ax2.transAxes, fontsize=11.2, color=TEXT_BODY,
             va='top', ha='left', linespacing=1.32,
             bbox=dict(boxstyle='round,pad=0.50', facecolor='#0d1726', edgecolor='#0284c7', alpha=0.94, lw=1.1))

    # Flow sequence badge (centered, balanced, safely within panel borders)
    flow_text = (
        r"$\mathbf{5:2\ Commensurability}\ \longrightarrow\ (2n_{\mathrm{J}} - 5n_{\mathrm{S}})\ \mathrm{small}\ \longrightarrow\ \dot{\phi}\ \mathrm{slow}\ \longrightarrow\ \mathbf{\sim 900\text{-}yr\ beat}$"
    )
    ax2.text(0.50, 0.615, flow_text, transform=ax2.transAxes, fontsize=10.0, color=GOLD_ACCENT,
             va='top', ha='center', fontweight='bold',
             bbox=dict(boxstyle='round,pad=0.38', facecolor='#201a09', edgecolor='#b45309', alpha=0.94, lw=1.0))

    # Sub-axis for the long-period modulation curve (bottom portion of right panel)
    sub_ax = ax2.inset_axes([0.08, 0.08, 0.88, 0.46], facecolor='#0a0f1c')
    for spine in sub_ax.spines.values():
        spine.set_color(BORDER_LIGHT)
        spine.set_linewidth(1.1)

    # Time series: 0 to 1800 years (two 900-year cycles)
    t_span = np.linspace(0, 1800, 1000)
    T_beat = 883.0  # ~900 years
    pert_jupiter = np.sin(2 * np.pi * t_span / T_beat)
    pert_saturn  = -np.sin(2 * np.pi * t_span / T_beat)

    sub_ax.axhline(0, color='#334155', lw=0.9, ls=':')
    
    # Curves (explicitly schematic variations)
    sub_ax.plot(t_span, pert_jupiter, color=JUPITER_COLOR, lw=2.2, label="Schematic Jupiter variation")
    sub_ax.plot(t_span, pert_saturn, color=SATURN_COLOR, lw=2.2, ls='--', label="Schematic Saturn variation")

    sub_ax.set_xlim(0, 1800)
    sub_ax.set_ylim(-1.45, 1.85)
    sub_ax.set_xlabel("Time (years)", fontsize=11.5, color=TEXT_SUB, labelpad=5, fontweight='bold')
    sub_ax.set_ylabel("Schematic perturbation", fontsize=11.0, color=TEXT_SUB, labelpad=5, fontweight='bold')
    sub_ax.set_xticks([0, 300, 600, 900, 1200, 1500, 1800])
    sub_ax.set_yticks([-1.0, 0.0, 1.0])
    sub_ax.set_yticklabels(["-1.0", "0.0", "+1.0"], fontsize=10.0, color=TEXT_SUB)
    sub_ax.tick_params(colors=TEXT_SUB, labelsize=10.0, length=3.5)

    # 900-year period bracket & label (pushed right, vertically aligned with arrow start)
    y_bkt = 1.22
    x_arr_start = 18.0
    sub_ax.annotate("", xy=(T_beat, y_bkt), xytext=(x_arr_start, y_bkt),
                    arrowprops=dict(arrowstyle="<->", color=EMERALD, lw=1.8))
    sub_ax.text(x_arr_start, y_bkt + 0.10, "Long-period modulation: ~900 years",
                color=EMERALD, fontsize=10.2, ha='left', va='bottom', fontweight='bold')

    # Short observational window highlight (mimicking Halley's puzzle)
    t_obs_start = 120
    t_obs_end = 240
    sub_ax.axvspan(t_obs_start, t_obs_end, color='#f43f5e', alpha=0.18)
    sub_ax.annotate("A short segment of the long cycle\ncan resemble a secular drift\n(Halley's historical puzzle)",
                    xy=(180, 0.95), xytext=(470, 0.40),
                    arrowprops=dict(arrowstyle="->", color=ROSE_ACCENT, lw=1.3, shrinkA=3, shrinkB=4),
                    fontsize=10.2, color=ROSE_ACCENT, ha='left', va='center',
                    bbox=dict(boxstyle='round,pad=0.38', facecolor='#260f16', edgecolor='#9f1239', alpha=0.92, lw=1.0))

    # Legend inside sub-axis with schematic note
    leg = sub_ax.legend(loc='lower center', bbox_to_anchor=(0.50, 0.05),
                        ncol=2, fontsize=10.0, framealpha=0.92,
                        facecolor=BG_CARD, edgecolor=BORDER_LIGHT, handlelength=1.6)
    for text in leg.get_texts():
        text.set_color(TEXT_BODY)
    sub_ax.text(0.50, 0.015, "schematic long-period modulation",
                transform=sub_ax.transAxes, fontsize=8.8, color=TEXT_SUB,
                ha='center', va='bottom', style='italic')

    plt.savefig(output_path, dpi=280, facecolor=BG_COLOR, bbox_inches='tight')
    plt.close()
    print(f"Saved figure to {output_path}")

if __name__ == "__main__":
    generate_figure()

