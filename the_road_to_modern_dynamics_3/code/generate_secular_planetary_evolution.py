#!/usr/bin/env python3
r"""
generate_secular_planetary_evolution.py

Generates the two-panel illustration ("Secular Evolution of a Planetary Orbit")
for Section 4.1 ("From Lagrange-Laplace Theory to Modern Celestial Mechanics")
of Article 3: "Order and Chaos: The Road to Modern Dynamics III".

Mathematical Model - Two-Mode Linear Lagrange-Laplace Secular Approximation:
  Complex eccentricity variable: z(u) = e(u) * exp(i * varpi(u))
  Linear superposition of two secular modes:
    z(u) = C_1 * exp(i * g_1 * u) + C_2 * exp(i * g_2 * u)
  Illustrative parameters:
    C_1 = 0.12,  C_2 = 0.06,  g_1 = 1.0,  g_2 = 1.3,  a = 1.0
  Beat period:
    T_beat = 2 * pi / |g_2 - g_1| = 2 * pi / 0.3 ~ 20.9440
  Bounded eccentricity bounds:
    e_min = |C_1 - C_2| = 0.06,   e_max = C_1 + C_2 = 0.18

  Three sampled secular epochs (common colors across Panels A and B):
    - Epoch 1: u = 0             -> e = 0.18, varpi =    0 deg
    - Epoch 2: u = T_beat / 2    -> e = 0.06, varpi = -120 deg (240 deg)
    - Epoch 3: u = T_beat        -> e = 0.18, varpi = +120 deg

  Polar ellipse equation around common focus (Sun at origin):
    r(psi, u) = a * (1 - e(u)^2) / (1 + e(u) * cos(psi - varpi(u)))

Output:
  images/secular_planetary_evolution.png (3920 x 2120 px, 19.6 x 10.6 in @ 200 DPI)
"""

from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

matplotlib.rcParams.update({
    "text.usetex": True,
    "text.latex.preamble": (
        r"\usepackage[utf8]{inputenc}"
        r"\usepackage[T1]{fontenc}"
        r"\usepackage{amsmath,amssymb}"
        r"\usepackage{helvet}"
        r"\renewcommand{\familydefault}{\sfdefault}"
    ),
    "font.family": "sans-serif",
    "axes.edgecolor": "#cbd5e1",
    "axes.linewidth": 1.2,
})

SCRIPT_DIR = Path(__file__).resolve().parent
OUTPUT_PNG = SCRIPT_DIR.parent / "images" / "secular_planetary_evolution.png"

# Secular two-mode model parameters
C1 = 0.12
C2 = 0.06
G1 = 1.0
G2 = 1.3
A_SEMI = 1.0
T_BEAT = 2.0 * np.pi / abs(G2 - G1)


def secular_state(u):
    """Evaluate complex eccentricity z(u), eccentricity e(u), and perihelion longitude varpi(u)."""
    u_arr = np.asarray(u, dtype=float)
    z = C1 * np.exp(1j * G1 * u_arr) + C2 * np.exp(1j * G2 * u_arr)
    e = np.abs(z)
    varpi = np.angle(z)
    return z, e, varpi


def orbit_xy(e_val: float, varpi_val: float, n_pts: int = 500):
    """Compute Cartesian coordinates (x, y) of a Keplerian ellipse with focus at (0, 0)."""
    psi = np.linspace(0.0, 2.0 * np.pi, n_pts)
    r = A_SEMI * (1.0 - e_val ** 2) / (1.0 + e_val * np.cos(psi - varpi_val))
    return r * np.cos(psi), r * np.sin(psi)


