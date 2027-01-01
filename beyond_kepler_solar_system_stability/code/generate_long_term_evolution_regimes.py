#!/usr/bin/env python3
"""
Generate Infographic: Different Forms of Long-Term Orbital Evolution
Visualizing three distinct dynamical regimes in celestial mechanics:
(a) Bounded quasiperiodic motion: multi-frequency regular oscillation within finite bounds
(b) Secular growth: persistent long-term drift beyond the initial range
(c) Chaotic but bounded motion: exponential divergence of nearby trajectories within fixed bounds

Medium 680px width @ 280 DPI, Dark Astrophysics aesthetic.
"""

import os
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from scipy.integrate import solve_ivp

# -------------------------------------------------------------------------
# PALETTE & AESTHETICS (Dark Astrophysics Theme)
# -------------------------------------------------------------------------
BG_COLOR       = "#0a0e17"       # Cosmic deep background
BG_PANEL       = "#111726"       # Panel plot canvas
BG_CARD        = "#0d131f"       # Bottom / callout card
BORDER         = "#1e293b"       # Panel border
BORDER_LIGHT   = "#334155"       # Highlight border
TEXT_TITLE     = "#f8fafc"       # Pure white
TEXT_SUB       = "#94a3b8"       # Cool slate grey
TEXT_BODY      = "#cbd5e1"       # Light body text

CYAN_PRIMARY   = "#38bdf8"       # Bright Cyan (Primary trajectory)
CYAN_GLOW      = "#0284c7"       # Cyan glow
ROSE_ACCENT    = "#f43f5e"       # Coral Rose (Diverging chaotic trajectory)
GOLD_ACCENT    = "#fbbf24"       # Warm Gold (Secular drift / highlights)
BOUND_LINE     = "#64748b"       # Slate dashed bound lines

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['DejaVu Sans', 'Arial', 'Helvetica'],
    'mathtext.fontset': 'dejavusans',
    'text.color': TEXT_BODY,
    'axes.labelcolor': TEXT_BODY,
    'xtick.color': TEXT_SUB,
    'ytick.color': TEXT_SUB,
})

