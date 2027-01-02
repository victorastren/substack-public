#!/usr/bin/env python3
r"""
Generate publication-quality two-panel conceptual figure:
"From the Primordial Spectrum to the Matter Power Spectrum"

Figure for Section 3.4 ("From the Primordial Spectrum to the Matter Power Spectrum") of:
"From Primordial Fluctuations to Galaxies and the Cosmic Web"

Design & Scientific Specifications:
- Canvas: 1890 x 1148 px at 140 DPI (13.5 x 8.20 in), matching the exact
  typography and font size hierarchy of `cosmic_expansion_coordinates.png`,
  `horizon_entry_perturbations.png`, and `cdm_baryon_perturbation_evolution.png`:
  - 18.0 pt bold main title
  - 14.0 pt bold subtitle
  - 15.5 pt bold panel header titles (A — Matter transfer function, B — Linear matter power spectrum)
  - 14.5 pt bold axis titles
  - 14.0-14.2 pt bold primary curve/region labels
  - 13.5-13.8 pt secondary annotations, formulas, and tick labels
- Two horizontally aligned panels of equal width sharing an identical logarithmic
  comoving-wavenumber axis k (so the matter-radiation equality scale k_eq appears
  at the exact same relative horizontal position in both panels):
  - Panel A: Matter transfer function T(k), normalized so T(k) -> 1 at small k.
    Shows a genuinely flat large-scale plateau (T(k) \simeq 1), the bending downward
    around k_eq, progressive small-scale suppression toward larger k, and subtle
    baryonic oscillatory features (BAO).
  - Panel B: Linear matter power spectrum P_m(k, a) at a fixed epoch (logarithmic vertical axis),
    together with a dashed reference proportional to k^{n_s} ("Primordial scale dependence \propto k^{n_s}").
    On large scales (left of k_eq where T(k) \simeq 1), the solid P_m(k, a) curve and
    dashed k^{n_s} reference essentially coincide, then P_m(k, a) bends away around k_eq
    as T^2(k) suppresses small-scale power, with subtle BAO oscillations.
"""

from pathlib import Path
import shutil
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OUT = SCRIPT_DIR.parent / "images" / "matter_transfer_function_power_spectrum.png"
PUBLIC_OUT = DEFAULT_OUT


def compute_transfer_and_power(u, u_eq=-0.42, n_s=0.965):
    r"""
    Compute physically shaped schematic matter transfer function T(k) and
    linear matter power spectrum P_m(k, a) on a logarithmic wavenumber variable
    u = log10(k / k_0) spanning [-2.0, 2.0]:
    - T_smooth(u): stays genuinely flat at 1.00 across the large-scale regime
      (u in [-2.0, -0.95]), begins bending downward around u_eq = -0.42, and
      declines progressively toward larger k.
    - Because T_smooth(u) \simeq 1.00 for u < -0.9, log10 T(k) \simeq 0 there,
      so the solid P_m(k, a) curve and the dashed primordial reference (\propto k^{n_s})
      essentially overlap on the large-scale side before bending apart near k_eq.
    - Subtle damped baryonic oscillations superimposed in the intermediate/small-scale
      regime (u in [0.05, 1.38]) so they appear as a secondary modulation rather
      than dominating the broad plateau -> turnover -> suppression shape.
    """
    u = np.asarray(u, dtype=float)
    # Scaled wavenumber relative to the equality turnover scale
    q = 10.0 ** (0.88 * (u - u_eq))

    # Smooth plateau-to-suppression transfer envelope with a sharper knee (exponent 2.35)
    # so that T_smooth > 0.99 for u <= -1.0 (giving true overlap with k^{n_s} on the left)
    # while transitioning smoothly around u_eq and falling off at high k:
    T_smooth = (1.0 + (0.72 * q) ** 2.35) ** (-0.54)
    T_smooth = T_smooth / T_smooth[0]

    # Subtle baryonic oscillatory modulation concentrated in u in [0.05, 1.38],
    # damped at high k by Silk diffusion
    u_osc_center = 0.60
    window = (
        np.exp(-((u - u_osc_center) / 0.46) ** 2)
        * (1.0 / (1.0 + np.exp(-(u - 0.05) / 0.07)))
    )
    # 3.5 gentle cycles across the intermediate/small-scale regime
    phase = 2.0 * np.pi * (u - 0.08) / 0.36
    # Reduced amplitude so BAO is a clean secondary modulation
    T = T_smooth + 0.015 * window * np.sin(phase)

    # Panel B: Logarithmic vertical coordinate for P_m(k, a) in [0, 10.5]
    # 1. Primordial scale dependence reference: \propto k^{n_s} (straight line on log-log plot)
    slope_prim = 1.92 * n_s
    y_prim = 2.65 + slope_prim * (u - (-2.0))

    # 2. Linear matter power spectrum: P_m(k, a) \propto k^{n_s} T^2(k) at fixed a
    # In log space: log P_m = log P_prim + 2 * log T(k)
    suppression_log = 3.55 * np.log10(T_smooth)
    bao_log_wiggle = 0.095 * window * np.sin(phase)
    y_pm = y_prim + suppression_log + bao_log_wiggle

    return T, T_smooth, y_prim, y_pm