def verify_model():
    """Verify analytical bounds and three epoch states."""
    u_dense = np.linspace(0.0, 2.0 * T_BEAT, 10000)
    _, e_dense, _ = secular_state(u_dense)
    assert abs(float(e_dense.min()) - 0.06) < 1e-5, f"Expected e_min=0.06, got {e_dense.min()}"
    assert abs(float(e_dense.max()) - 0.18) < 1e-5, f"Expected e_max=0.18, got {e_dense.max()}"

    epochs = [
        ("u=0", 0.0, 0.18, 0.0),
        ("u=T_beat/2", 0.5 * T_BEAT, 0.06, -2.0 * np.pi / 3.0),
        ("u=T_beat", T_BEAT, 0.18, 2.0 * np.pi / 3.0),
    ]
    for name, u_val, e_exp, w_exp in epochs:
        _, e_val, w_val = secular_state(u_val)
        assert abs(float(e_val) - e_exp) < 1e-12, f"{name}: expected e={e_exp}, got {e_val}"
        ang_diff = np.angle(np.exp(1j * (float(w_val) - w_exp)))
        assert abs(ang_diff) < 1e-12, f"{name}: expected varpi={w_exp}, got {w_val}"
    print(f"  [Verified] Two-mode secular model: e in [0.06, 0.18], T_beat = {T_BEAT:.4f}")