def generate_figure(output_path="images/long_term_orbital_evolution.png"):
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    
    # Expanded canvas (14.2 x 6.8 in) for generous padding and mobile readability
    fig = plt.figure(figsize=(14.2, 6.8), dpi=280, facecolor=BG_COLOR)
    
    # Header Titles
    fig.text(0.045, 0.955, "Different Forms of Long-Term Orbital Evolution",
             fontsize=20.5, fontweight='bold', color=TEXT_TITLE, va='top')
    fig.text(0.045, 0.908,
             "Distinguishing bounded motion, secular growth, and chaotic sensitivity in planetary dynamics",
             fontsize=13.0, color=TEXT_SUB, va='top')

    # Dimensions: 3 panels side by side with ample spacing
    p_bottom = 0.13
    p_height = 0.725
    p_width  = 0.288
    p_gap    = 0.032
    p_left1  = 0.045
    p_left2  = p_left1 + p_width + p_gap
    p_left3  = p_left2 + p_width + p_gap

    ax_a = fig.add_axes([p_left1, p_bottom, p_width, p_height], facecolor='none')
    ax_b = fig.add_axes([p_left2, p_bottom, p_width, p_height], facecolor='none')
    ax_c = fig.add_axes([p_left3, p_bottom, p_width, p_height], facecolor='none')

    # Styled card panels as background patches in each axis
    for ax in [ax_a, ax_b, ax_c]:
        card = patches.FancyBboxPatch(
            (0, 0), 1, 1,
            boxstyle="round,pad=0.0,rounding_size=0.025",
            facecolor=BG_PANEL, edgecolor=BORDER_LIGHT, linewidth=1.2,
            transform=ax.transAxes, zorder=-10, clip_on=False
        )
        ax.add_patch(card)

    panels = [
        (ax_a, "(a) Bounded quasiperiodic", "Multi-frequency regular oscillation within finite bounds"),
        (ax_b, "(b) Secular growth", "Persistent long-term drift beyond initial bounds"),
        (ax_c, "(c) Chaotic but bounded", "Exponential sensitivity to initial conditions")
    ]

    t_max = 90.0
    n_pts = 2000
    t = np.linspace(0, t_max, n_pts)

    # Common Y limits across all 3 panels for direct visual comparison
    y_min, y_max = -0.06, 1.18
    y_bound_upper = 0.88
    y_bound_lower = 0.12

    for ax, title_str, subtitle_str in panels:
        ax.set_xlim(0, t_max)
        ax.set_ylim(y_min, y_max)
        
        # Transparent spines to let FancyBboxPatch frame each card
        for spine in ax.spines.values():
            spine.set_visible(False)
        
        ax.tick_params(colors=TEXT_SUB, labelsize=10.0, length=3.5)
        ax.set_xlabel("Time", fontsize=11.5, fontweight='bold', color=TEXT_SUB, labelpad=7)

        # Panel Headers
        ax.text(0.045, 0.948, title_str, transform=ax.transAxes,
                fontsize=14.5, fontweight='bold', color=TEXT_TITLE, va='top')
        ax.text(0.045, 0.886, subtitle_str, transform=ax.transAxes,
                fontsize=11.2, color=TEXT_SUB, va='top')

    # Y-axis labels and ticks on panel (a) only
    ax_a.set_ylabel("Orbital variable", fontsize=11.5, fontweight='bold', color=TEXT_SUB, labelpad=6)
    ax_a.tick_params(axis='y', which='both', left=True, labelleft=True, colors=TEXT_SUB, labelsize=10.0)
    for ax in [ax_b, ax_c]:
        ax.set_yticklabels([])
        ax.tick_params(axis='y', which='both', left=False)

    # ---------------------------------------------------------------------
    # PANEL (a): Bounded Quasiperiodic
    # ---------------------------------------------------------------------
    f1, f2, f3 = 0.38, 0.89, 1.77
    phi1, phi2, phi3 = 0.5, 2.1, 1.0
    y_a = 0.50 + 0.20 * np.sin(f1 * t + phi1) + 0.11 * np.cos(f2 * t + phi2) + 0.06 * np.sin(f3 * t + phi3)
    
    # Upper & lower bounds
    ax_a.axhline(y_bound_upper, color=BOUND_LINE, linestyle='--', linewidth=1.2, alpha=0.75)
    ax_a.axhline(y_bound_lower, color=BOUND_LINE, linestyle='--', linewidth=1.2, alpha=0.75)
    ax_a.text(t_max * 0.96, y_bound_upper + 0.02, "Upper bound", color=BOUND_LINE, fontsize=10.5,
              ha='right', va='bottom', style='italic')
    ax_a.text(t_max * 0.96, y_bound_lower + 0.022, "Lower bound", color=BOUND_LINE, fontsize=10.5,
              ha='right', va='bottom', style='italic')

    # Trajectory with glow
    ax_a.plot(t, y_a, color=CYAN_GLOW, linewidth=3.4, alpha=0.30)
    ax_a.plot(t, y_a, color=CYAN_PRIMARY, linewidth=2.0, label="Quasiperiodic orbit")

    # Key callout badge inside panel (a)
    ax_a.text(0.50, 0.075, "Bounded quasiperiodic evolution", transform=ax_a.transAxes,
              fontsize=10.5, color=CYAN_PRIMARY, ha='center', va='center', fontweight='bold',
              bbox=dict(boxstyle='round,pad=0.45', facecolor='#0d1f33', edgecolor='#0284c7', alpha=0.92, lw=1.1))

    # ---------------------------------------------------------------------
    # PANEL (b): Secular Growth
    # ---------------------------------------------------------------------
    drift = 0.0075 * t
    y_b = 0.22 + drift + 0.07 * np.sin(0.65 * t + 0.4) + 0.035 * np.cos(1.42 * t)

    # Initial reference band
    ax_b.axhline(0.33, color=BOUND_LINE, linestyle=':', linewidth=1.1, alpha=0.60)
    ax_b.axhline(0.12, color=BOUND_LINE, linestyle=':', linewidth=1.1, alpha=0.60)
    ax_b.fill_between([0, t_max * 0.35], 0.12, 0.33, color="#334155", alpha=0.18)
    ax_b.text(t_max * 0.04, 0.08, "Initial variation range", color=TEXT_SUB, fontsize=9.8,
              ha='left', va='top', style='italic')

    # Trajectory with glow
    ax_b.plot(t, y_b, color="#d97706", linewidth=3.4, alpha=0.30)
    ax_b.plot(t, y_b, color=GOLD_ACCENT, linewidth=2.0, label="Secular drift")

    # Key annotation arrow: Secular drift beyond the initial range
    ax_b.annotate("Secular drift beyond\nthe initial range",
                  xy=(t_max * 0.72, y_b[int(n_pts * 0.72)]),
                  xytext=(t_max * 0.40, 0.82),
                  arrowprops=dict(arrowstyle="->", color=GOLD_ACCENT, lw=1.4, shrinkA=4, shrinkB=4),
                  fontsize=10.5, color=GOLD_ACCENT, ha='center', va='center', fontweight='bold',
                  bbox=dict(boxstyle='round,pad=0.45', facecolor='#291e0a', edgecolor='#b45309', alpha=0.92, lw=1.1))

    # ---------------------------------------------------------------------
    # PANEL (c): Chaotic but Bounded
    # ---------------------------------------------------------------------
    def duffing(tau, s, delta=0.20, gamma=0.36, omega=1.0):
        return [s[1], s[0] - s[0]**3 - delta * s[1] + gamma * np.cos(omega * tau)]

    s1 = solve_ivp(duffing, (0, t_max), [0.3000, 0.2000], t_eval=t, rtol=1e-9, atol=1e-11)
    s2 = solve_ivp(duffing, (0, t_max), [0.3005, 0.2000], t_eval=t, rtol=1e-9, atol=1e-11)

    x1_raw = s1.y[0]
    x2_raw = s2.y[0]

    # Normalize to [0.18, 0.82] so both trajectories stay within bounds [0.12, 0.88]
    x_all = np.concatenate([x1_raw, x2_raw])
    x_min, x_max = x_all.min(), x_all.max()
    y1_c = 0.18 + (x1_raw - x_min) / (x_max - x_min) * (0.82 - 0.18)
    y2_c = 0.18 + (x2_raw - x_min) / (x_max - x_min) * (0.82 - 0.18)

    # Draw bounds matching panel (a)
    ax_c.axhline(y_bound_upper, color=BOUND_LINE, linestyle='--', linewidth=1.2, alpha=0.75)
    ax_c.axhline(y_bound_lower, color=BOUND_LINE, linestyle='--', linewidth=1.2, alpha=0.75)
    ax_c.text(t_max * 0.96, y_bound_upper + 0.02, "Upper bound", color=BOUND_LINE, fontsize=10.5,
              ha='right', va='bottom', style='italic')
    ax_c.text(t_max * 0.96, y_bound_lower + 0.022, "Lower bound", color=BOUND_LINE, fontsize=10.5,
              ha='right', va='bottom', style='italic')

    # Trajectory 1: Cyan (solid)
    ax_c.plot(t, y1_c, color=CYAN_PRIMARY, linewidth=2.0, alpha=0.92, label="Trajectory 1")
    # Trajectory 2: Coral Rose (dashed)
    ax_c.plot(t, y2_c, color=ROSE_ACCENT, linewidth=1.8, alpha=0.88, linestyle='--', label="Trajectory 2 (nearby initial condition)")

    # Annotation 1: Initially nearly identical
    idx_valley = int(21.0 / t_max * n_pts)
    ax_c.annotate("Initially nearly identical",
                  xy=(21.0, y1_c[idx_valley] + 0.02),
                  xytext=(21.0, 0.52),
                  arrowprops=dict(arrowstyle="->", color=CYAN_PRIMARY, lw=1.2, shrinkA=3, shrinkB=4),
                  fontsize=10.2, color=CYAN_PRIMARY, ha='center', va='bottom', fontweight='bold',
                  bbox=dict(boxstyle='round,pad=0.42', facecolor='#0d1f33', edgecolor='#0284c7', alpha=0.92, lw=1.1))

    # Annotation 2: Trajectories separate; phases decorrelate
    idx_sep = int(52.0 / t_max * n_pts)
    ax_c.annotate("Trajectories separate;\nphases decorrelate",
                  xy=(52.0, y1_c[idx_sep]),
                  xytext=(50.0, 0.28),
                  arrowprops=dict(arrowstyle="->", color=ROSE_ACCENT, lw=1.2, shrinkA=3, shrinkB=4),
                  fontsize=10.2, color=ROSE_ACCENT, ha='center', va='top', fontweight='bold',
                  bbox=dict(boxstyle='round,pad=0.42', facecolor='#260f16', edgecolor='#9f1239', alpha=0.92, lw=1.1))

    # Clean horizontal legend in the empty bottom region of panel (c)
    leg = ax_c.legend(loc='lower center', bbox_to_anchor=(0.50, 0.015),
                      ncol=2, fontsize=9.6, framealpha=0.94, facecolor=BG_CARD,
                      edgecolor=BORDER_LIGHT, handlelength=1.4, columnspacing=0.9,
                      borderpad=0.38, handletextpad=0.4)
    for text in leg.get_texts():
        text.set_color(TEXT_BODY)

    plt.savefig(output_path, dpi=280, facecolor=BG_COLOR, bbox_inches='tight')
    plt.close()
    print(f"Saved figure to {output_path}")

if __name__ == "__main__":
    generate_figure()
