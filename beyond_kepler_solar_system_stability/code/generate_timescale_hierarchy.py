#!/usr/bin/env python3
"""
Generate Infographic: The Timescale Gap in the Solar System
Visualizing why orbital averaging works for Section 3:
Contrasting rapid orbital periods (months/years) with long-term secular timescales
(tens to hundreds of thousands of years) across the Solar System.
Optimized for full-width display at 680px Medium reading width.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

# -------------------------------------------------------------------------
# GLOBAL AESTHETICS & PALETTE (Astrophysics Dark Theme)
# -------------------------------------------------------------------------
BG_COLOR    = "#0a0e17"       # Deep cosmic dark
BG_PANEL    = "#111726"       # Panel background
BORDER      = "#1e293b"       # Subtle border
BORDER_LIGHT= "#334155"       # Card border
TEXT_TITLE  = "#f8fafc"       # Bright white
TEXT_SUB    = "#94a3b8"       # Cool slate grey
TEXT_BODY   = "#cbd5e1"       # Light grey text

FAST_COLOR  = "#38bdf8"       # Cyan for orbital period
SLOW_COLOR  = "#f43f5e"       # Rose/coral for secular timescale
SLOW_ACCENT = "#fb7185"       # Lighter coral
GOLD_ACCENT = "#fbbf24"       # Highlight gold

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['DejaVu Sans', 'Arial', 'Helvetica'],
    'mathtext.fontset': 'dejavusans',
    'text.color': TEXT_BODY,
    'axes.labelcolor': TEXT_BODY,
    'xtick.color': TEXT_SUB,
    'ytick.color': TEXT_SUB,
})

def create_timescale_hierarchy(output_path="images/timescale_hierarchy.png"):
    fig, ax = plt.subplots(figsize=(14.6, 9.4), facecolor=BG_COLOR)
    ax.set_facecolor(BG_COLOR)
    ax.set_xlim(0.0, 13.0)
    ax.set_ylim(0.0, 10.0)
    ax.set_xticks([])
    ax.set_yticks([])

    # Header Titles
    ax.text(0.030, 0.968, "The Timescale Hierarchy in the Solar System", transform=ax.transAxes,
            fontsize=22.5, fontweight='bold', color=TEXT_TITLE, va='top')
    ax.text(0.030, 0.922, r"Why orbital averaging works: a $10^3$ to $10^5$ gap between orbital periods and secular evolution",
            transform=ax.transAxes, fontsize=16.0, color=TEXT_SUB, va='top')

    # Three representative planetary cases
    planets_data = [
        {
            "name": "Earth",
            "col": "#38bdf8",
            "context_l1": "Milankovitch",
            "context_l2": "climate cycles",
            "p_orb": "1.00 year",
            "p_sec": "~ 112,000 years",
            "ratio": "112,000 ×",
            "log_fast": 0.0,
            "log_slow": 5.05
        },
        {
            "name": "Jupiter",
            "col": "#fbbf24",
            "context_l1": "Dominant gas giant",
            "context_l2": "secular mode",
            "p_orb": "11.86 years",
            "p_sec": "~ 306,000 years",
            "ratio": "25,800 ×",
            "log_fast": 1.07,
            "log_slow": 5.48
        },
        {
            "name": "Saturn",
            "col": "#f43f5e",
            "context_l1": "Resonant secular",
            "context_l2": "partner to Jupiter",
            "p_orb": "29.46 years",
            "p_sec": "~ 45,700 years",
            "ratio": "1,550 ×",
            "log_fast": 1.47,
            "log_slow": 4.66
        }
    ]

    # Header row
    y_header = 8.52
    ax.text(0.48, y_header, "PLANET", color=TEXT_SUB, fontsize=12.2, fontweight='bold')
    ax.text(3.40, y_header, "ORBITAL REVOLUTION", color=FAST_COLOR, fontsize=12.2, fontweight='bold')
    ax.text(6.30, y_header, "SECULAR TIMESCALE", color=SLOW_ACCENT, fontsize=12.2, fontweight='bold')
    ax.text(9.90, y_header, "TIMESCALE GAP", color=GOLD_ACCENT, fontsize=12.2, fontweight='bold', ha='center')
    ax.text(11.78, y_header, "LOG SPAN", color='#64748b', fontsize=11.0, fontweight='bold', ha='center')
    ax.plot([0.35, 12.65], [8.30, 8.30], color=BORDER_LIGHT, lw=1.2)

    y_starts = [7.28, 5.68, 4.08]

    for idx, (p, y_pos) in enumerate(zip(planets_data, y_starts)):
        # Card background
        card_bg = Rectangle((0.35, y_pos - 0.68), 12.30, 1.40,
                            facecolor='#0b111e' if idx % 2 == 0 else '#0e1626',
                            edgecolor=BORDER, linewidth=1.1, zorder=2)
        ax.add_patch(card_bg)

        # Col 1: Planet & Subtitle
        sub_col = "#a5b4fc" if idx == 0 else ("#fde68a" if idx == 1 else "#fecdd3")
        ax.plot(0.62, y_pos + 0.22, marker='o', markersize=10.0, color=p['col'], zorder=4)
        ax.text(0.88, y_pos + 0.20, p['name'], color=TEXT_TITLE, fontsize=16.5, fontweight='bold', zorder=4)
        ax.text(0.88, y_pos - 0.12, p['context_l1'], color=sub_col, fontsize=13.0, zorder=4)
        ax.text(0.88, y_pos - 0.40, p['context_l2'], color=sub_col, fontsize=13.0, zorder=4)

        # Col 2: Fast orbital period
        ax.text(3.40, y_pos + 0.14, p['p_orb'], color=FAST_COLOR, fontsize=16.0, fontweight='bold', zorder=4)
        ax.text(3.40, y_pos - 0.32, "Fast orbital phase", color='#94a3b8', fontsize=12.8, zorder=4)

        # Col 3: Slow secular timescale
        ax.text(6.30, y_pos + 0.14, p['p_sec'], color=SLOW_ACCENT, fontsize=16.0, fontweight='bold', zorder=4)
        ax.text(6.30, y_pos - 0.32, "Slow orbital evolution", color='#94a3b8', fontsize=12.8, zorder=4)

        # Col 4: Ratio Badge
        ratio_box = dict(boxstyle='round,pad=0.40,rounding_size=0.25',
                         facecolor='#271b05', edgecolor=GOLD_ACCENT, lw=1.2)
        ax.text(9.90, y_pos + 0.05, p['ratio'], color=GOLD_ACCENT, fontsize=14.2, fontweight='bold',
                ha='center', va='center', bbox=ratio_box, zorder=4)

        # Visual log-scale indicator (inset on the right: 11.00 to 12.55)
        gx0, gx1 = 11.00, 12.55
        gy = y_pos + 0.05
        def log_to_x(val):
            return gx0 + (val - 0.0) / 6.0 * (gx1 - gx0)

        ax.plot([gx0, gx1], [gy, gy], color='#334155', lw=1.6, zorder=3)
        xf = log_to_x(p['log_fast'])
        xs = log_to_x(p['log_slow'])
        ax.plot([xf, xs], [gy, gy], color='#64748b', lw=3.0, alpha=0.8, zorder=3)
        ax.plot(xf, gy, marker='o', markersize=7.0, color=FAST_COLOR, zorder=4)
        ax.plot(xs, gy, marker='o', markersize=7.0, color=SLOW_ACCENT, zorder=4)

    # Mini axis labels for visual log bar
    ax.text(11.00, 3.10, r"$1\,\mathrm{yr}$", color='#94a3b8', fontsize=11.0, ha='center')
    ax.text(12.55, 3.10, r"$10^6\,\mathrm{yr}$", color='#94a3b8', fontsize=11.0, ha='center')

    # Bottom Synthesis Box
    synthesis_card = (
        r"$\mathbf{The\ Foundation\ of\ Secular\ Perturbation\ Theory}$:" "\n"
        r"• $\mathbf{Insignificant\ per\ orbit}$: Over a single revolution, mutual planetary perturbations deform the orbit by $\lesssim 10^{-4}$." "\n"
        r"• $\mathbf{The\ Averaging\ Principle}$: Because orbital motion is thousands of times faster than orbital precession, one can" "\n"
        r"  average over orbital phases, effectively smearing planets into interacting gravitational rings (Gauss & Laplace)." "\n"
        r"• $\mathbf{Long\text{-}Term\ Order}$: Isolates the slow exchange of angular momentum and eccentricity without tracking every oscillation."
    )
    box_card_props = dict(boxstyle='round,pad=0.65,rounding_size=0.3',
                          facecolor='#0d1422', edgecolor=BORDER_LIGHT,
                          linewidth=1.2, alpha=0.96)
    ax.text(0.030, 0.035, synthesis_card, transform=ax.transAxes,
            fontsize=13.2, color='#cbd5e1', va='bottom', bbox=box_card_props, zorder=12)

    # Save output
    plt.subplots_adjust(left=0.025, right=0.975, top=0.965, bottom=0.035)
    plt.savefig(output_path, dpi=280, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    print(f"[OK] Successfully created: {output_path}")

if __name__ == "__main__":
    create_timescale_hierarchy()