def create_figure(output_path=None):
    verify_model()
    if output_path is None:
        output_path = OUTPUT_PNG
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Standard 19.6 in width matching Figures 1-14
    fig_w, fig_h = 19.6, 10.6
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=200, facecolor="#ffffff")

    NAVY = "#0f172a"
    DARK_SLATE = "#1e293b"
    SLATE = "#334155"
    MUTED_SLATE = "#475569"
    BORDER_CARD = "#cbd5e1"
    BG_CARD = "#f8fafc"
    BG_BOX = "#ffffff"

    HEADER_BLUE = "#eff6ff"
    HEADER_BORDER = "#93c5fd"
    BLUE_ACCENT = "#2563eb"

    TEAL_LIGHT = "#f0fdfa"
    TEAL_BORDER = "#5eead4"
    TEAL_ACCENT = "#0d9488"

    PURPLE_ACCENT = "#7c3aed"

    halo_bbox = dict(boxstyle="square,pad=0.06", facecolor="#ffffff", edgecolor="none", alpha=0.90)

    # Common epoch styles across Panel A and Panel B
    EPOCH_SPECS = [
        {
            "label": r"$\boldsymbol{u = 0}$",
            "short": r"\begin{tabular}{@{}c@{}}$\boldsymbol{u = 0}$\\[-1pt]\textbf{(}$\boldsymbol{e = 0.18}$\textbf{)}\end{tabular}",
            "u": 0.0,
            "color": BLUE_ACCENT,
            "lw": 2.9,
            "z": 6,
        },
        {
            "label": r"$\boldsymbol{u = T_{\mathrm{beat}}/2}$",
            "short": r"$\boldsymbol{u = T_{\mathrm{beat}}/2}$\textbf{ (}$\boldsymbol{e = 0.06}$\textbf{)}",
            "u": 0.5 * T_BEAT,
            "color": TEAL_ACCENT,
            "lw": 2.9,
            "z": 7,
        },
        {
            "label": r"$\boldsymbol{u = T_{\mathrm{beat}}}$",
            "short": r"$\boldsymbol{u = T_{\mathrm{beat}}}$\textbf{ (}$\boldsymbol{e = 0.18}$\textbf{)}",
            "u": T_BEAT,
            "color": PURPLE_ACCENT,
            "lw": 2.9,
            "z": 8,
        },
    ]

    # -------------------------------------------------------------------------
    # Global Title & Subtitle (matching Figures 1-14: 32.0 / 27.0 pt)
    # -------------------------------------------------------------------------
    fig.text(
        0.50,
        0.958,
        r"\textbf{Secular Evolution of a Planetary Orbit}",
        fontsize=32.0,
        color=NAVY,
        ha="center",
        va="center",
    )
    fig.text(
        0.50,
        0.910,
        r"\textit{Precessing osculating ellipses and bounded eccentricity oscillations in a linear two-mode model}",
        fontsize=27.0,
        color=DARK_SLATE,
        ha="center",
        va="center",
    )

    ax_bg = fig.add_axes([0.0, 0.0, 1.0, 1.0], zorder=0)
    ax_bg.set_xlim(0.0, 1.0)
    ax_bg.set_ylim(0.0, 1.0)
    ax_bg.axis("off")

    # -------------------------------------------------------------------------
    # Two Equal-Width Parallel Panel Cards (A and B)
    # -------------------------------------------------------------------------
    y_card = 0.022
    h_card = 0.850
    x1, w1 = 0.014, 0.474
    x2, w2 = 0.512, 0.474
    hbar_h = 0.122
    hbar_bot = y_card + h_card - hbar_h
    row1_y = hbar_bot + 0.084
    sub_y = hbar_bot + 0.032

    panels_spec = [
        (
            x1, w1, "A",
            r"\textbf{Secular evolution of an orbit}",
            r"\textbf{Three epochs around the Sun (constant }$\boldsymbol{a = 1}$\textbf{)}",
            BLUE_ACCENT, HEADER_BLUE, HEADER_BORDER,
        ),
        (
            x2, w2, "B",
            r"\textbf{Bounded eccentricity variations}",
            r"\textbf{Illustrative two-mode Lagrange--Laplace model}",
            TEAL_ACCENT, TEAL_LIGHT, TEAL_BORDER,
        ),
    ]

    for px, pw, letter, title, subtitle, acc_color, bg_tint, bdr_color in panels_spec:
        ax_bg.add_patch(patches.FancyBboxPatch(
            (px, y_card), pw, h_card,
            boxstyle="round,pad=0.0,rounding_size=0.016",
            facecolor=BG_CARD, edgecolor=BORDER_CARD, linewidth=1.5, zorder=1,
        ))
        ax_bg.add_patch(patches.FancyBboxPatch(
            (px, hbar_bot), pw, hbar_h,
            boxstyle="round,pad=0.0,rounding_size=0.016",
            facecolor=bg_tint, edgecolor=bdr_color, linewidth=1.3, zorder=2,
        ))

        badge_d = 0.046
        badge_x = px + 0.026
        r_x = (badge_d / 2.0) * (fig_h / fig_w)
        ax_bg.add_patch(patches.Ellipse(
            (badge_x, row1_y), width=2.0 * r_x, height=badge_d,
            facecolor=acc_color, edgecolor="none", zorder=3,
        ))
        ax_bg.text(
            badge_x, row1_y, rf"\textbf{{{letter}}}",
            fontsize=20.0, color="#ffffff",
            ha="center", va="center", zorder=4,
        )

        # Row 1: Single-line title aligned beside circular badge
        ax_bg.text(
            badge_x + 0.021, row1_y, title,
            fontsize=23.5, color=NAVY, ha="left", va="center", zorder=4,
        )
        # Row 2: 23.0 pt subtitle left-aligned cleanly directly under circular badge
        ax_bg.text(
            badge_x - r_x, sub_y, subtitle,
            fontsize=23.0, color=MUTED_SLATE, ha="left", va="center", zorder=4,
        )

    # -------------------------------------------------------------------------
    # Bottom Summary Cards (explicit per-line spacing for clean TeX rendering)
    # -------------------------------------------------------------------------
    y_box = 0.032
    h_box = 0.106
    dy_line = 0.036

    bottom_specs = [
        (
            x1, w1, HEADER_BORDER,
            [
                r"\textbf{Constant semimajor axis }$\boldsymbol{a = 1}$\textbf{ around the Sun;}",
                r"\textbf{eccentricity }$\boldsymbol{e(u)}$\textbf{ and perihelion }$\boldsymbol{\varpi(u)}$\textbf{ evolve slowly.}",
            ],
        ),
        (
            x2, w2, TEAL_BORDER,
            [
                r"\textbf{Beating between frequencies }$\boldsymbol{g_1 = 1}$\textbf{ and }$\boldsymbol{g_2 = 1.3}$",
                r"\textbf{keeps the eccentricity bounded between 0.06 and 0.18.}",
            ],
        ),
    ]

    for px, pw, bdr_col, lines in bottom_specs:
        ax_bg.add_patch(patches.FancyBboxPatch(
            (px + 0.012, y_box), pw - 0.024, h_box,
            boxstyle="round,pad=0.0,rounding_size=0.014",
            facecolor=BG_BOX, edgecolor=bdr_col, linewidth=1.4, zorder=3,
        ))
        y_mid = y_box + h_box / 2.0
        for i, line in enumerate(lines):
            ly = y_mid + ((len(lines) - 1) / 2.0 - i) * dy_line
            ax_bg.text(
                px + pw / 2.0, ly, line,
                fontsize=18.5, color=DARK_SLATE,
                ha="center", va="center", zorder=4,
            )

    # -------------------------------------------------------------------------
    # Plot Geometry
    # -------------------------------------------------------------------------
    y_plot = 0.214
    h_plot = 0.514

    # Panel A Axes (equal-aspect orbital plane with clean margins)
    w_plot_A = w1 - 0.056
    axA = fig.add_axes([x1 + (w1 - w_plot_A) / 2.0 + 0.016, y_plot, w_plot_A, h_plot], zorder=5)
    axA.set_facecolor("#ffffff")
    axA.set_xlim(-1.58, 1.88)
    axA.set_ylim(-1.46, 1.46)
    axA.set_aspect("equal", adjustable="box")
    axA.set_xticks([-1.0, -0.5, 0.0, 0.5, 1.0, 1.5])
    axA.set_xticklabels(
        [r"$\boldsymbol{-1.0}$", r"$\boldsymbol{-0.5}$", r"\textbf{0}", r"\textbf{0.5}", r"\textbf{1.0}", r"\textbf{1.5}"],
        fontsize=16.2, color=SLATE,
    )
    axA.set_yticks([-1.0, -0.5, 0.0, 0.5, 1.0])
    axA.set_yticklabels(
        [r"$\boldsymbol{-1.0}$", r"$\boldsymbol{-0.5}$", r"\textbf{0}", r"\textbf{0.5}", r"\textbf{1.0}"],
        fontsize=16.2, color=SLATE,
    )
    axA.tick_params(axis="both", which="major", length=4.5, width=1.2, colors=SLATE, pad=4)
    axA.set_xlabel(r"$\boldsymbol{x\ /\ a}$", fontsize=19.8, color=NAVY, labelpad=4)
    axA.set_ylabel(r"$\boldsymbol{y\ /\ a}$", fontsize=19.8, color=NAVY, labelpad=4)
    for g in (-1.0, -0.5, 0.5, 1.0, 1.5):
        axA.axvline(g, color="#f1f5f9", lw=0.9, zorder=1)
    for g in (-1.0, -0.5, 0.5, 1.0):
        axA.axhline(g, color="#f1f5f9", lw=0.9, zorder=1)
    axA.axhline(0.0, color="#e2e8f0", lw=1.1, ls="-", zorder=2)
    axA.axvline(0.0, color="#e2e8f0", lw=1.1, ls="-", zorder=2)
    for sp in axA.spines.values():
        sp.set_edgecolor(BORDER_CARD)
        sp.set_linewidth(1.2)

    th_circ = np.linspace(0.0, 2.0 * np.pi, 300)
    axA.plot(np.cos(th_circ), np.sin(th_circ), color="#cbd5e1", lw=1.3, ls=":", zorder=2)

    axA.text(
        1.78, 0.06, r"$\boldsymbol{\psi = 0}$",
        fontsize=18.2, color=MUTED_SLATE,
        ha="right", va="bottom", bbox=halo_bbox, zorder=8,
    )

    peri_pts = []
    for spec in EPOCH_SPECS:
        _, e_val, w_val = secular_state(spec["u"])
        ex, ey = orbit_xy(float(e_val), float(w_val))
        axA.plot(
            ex, ey,
            color=spec["color"], lw=spec["lw"], alpha=0.95, zorder=spec["z"],
        )

        r_peri = A_SEMI * (1.0 - float(e_val))
        px_p = r_peri * np.cos(float(w_val))
        py_p = r_peri * np.sin(float(w_val))
        peri_pts.append((px_p, py_p, spec))
        axA.plot(
            [0.0, px_p], [0.0, py_p],
            color=spec["color"], lw=2.0, ls="--", alpha=0.78, zorder=spec["z"] - 1,
        )
        axA.scatter(
            [px_p], [py_p],
            s=84, facecolor=spec["color"], edgecolor="#ffffff", linewidth=1.7, zorder=10,
        )

    callout_layout = [
        (peri_pts[0], (1.82, -0.34), "right", "top"),
        (peri_pts[1], (-1.52, -1.39), "left", "bottom"),
        (peri_pts[2], (-1.52, 1.39), "left", "top"),
    ]
    for (px_p, py_p, spec), txt_xy, ha_v, va_v in callout_layout:
        axA.annotate(
            spec["short"],
            xy=(px_p, py_p),
            xytext=txt_xy,
            fontsize=17.8, color=spec["color"],
            ha=ha_v, va=va_v,
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#ffffff", edgecolor=spec["color"], linewidth=1.25, alpha=0.96),
            arrowprops=dict(arrowstyle="-|>", mutation_scale=13.5, color=spec["color"], lw=1.8, shrinkA=2, shrinkB=4),
            zorder=11,
        )

    axA.scatter([0.0], [0.0], s=400, facecolor="#fef3c7", edgecolor="none", alpha=0.90, zorder=9)
    axA.scatter([0.0], [0.0], s=170, facecolor="#f59e0b", edgecolor="#b45309", linewidth=1.7, zorder=11)
    axA.text(
        0.04, 0.13,
        r"\begin{tabular}{@{}l@{}}\textbf{Sun}\\[-1pt]\textbf{(focus)}\end{tabular}",
        fontsize=15.8, color="#92400e",
        ha="left", va="bottom", bbox=halo_bbox, zorder=12,
    )

    axA.text(
        1.80, 1.37,
        r"\begin{tabular}{@{}r@{}}\textbf{Dots \& dashed rays:}\\[-1pt]\textbf{perihelion direction }$\boldsymbol{\varpi}$\end{tabular}",
        fontsize=14.6, color=MUTED_SLATE,
        ha="right", va="top",
        bbox=dict(boxstyle="round,pad=0.24", facecolor="#f8fafc", edgecolor=BORDER_CARD, linewidth=1.1, alpha=0.96),
        zorder=11,
    )

    # -------------------------------------------------------------------------
    # Panel B Axes (Eccentricity e(u) vs normalized secular time u)
    # -------------------------------------------------------------------------
    w_plot_B = w2 - 0.098
    axB = fig.add_axes([x2 + 0.078, y_plot, w_plot_B, h_plot], zorder=5)
    axB.set_facecolor("#ffffff")

    u_max = 1.38 * T_BEAT
    axB.set_xlim(-1.5, u_max)
    axB.set_ylim(0.024, 0.232)

    axB.set_xticks([0.0, 5.0, 10.0, 15.0, 20.0, 25.0])
    axB.set_xticklabels([r"\textbf{0}", r"\textbf{5}", r"\textbf{10}", r"\textbf{15}", r"\textbf{20}", r"\textbf{25}"],
                        fontsize=16.2, color=SLATE)
    axB.set_yticks([0.06, 0.10, 0.14, 0.18])
    axB.set_yticklabels([r"\textbf{0.06}", r"\textbf{0.10}", r"\textbf{0.14}", r"\textbf{0.18}"],
                        fontsize=16.2, color=SLATE)
    axB.tick_params(axis="both", which="major", length=4.5, width=1.2, colors=SLATE, pad=4)
    axB.set_xlabel(r"\textbf{Normalized secular time }$\boldsymbol{u}$", fontsize=19.6, color=NAVY, labelpad=6)
    axB.set_ylabel(r"\textbf{Eccentricity }$\boldsymbol{e(u)}$", fontsize=19.6, color=NAVY, labelpad=6)

    for gx in (0.0, 5.0, 10.0, 15.0, 20.0, 25.0):
        axB.axvline(gx, color="#f1f5f9", lw=0.9, zorder=1)
    for gy in (0.06, 0.10, 0.14, 0.18):
        axB.axhline(gy, color="#f1f5f9", lw=0.9, zorder=1)
    for sp in axB.spines.values():
        sp.set_edgecolor(BORDER_CARD)
        sp.set_linewidth(1.2)

    axB.axhline(0.18, color="#94a3b8", lw=1.4, ls="--", zorder=2)
    axB.axhline(0.06, color="#94a3b8", lw=1.4, ls="--", zorder=2)
    axB.text(
        10.472, 0.184, r"$\boldsymbol{e_{\max} = C_1 + C_2 = 0.18}$",
        fontsize=18.2, color=MUTED_SLATE,
        ha="center", va="bottom", bbox=halo_bbox, zorder=5,
    )
    axB.text(
        28.3, 0.054, r"$\boldsymbol{e_{\min} = C_1 - C_2 = 0.06}$",
        fontsize=18.2, color=MUTED_SLATE,
        ha="right", va="top", bbox=halo_bbox, zorder=5,
    )

    u_grid = np.linspace(0.0, u_max, 600)
    _, e_grid, _ = secular_state(u_grid)
    axB.plot(u_grid, e_grid, color=DARK_SLATE, lw=3.2, zorder=4)

    epoch_callouts = [
        (EPOCH_SPECS[0], (1.5, 0.204), "left", "bottom", (0.0, 0.18)),
        (EPOCH_SPECS[1], (10.472, 0.083), "center", "bottom", (10.472, 0.06)),
        (EPOCH_SPECS[2], (20.944, 0.204), "center", "bottom", (20.944, 0.18)),
    ]
    for spec, txt_xy, ha_v, va_v, pt_xy in epoch_callouts:
        ux = spec["u"]
        _, ev, _ = secular_state(ux)
        axB.axvline(ux, color=spec["color"], lw=1.7, ls=":", alpha=0.68, zorder=3)
        axB.scatter(
            [ux], [float(ev)],
            s=138, facecolor=spec["color"], edgecolor="#ffffff", linewidth=2.1, zorder=8,
        )
        axB.annotate(
            spec["label"],
            xy=pt_xy,
            xytext=txt_xy,
            fontsize=19.2, color=spec["color"],
            ha=ha_v, va=va_v,
            bbox=dict(boxstyle="round,pad=0.25", facecolor="#ffffff", edgecolor=spec["color"], linewidth=1.25, alpha=0.96),
            arrowprops=dict(arrowstyle="-|>", mutation_scale=13.5, color=spec["color"], lw=1.8),
            zorder=9,
        )

    y_beat = 0.123
    axB.annotate(
        "",
        xy=(T_BEAT, y_beat),
        xytext=(0.0, y_beat),
        arrowprops=dict(arrowstyle="<|-|>", mutation_scale=14.5, color=SLATE, lw=2.0),
        zorder=6,
    )
    axB.text(
        0.5 * T_BEAT, y_beat + 0.0055,
        r"\textbf{Beat period\ \ }$\boldsymbol{T_{\mathrm{beat}} = \dfrac{2\pi}{|g_2 - g_1|} \approx 20.94}$",
        fontsize=17.8, color=NAVY,
        ha="center", va="bottom",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="#ffffff", edgecolor=BORDER_CARD, linewidth=1.15, alpha=0.96),
        zorder=7,
    )

    fig.savefig(output_path, dpi=200, facecolor="#ffffff")
    plt.close(fig)
    print(f"  [OK] Saved {output_path} ({output_path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    create_figure()
