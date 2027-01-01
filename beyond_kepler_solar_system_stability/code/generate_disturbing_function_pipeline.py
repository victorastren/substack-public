#!/usr/bin/env python3
"""
Generate Figure: From the Disturbing Function to Orbital Evolution
Section 2 (Perturbing a Keplerian Orbit):
Illustrates the 4-stage conceptual progression from Cartesian planetary geometry
to orbital elements, harmonic expansion, and orbital rates.

Optimized for 680px Medium reading width with dark astrophysics aesthetic.
Extra-large typography for effortless mobile phone readability.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches

# -------------------------------------------------------------------------
# GLOBAL AESTHETICS & PALETTE (Astrophysics Dark Theme)
# -------------------------------------------------------------------------
BG_COLOR      = "#0a0e17"       # Deep cosmic dark
BG_PANEL      = "#111726"       # Panel background
BORDER        = "#1e293b"       # Subtle panel border
BORDER_LIGHT  = "#334155"       # Inner card border
TEXT_TITLE    = "#f8fafc"       # Bright white
TEXT_SUB      = "#94a3b8"       # Cool slate grey
TEXT_BODY     = "#cbd5e1"       # Light grey text

CYAN_ACCENT   = "#38bdf8"       # Stage 1: Geometry
GOLD_ACCENT   = "#fbbf24"       # Stage 2: Orbital elements
VIOLET_ACCENT = "#c084fc"       # Stage 3: Harmonic expansion
ROSE_ACCENT   = "#f43f5e"       # Stage 4: Orbital evolution

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['DejaVu Sans', 'Arial', 'Helvetica'],
    'mathtext.fontset': 'dejavusans',
    'text.color': TEXT_BODY,
    'axes.labelcolor': TEXT_BODY,
    'xtick.color': TEXT_SUB,
    'ytick.color': TEXT_SUB,
})

def create_disturbing_function_pipeline(output_path="images/disturbing_function_pipeline.png"):
    fig, ax = plt.subplots(figsize=(13.8, 10.2), dpi=280, facecolor=BG_COLOR)
    plt.subplots_adjust(left=0.025, right=0.975, top=0.970, bottom=0.030)
    ax.set_facecolor(BG_PANEL)
    for s in ax.spines.values():
        s.set_edgecolor(BORDER)
        s.set_linewidth(1.3)
    ax.set_xticks([])
    ax.set_yticks([])

    # -------------------------------------------------------------------------
    # GLOBAL HEADER (Large & prominent)
    # -------------------------------------------------------------------------
    ax.text(0.028, 0.972, "From the Disturbing Function to Orbital Evolution",
            transform=ax.transAxes, fontsize=23.0, fontweight='bold',
            color=TEXT_TITLE, va='top', zorder=15)
    ax.text(0.028, 0.932,
            "How perturbation theory converts mutual planetary interactions into long-term orbital drift",
            transform=ax.transAxes, fontsize=15.5, color=TEXT_SUB, va='top', zorder=15)

    # -------------------------------------------------------------------------
    # FOUR CONCEPTUAL STAGES
    # -------------------------------------------------------------------------
    stages = [
        {
            "num": "Stage 1",
            "title": "Heliocentric Relative Geometry",
            "desc": "Cartesian positions relative to the central Sun: direct Newtonian attraction plus indirect reflex acceleration",
            "math": r"$\mathbf{r}, \; \mathbf{r}' \quad \longrightarrow \quad \mathcal{R}(\mathbf{r}, \mathbf{r}') = G m' \left( \frac{1}{|\mathbf{r}' - \mathbf{r}|} - \frac{\mathbf{r} \cdot \mathbf{r}'}{{r'}^3} \right) = \mathcal{R}_{\mathrm{dir}} + \mathcal{R}_{\mathrm{ind}}$",
            "acc": CYAN_ACCENT,
            "bg": "#0b192e",
            "bd": "#0284c7"
        },
        {
            "num": "Stage 2",
            "title": "Disturbing Function in Orbital Elements",
            "desc": "Parametrized by semimajor axis, eccentricity, inclination, longitude of node, perihelion, and mean longitude",
            "math": r"$\mathcal{R} = \mathcal{R}(a, e, I, \lambda, \varpi, \Omega; \; a', e', I', \lambda', \varpi', \Omega')$",
            "acc": GOLD_ACCENT,
            "bg": "#201a08",
            "bd": "#ca8a04"
        },
        {
            "num": "Stage 3",
            "title": "Harmonic Expansion (Fourier-Taylor Series)",
            "desc": "Decomposed into secular terms (independent of fast angles), resonant arguments, and short-period harmonics",
            "math": r"$\mathcal{R} = \sum_{\mathbf{j}} \mathcal{C}_{\mathbf{j}}(a, e, I, a', e', I') \, \cos\left( j_1 \lambda' + j_2 \lambda + j_3 \varpi' + j_4 \varpi + j_5 \Omega' + j_6 \Omega \right)$",
            "acc": VIOLET_ACCENT,
            "bg": "#1b0f2e",
            "bd": "#9333ea"
        },
        {
            "num": "Stage 4",
            "title": "Orbital Evolution (Lagrange Planetary Equations)",
            "desc": "Variational equations relate partial derivatives of R to secular and periodic time rates of orbital elements",
            "math": r"$\frac{da}{dt} = \frac{2}{na} \frac{\partial \mathcal{R}}{\partial \lambda}, \qquad \frac{de}{dt} = -\frac{\sqrt{1-e^2}}{na^2 e} \frac{\partial \mathcal{R}}{\partial \varpi}, \qquad \frac{d\varpi}{dt} = \frac{\sqrt{1-e^2}}{na^2 e} \frac{\partial \mathcal{R}}{\partial e}$",
            "acc": ROSE_ACCENT,
            "bg": "#270815",
            "bd": "#e11d48"
        }
    ]

    transitions = [
        ("Step 1: Express Cartesian positions in osculating Keplerian orbital elements", GOLD_ACCENT, "#1c1708", "#ca8a04"),
        ("Step 2: Fourier series expansion in angles & Taylor expansion in small e, I", VIOLET_ACCENT, "#1b0e2b", "#9333ea"),
        ("Step 3: Average over fast mean longitudes & apply Lagrange Planetary Equations", ROSE_ACCENT, "#240713", "#e11d48")
    ]

    card_w = 0.944
    card_x = 0.028
    card_h = 0.170

    y_positions = [0.715, 0.487, 0.259, 0.031]
    y_arrows = [0.686, 0.458, 0.230]

    for i, s in enumerate(stages):
        y = y_positions[i]

        # Stage card
        rect = patches.FancyBboxPatch((card_x, y), card_w, card_h,
                                      boxstyle="round,pad=0.012,rounding_size=0.020",
                                      facecolor=s["bg"], edgecolor=s["bd"], lw=1.3,
                                      transform=ax.transAxes, zorder=3)
        ax.add_patch(rect)

        # Row 1: Stage badge + Title
        ax.text(card_x + 0.018, y + card_h - 0.035, s["num"],
                transform=ax.transAxes, fontsize=14.5, fontweight='bold', color=s["bg"],
                va='center', ha='left', zorder=6,
                bbox=dict(boxstyle='round,pad=0.28,rounding_size=0.3',
                          facecolor=s["acc"], edgecolor='none', alpha=1.0))

        ax.text(card_x + 0.118, y + card_h - 0.035, s["title"],
                transform=ax.transAxes, fontsize=18.0, fontweight='bold', color=s["acc"],
                va='center', ha='left', zorder=6)

        # Row 2: Subtitle/description on its own dedicated line
        ax.text(card_x + 0.020, y + card_h - 0.078, s["desc"],
                transform=ax.transAxes, fontsize=15.0, color="#94a3b8",
                va='center', ha='left', style='italic', zorder=6)

        # Row 3: Math formula centered in bottom section
        math_fsize = 19.5 if (i == 2 or i == 3) else 20.5
        ax.text(card_x + card_w / 2, y + 0.038, s["math"],
                transform=ax.transAxes, fontsize=math_fsize, color="#ffffff",
                ha='center', va='center', zorder=6)

    # Connecting transitions between stages
    for j, (trans_text, t_color, t_bg, t_bd) in enumerate(transitions):
        ya = y_arrows[j]
        ax.text(0.50, ya, f"↓   {trans_text}   ↓",
                transform=ax.transAxes, fontsize=13.5, fontweight='bold', color=t_color,
                ha='center', va='center',
                bbox=dict(boxstyle='round,pad=0.38,rounding_size=0.25',
                          facecolor=t_bg, edgecolor=t_bd, lw=1.1, alpha=0.96), zorder=8)

    plt.savefig(output_path, dpi=280, facecolor=fig.get_facecolor(), edgecolor='none')
    plt.close()
    print(f"[OK] Successfully created: {output_path}")

if __name__ == "__main__":
    create_disturbing_function_pipeline()