def create_figure(output_path=None):
    if output_path is None:
        output_path = DEFAULT_OUT
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Configure real TeX rendering and clean typography
    plt.rcParams.update({
        'text.usetex': True,
        'text.latex.preamble': r'\usepackage{amsmath,amssymb}',
        'font.family': 'sans-serif',
        'font.sans-serif': ['Helvetica', 'DejaVu Sans'],
        'font.size': 14.0,
    })

    # Canvas: 1890 x 1148 px at 140 DPI (13.5 x 8.20 in)
    fig_w, fig_h = 13.5, 8.20
    dpi = 140
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=dpi, facecolor='#ffffff')

    # Curated Editorial Palette (matching earlier figures in the article)
    NAVY = '#0f172a'          # Hero headings, axis titles
    DARK_SLATE = '#1e293b'    # Primary text
    SLATE = '#475569'         # Secondary text
    AXIS_COLOR = '#334155'    # Axis spines and arrowheads
    BORDER_COLOR = '#cbd5e1'  # Card borders
    CARD_BG = '#f8fafc'       # Header background

    # Panel A & B curve colors
    BLUE_DEEP = '#1e3a8a'
    BLUE_DARK = '#1d4ed8'
    BLUE = '#2563eb'
    BLUE_LIGHT = '#bfdbfe'
    BLUE_BG = '#eff6ff'

    PM_COLOR = '#0f172a'      # Solid dark navy/charcoal for P_m(k, a)
    PRIM_COLOR = '#dc2626'    # Crimson dashed reference for primordial \propto k^{n_s}
    PRIM_DEEP = '#991b1b'
    EQ_COLOR = '#92400e'      # Warm amber-brown for matter-radiation equality scale k_eq
    EQ_BG = '#fffbeb'
    EQ_BORDER = '#fde68a'

    # -------------------------------------------------------------------------
    # 1. Top Header Banner (y: 0.890 - 0.982)
    # -------------------------------------------------------------------------
    ax_head = fig.add_axes([0.025, 0.890, 0.950, 0.092])
    ax_head.set_xlim(0, 1)
    ax_head.set_ylim(0, 1)
    ax_head.axis('off')

    title_box = FancyBboxPatch((0.0, 0.0), 1.0, 1.0,
                               boxstyle="round,pad=0.0,rounding_size=0.009",
                               mutation_aspect=(0.950 * fig_w) / (0.092 * fig_h),
                               clip_on=False,
                               facecolor=CARD_BG, edgecolor=BORDER_COLOR, linewidth=1.4)
    ax_head.add_patch(title_box)
    ax_head.text(0.50, 0.66, r"\textbf{FROM THE PRIMORDIAL SPECTRUM TO THE MATTER POWER SPECTRUM}",
                 color=NAVY, fontsize=22.0, ha='center', va='center')
    ax_head.text(0.50, 0.25,
                 r"\textbf{Scale-dependent evolution of linear matter perturbations}",
                 color=SLATE, fontsize=18.5, ha='center', va='center')

    # -------------------------------------------------------------------------
    # 2. Outer Card Frames & Compact Panel Header Badges (Panel A & Panel B)
    # -------------------------------------------------------------------------
    card_bottom = 0.022
    card_height = 0.840
    card_w = 0.464
    left_x = 0.025
    right_x = 0.511

    # Left Card Frame (Panel A)
    ax_card_a = fig.add_axes([left_x, card_bottom, card_w, card_height], zorder=0)
    ax_card_a.set_xlim(0, 1)
    ax_card_a.set_ylim(0, 1)
    ax_card_a.axis('off')
    ax_card_a.add_patch(Rectangle((0.0, 0.0), 1.0, 1.0,
                                  facecolor='#ffffff', edgecolor=BORDER_COLOR, linewidth=1.4))
    hdr_a = FancyBboxPatch((0.026, 0.918), 0.948, 0.060,
                           boxstyle="round,pad=0.0,rounding_size=0.012",
                           mutation_aspect=(card_w * fig_w) / (card_height * fig_h),
                           facecolor=BLUE_BG, edgecolor=BLUE_LIGHT, linewidth=1.3)
    ax_card_a.add_patch(hdr_a)
    ax_card_a.text(0.50, 0.948,
                   r"\textbf{A --- Matter transfer function} $T(k)$",
                   color=BLUE_DEEP, fontsize=17.0, ha='center', va='center')

    # Right Card Frame (Panel B)
    ax_card_b = fig.add_axes([right_x, card_bottom, card_w, card_height], zorder=0)
    ax_card_b.set_xlim(0, 1)
    ax_card_b.set_ylim(0, 1)
    ax_card_b.axis('off')
    ax_card_b.add_patch(Rectangle((0.0, 0.0), 1.0, 1.0,
                                  facecolor='#ffffff', edgecolor=BORDER_COLOR, linewidth=1.4))
    hdr_b = FancyBboxPatch((0.026, 0.918), 0.948, 0.060,
                           boxstyle="round,pad=0.0,rounding_size=0.012",
                           mutation_aspect=(card_w * fig_w) / (card_height * fig_h),
                           facecolor='#f8fafc', edgecolor='#cbd5e1', linewidth=1.3)
    ax_card_b.add_patch(hdr_b)
    ax_card_b.text(0.50, 0.948,
                   r"\textbf{B --- Linear matter power spectrum} $P_m(k, a)$",
                   color=NAVY, fontsize=16.5, ha='center', va='center')

    # -------------------------------------------------------------------------
    # 3. Common Wavenumber Grid and Plotting Axes
    # -------------------------------------------------------------------------
    u_min, u_max = -2.0, 2.0
    u_eq = -0.42
    u = np.linspace(u_min, u_max, 700)
    T, T_smooth, y_prim, y_pm = compute_transfer_and_power(u, u_eq=u_eq)

    # Identical plot width and relative horizontal offset inside each card so
    # u_eq appears at the exact same relative position in Panel A and Panel B
    plot_rel_left = 0.088
    plot_w = 0.354
    plot_bottom = 0.178
    plot_h = 0.594

    ax_a = fig.add_axes([left_x + plot_rel_left, plot_bottom, plot_w, plot_h], zorder=2)
    ax_b = fig.add_axes([right_x + plot_rel_left, plot_bottom, plot_w, plot_h], zorder=2)

    # =========================================================================
    # PANEL A: MATTER TRANSFER FUNCTION T(k)
    # =========================================================================
    ax_a.set_facecolor('#ffffff')
    ax_a.set_xlim(u_min, u_max)
    ax_a.set_ylim(0.0, 1.15)

    # Subtle background shading left vs right of k_eq
    ax_a.axvspan(u_min, u_eq, facecolor='#f8fafc', alpha=0.65, zorder=0)
    ax_a.axvspan(u_eq, u_max, facecolor='#eff6ff', alpha=0.45, zorder=0)

    # Faint horizontal reference line at T(k) = 1
    ax_a.axhline(1.0, color='#94a3b8', linestyle=':', linewidth=1.6, zorder=1)

    # Vertical dashed line at matter-radiation equality scale k_eq
    ax_a.plot([u_eq, u_eq], [0.0, 1.15],
              color=EQ_COLOR, linestyle='--', linewidth=2.2, alpha=0.88, zorder=2)

    # Main transfer function curve T(k)
    ax_a.plot(u, T, color=BLUE, linewidth=4.2, solid_capstyle='round', zorder=5)

    # Annotation 1: Vertical 2-line label directly beside the dashed k_eq line (no box)
    ax_a.text(u_eq - 0.14, 0.36,
              r"\textbf{\begin{tabular}{@{}r@{}}Matter--radiation\\[2pt]equality scale $k_{\mathrm{eq}}$\end{tabular}}",
              color=EQ_COLOR, fontsize=14.2,
              ha='right', va='center', rotation=90, zorder=8)

    # Annotation 2: Left plateau "Large scales: T(k) \simeq 1"
    ax_a.text(-1.26, 0.80,
              r"\begin{tabular}{@{}c@{}}\textbf{Large scales:}\\[4pt]$T(k) \simeq 1$\end{tabular}",
              color=BLUE_DEEP, fontsize=16.5,
              ha='center', va='center',
              bbox=dict(boxstyle='round,pad=0.26,rounding_size=0.14',
                        facecolor='#ffffff', edgecolor=BLUE_LIGHT, linewidth=1.2, alpha=0.96),
              zorder=8)

    # Annotation 3: Right side "Small-scale suppression"
    ax_a.text(1.16, 0.62,
              r"\textbf{\begin{tabular}{@{}c@{}}Small-scale\\[2pt]suppression\end{tabular}}",
              color=DARK_SLATE, fontsize=14.5,
              ha='center', va='center',
              bbox=dict(boxstyle='round,pad=0.24,rounding_size=0.14',
                        facecolor='#ffffff', edgecolor='#cbd5e1', linewidth=1.2, alpha=0.96),
              zorder=8)
    # Arrow pointing straight down-right to declining high-k curve
    u_supp_target = 1.48
    T_supp_target = float(np.interp(u_supp_target, u, T))
    ax_a.annotate(
        "",
        xy=(u_supp_target, T_supp_target + 0.025), xytext=(1.32, 0.51),
        arrowprops=dict(arrowstyle="->", color=DARK_SLATE, lw=1.8,
                        connectionstyle="arc3,rad=-0.10", shrinkA=2, shrinkB=3),
        zorder=8
    )

    # Annotation 4: Discreet "Baryonic features (BAO)" marker
    ax_a.text(0.58, 0.36,
              r"\textbf{\begin{tabular}{@{}c@{}}Baryonic\\[2pt]features (BAO)\end{tabular}}",
              color=BLUE_DEEP, fontsize=14.2,
              ha='center', va='center',
              bbox=dict(boxstyle='round,pad=0.22,rounding_size=0.14',
                        facecolor='#ffffff', edgecolor=BLUE_LIGHT, linewidth=1.1, alpha=0.96),
              zorder=8)
    u_wiggle_a = 0.44
    T_wiggle_a = float(np.interp(u_wiggle_a, u, T))
    ax_a.annotate(
        "",
        xy=(u_wiggle_a + 0.01, T_wiggle_a + 0.015), xytext=(0.52, 0.25),
        arrowprops=dict(arrowstyle="->", color=BLUE_DARK, lw=1.8,
                        connectionstyle="arc3,rad=-0.08", shrinkA=2, shrinkB=3),
        zorder=8
    )

    # Panel A Spines, Arrowheads, Ticks & Labels
    ax_a.spines['top'].set_visible(False)
    ax_a.spines['right'].set_visible(False)
    ax_a.spines['left'].set_edgecolor(AXIS_COLOR)
    ax_a.spines['left'].set_linewidth(2.0)
    ax_a.spines['bottom'].set_edgecolor(AXIS_COLOR)
    ax_a.spines['bottom'].set_linewidth(2.0)

    ax_a.plot(1.0, 0.0, ">", transform=ax_a.transAxes, color=AXIS_COLOR,
              markersize=9, clip_on=False, zorder=10)
    ax_a.plot(0.0, 1.0, "^", transform=ax_a.transAxes, color=AXIS_COLOR,
              markersize=9, clip_on=False, zorder=10)

    ax_a.set_yticks([0.0, 0.5, 1.0])
    ax_a.set_yticklabels([r'\textbf{0}', r'\textbf{0.5}', r'\textbf{1}'], fontsize=15.0, color=DARK_SLATE)
    ax_a.set_xticks([u_eq])
    ax_a.set_xticklabels([r"$k_{\mathrm{eq}}$"], fontsize=17.5, color=EQ_COLOR)
    ax_a.tick_params(axis='both', pad=6, length=6, width=1.6, colors=AXIS_COLOR)

    ax_a.set_ylabel(r"\textbf{Transfer function} $T(k)$",
                    fontsize=17.0, color=NAVY, labelpad=10)

    ax_frame_a_x = ax_card_a
    ax_frame_a_x.text(0.50, 0.118,
                      r"\textbf{Comoving wavenumber} $k$ \textbf{(logarithmic axis)}",
                      transform=ax_frame_a_x.transAxes, fontsize=16.8, color=NAVY,
                      ha='center', va='top')
    ax_frame_a_x.text(0.04, 0.060,
                      r"$\longleftarrow$ larger scales",
                      transform=ax_frame_a_x.transAxes, fontsize=20.0, color=SLATE,
                      ha='left', va='top')
    ax_frame_a_x.text(0.96, 0.060,
                      r"smaller scales $\longrightarrow$",
                      transform=ax_frame_a_x.transAxes, fontsize=20.0, color=SLATE,
                      ha='right', va='top')

    # =========================================================================
    # PANEL B: LINEAR MATTER POWER SPECTRUM P_m(k, a) AT A FIXED EPOCH
    # =========================================================================
    ax_b.set_facecolor('#ffffff')
    ax_b.set_xlim(u_min, u_max)
    ax_b.set_ylim(0.0, 10.5)

    # Subtle background shading left vs right of k_eq (matching Panel A)
    ax_b.axvspan(u_min, u_eq, facecolor='#f8fafc', alpha=0.65, zorder=0)
    ax_b.axvspan(u_eq, u_max, facecolor='#eff6ff', alpha=0.45, zorder=0)

    # Vertical dashed line at matter-radiation equality scale k_eq (aligned with Panel A)
    ax_b.plot([u_eq, u_eq], [0.0, 10.5],
              color=EQ_COLOR, linestyle='--', linewidth=2.2, alpha=0.88, zorder=2)

    # Shaded suppression wedge between dashed k^{n_s} reference and actual P_m(k, a)
    mask_right = u >= -0.95
    ax_b.fill_between(u[mask_right], y_pm[mask_right], y_prim[mask_right],
                      facecolor='#fee2e2', alpha=0.25, zorder=1)

    # Solid linear matter power spectrum curve P_m(k, a)
    ax_b.plot(u, y_pm, color=PM_COLOR, linewidth=4.4, solid_capstyle='round', zorder=5)

    # Dashed reference curve: Primordial scale dependence \propto k^{n_s}
    # Drawn at zorder=6 so that on large scales (left of k_eq), where y_pm and y_prim
    # essentially coincide, the alternating red dashes and dark solid segments are both
    # clearly visible right on top of each other before the black curve bends away!
    ax_b.plot(u, y_prim, color=PRIM_COLOR, linestyle='--', linewidth=3.0,
              dashes=(5, 4), zorder=6)

    # Find turnover peak near k_eq (slightly distinct from k_eq) and restore dot marker
    idx_peak = int(np.argmax(y_pm))
    u_peak = float(u[idx_peak])
    y_peak = float(y_pm[idx_peak])
    ax_b.scatter([u_peak], [y_peak], s=115, color=PM_COLOR,
                 edgecolor='#ffffff', linewidth=2.2, zorder=8)

    # Note at top-left (left of k_eq): "Shown at a fixed epoch"
    ax_b.text(-1.32, 9.60,
              r"\textbf{\begin{tabular}{@{}c@{}}Shown at a\\[2pt]fixed epoch\end{tabular}}",
              color=DARK_SLATE, fontsize=14.5,
              ha='center', va='center',
              bbox=dict(boxstyle='round,pad=0.22,rounding_size=0.14',
                        facecolor='#ffffff', edgecolor='#cbd5e1', linewidth=1.1, alpha=0.96),
              zorder=8)

    # Identical vertical 2-line label directly beside the dashed k_eq line in Panel B (no box)
    ax_b.text(u_eq - 0.14, 2.25,
              r"\textbf{\begin{tabular}{@{}r@{}}Matter--radiation\\[2pt]equality scale $k_{\mathrm{eq}}$\end{tabular}}",
              color=EQ_COLOR, fontsize=14.2,
              ha='right', va='center', rotation=90, zorder=8)

    # Label for dashed reference line (cleanly to the right of k_eq, above the dashed line)
    ax_b.text(0.68, 9.25,
              r"\begin{tabular}{@{}c@{}}\textbf{Primordial scale}\\[3pt]\textbf{dependence} $\propto k^{n_s}$\end{tabular}",
              color=PRIM_DEEP, fontsize=15.5,
              ha='center', va='center',
              bbox=dict(boxstyle='round,pad=0.24,rounding_size=0.14',
                        facecolor='#ffffff', edgecolor='#fecaca', linewidth=1.2, alpha=0.96),
              zorder=8)
    u_prim_target = 0.85
    y_prim_target = float(np.interp(u_prim_target, u, y_prim))
    ax_b.annotate(
        "",
        xy=(u_prim_target, y_prim_target + 0.08), xytext=(0.72, 8.20),
        arrowprops=dict(arrowstyle="->", color=PRIM_COLOR, lw=1.8,
                        connectionstyle="arc3,rad=0.10", shrinkA=2, shrinkB=3),
        zorder=8
    )

    # Annotation near maximum: "Turnover"
    ax_b.text(-1.14, 6.75,
              r"\textbf{Turnover}",
              color=EQ_COLOR, fontsize=14.8,
              ha='center', va='center',
              bbox=dict(boxstyle='round,pad=0.22,rounding_size=0.14',
                        facecolor=EQ_BG, edgecolor=EQ_BORDER, linewidth=1.1, alpha=0.96),
              zorder=8)
    ax_b.annotate(
        "",
        xy=(u_peak - 0.01, y_peak + 0.04), xytext=(-0.78, 6.45),
        arrowprops=dict(arrowstyle="->", color=EQ_COLOR, lw=1.8,
                        connectionstyle="arc3,rad=-0.12", shrinkA=2, shrinkB=2),
        zorder=8
    )

    # Annotation at high k: "Reduced small-scale power"
    ax_b.text(1.04, 5.75,
              r"\textbf{\begin{tabular}{@{}c@{}}Reduced\\[2pt]small-scale power\end{tabular}}",
              color=DARK_SLATE, fontsize=14.2,
              ha='center', va='center',
              bbox=dict(boxstyle='round,pad=0.22,rounding_size=0.14',
                        facecolor='#ffffff', edgecolor='#cbd5e1', linewidth=1.2, alpha=0.96),
              zorder=8)
    u_red_arrow = 1.50
    y_pm_arr = float(np.interp(u_red_arrow, u, y_pm))
    ax_b.annotate(
        "",
        xy=(u_red_arrow, y_pm_arr + 0.16), xytext=(1.26, 4.82),
        arrowprops=dict(arrowstyle="->", color=DARK_SLATE, lw=1.9,
                        connectionstyle="arc3,rad=-0.10", shrinkA=2, shrinkB=3),
        zorder=8
    )

    # Discreet "BAO" annotation
    ax_b.text(0.05, 1.85,
              r"\textbf{BAO}",
              color=BLUE_DEEP, fontsize=14.8,
              ha='center', va='center',
              bbox=dict(boxstyle='round,pad=0.22,rounding_size=0.14',
                        facecolor='#ffffff', edgecolor=BLUE_LIGHT, linewidth=1.2, alpha=0.96),
              zorder=8)
    u_bao_target = 0.44
    y_bao_target = float(np.interp(u_bao_target, u, y_pm))
    ax_b.annotate(
        "",
        xy=(u_bao_target - 0.03, y_bao_target - 0.14), xytext=(0.14, 2.40),
        arrowprops=dict(arrowstyle="->", color=BLUE_DARK, lw=1.8,
                        connectionstyle="arc3,rad=-0.10", shrinkA=2, shrinkB=3),
        zorder=8
    )

    # Panel B Spines, Arrowheads, Ticks & Labels
    ax_b.spines['top'].set_visible(False)
    ax_b.spines['right'].set_visible(False)
    ax_b.spines['left'].set_edgecolor(AXIS_COLOR)
    ax_b.spines['left'].set_linewidth(2.0)
    ax_b.spines['bottom'].set_edgecolor(AXIS_COLOR)
    ax_b.spines['bottom'].set_linewidth(2.0)

    ax_b.plot(1.0, 0.0, ">", transform=ax_b.transAxes, color=AXIS_COLOR,
              markersize=9, clip_on=False, zorder=10)
    ax_b.plot(0.0, 1.0, "^", transform=ax_b.transAxes, color=AXIS_COLOR,
              markersize=9, clip_on=False, zorder=10)

    ax_b.set_yticks([])
    ax_b.set_xticks([u_eq])
    ax_b.set_xticklabels([r"$k_{\mathrm{eq}}$"], fontsize=17.5, color=EQ_COLOR)
    ax_b.tick_params(axis='x', pad=6, length=6, width=1.6, colors=AXIS_COLOR)

    ax_b.set_ylabel(r"\begin{tabular}{@{}c@{}}\textbf{Matter power spectrum} $P_m(k, a)$\\[2pt](logarithmic axis, schematic)\end{tabular}",
                    fontsize=16.0, color=NAVY, labelpad=12)

    ax_card_b.text(0.50, 0.118,
                   r"\textbf{Comoving wavenumber} $k$ \textbf{(logarithmic axis)}",
                   transform=ax_card_b.transAxes, fontsize=16.8, color=NAVY,
                   ha='center', va='top')
    ax_card_b.text(0.04, 0.060,
                   r"$\longleftarrow$ larger scales",
                   transform=ax_card_b.transAxes, fontsize=20.0, color=SLATE,
                   ha='left', va='top')
    ax_card_b.text(0.96, 0.060,
                   r"smaller scales $\longrightarrow$",
                   transform=ax_card_b.transAxes, fontsize=20.0, color=SLATE,
                   ha='right', va='top')

    # Save figure and mirror to substack-public
    fig.savefig(output_path, dpi=dpi, facecolor='#ffffff', edgecolor='none')
    plt.close(fig)
    print(f"[OK] Generated {output_path} ({fig_w * dpi:.0f} x {fig_h * dpi:.0f} px)")


if __name__ == "__main__":
    create_figure()
