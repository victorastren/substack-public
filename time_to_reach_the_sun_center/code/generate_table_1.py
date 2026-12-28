#!/usr/bin/env python3
"""
generate_table_1.py

Renders a themed, publication-grade Table 1 ("Comparison of Calculated Fall Times")
for the Substack version of the Sun free-fall article, matching the visual identity,
color palette, model line styles, and typography of Figures 1-3.

Reads exact numerical values from:
  outputs/model_comparison.csv

Outputs:
  images/table_1.png (300 dpi)
"""

from pathlib import Path
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.lines import Line2D

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent if SCRIPT_DIR.name == "code" else SCRIPT_DIR
CSV_PATH = PROJECT_DIR / "outputs" / "model_comparison.csv"
OUTPUT_PNG = PROJECT_DIR / "images" / "table_1.png"


def format_signed_pct(val: float) -> str:
    """Format percentage with explicit sign and proper Unicode minus."""
    if val >= 0:
        return f"+{val:.1f}%"
    return f"\u2212{abs(val):.1f}%"


def main() -> None:
    df = pd.read_csv(CSV_PATH).set_index("model_key")

    matplotlib.rcParams.update(
        {
            "text.usetex": False,
            "mathtext.fontset": "dejavusans",
            "font.family": "sans-serif",
            "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        }
    )

    # Palette matched verbatim to Figures 1-3
    BG_WHITE = "#ffffff"
    CARD_BG = "#f8fafc"
    CARD_BORDER = "#cbd5e1"
    HEADER_BG = "#e2e8f0"
    HEADER_TEXT = "#1e293b"
    HEADER_SUBTEXT = "#475569"
    NAVY = "#0f172a"
    DARK_SLATE = "#1e293b"
    SLATE = "#334155"
    MUTED_SLATE = "#475569"
    LIGHT_MUTED = "#64748b"
    DIVIDER = "#e2e8f0"
    BAR_TRACK = "#e2e8f0"

    SOLAR_AMBER = "#d97706"
    SOLAR_AMBER_DARK = "#b45309"
    SOLAR_AMBER_DEEP = "#92400e"
    SOLAR_AMBER_BG = "#fffbeb"
    SOLAR_AMBER_PILL = "#fef3c7"
    SOLAR_AMBER_BORDER = "#f59e0b"

    HOM_SLATE = "#475569"
    POINT_BLUE = "#2563eb"
    CONST_GREEN = "#059669"

    # Exact row order matching article.md and Figure 2/3 legend styles
    row_specs = [
        ("constant", "Constant gravity", CONST_GREEN, (0, (1.4, 1.4)), 2.9, False),
        ("point_mass", "Point mass", POINT_BLUE, (0, (4.8, 1.7, 1.1, 1.7)), 2.8, False),
        ("homogeneous", "Homogeneous sphere", HOM_SLATE, (0, (4.5, 1.8)), 2.7, False),
        ("solar_bs2005", "BS2005-OP", SOLAR_AMBER, "solid", 3.3, True),
    ]

    ref_time = float(df.loc["solar_bs2005", "fall_time_min"])

    fig_w, fig_h = 13.0, 5.20
    fig = plt.figure(figsize=(fig_w, fig_h), dpi=300, facecolor=BG_WHITE)
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.axis("off")

    # Title (mirrors Figures 1-3 hierarchy)
    ax.text(
        0.50, 0.900,
        "Comparison of Calculated Fall Times",
        fontsize=28.0, fontweight="bold", color=NAVY,
        ha="center", va="center",
    )

    # Rounded outer table card
    cx, cw = 0.018, 0.964
    cy, ch = 0.105, 0.695
    rounding = 0.022

    # Subtle outer drop shadow for editorial depth
    ax.add_patch(
        patches.FancyBboxPatch(
            (cx, cy - 0.008), cw, ch,
            boxstyle=f"round,pad=0.0,rounding_size={rounding}",
            facecolor="#e2e8f0", edgecolor="none", alpha=0.55, zorder=0,
        )
    )

    # Clip path so header and alternating rows fit cleanly inside rounded corners
    card_clip = patches.FancyBboxPatch(
        (cx, cy), cw, ch,
        boxstyle=f"round,pad=0.0,rounding_size={rounding}",
        facecolor=BG_WHITE, edgecolor="none", zorder=1,
    )
    ax.add_patch(card_clip)

    # Vertical geometry (header + 4 rows)
    hdr_h = 0.150
    body_h = ch - hdr_h
    row_h = body_h / len(row_specs)
    hdr_y = cy + body_h

    # Soft cool-slate header band with thin solar-amber accent rule
    hdr_rect = patches.Rectangle((cx, hdr_y), cw, hdr_h, facecolor=HEADER_BG, edgecolor="none", zorder=2)
    hdr_rect.set_clip_path(card_clip)
    ax.add_patch(hdr_rect)

    accent_line = patches.Rectangle((cx, hdr_y), cw, 0.008, facecolor=SOLAR_AMBER_BORDER, edgecolor="none", zorder=5)
    accent_line.set_clip_path(card_clip)
    ax.add_patch(accent_line)

    # Column layout (normalized figure coordinates inside card)
    x_swatch_l = cx + 0.020
    x_swatch_r = cx + 0.056
    x_model = cx + 0.070
    x_alpha = cx + 0.342
    x_time = cx + 0.564
    x_bar_l = cx + 0.590
    x_bar_w = 0.160
    bar_max_min = 45.0
    x_err = cx + cw - 0.020

    # Header labels (consistent 18.5 pt bold across all columns)
    hdr_ty = hdr_y + hdr_h * 0.52
    ax.text(x_swatch_l, hdr_ty, "Model", fontsize=18.5, fontweight="bold", color=HEADER_TEXT, ha="left", va="center", zorder=4)
    ax.text(x_alpha, hdr_ty, "α = t/τ" + r"$_{\!\odot}$", fontsize=18.5, fontweight="bold", color=HEADER_TEXT, ha="center", va="center", zorder=4)
    ax.text(x_time, hdr_ty, "Fall time (min)", fontsize=18.5, fontweight="bold", color=HEADER_TEXT, ha="right", va="center", zorder=4)
    ax.text(x_bar_l + x_bar_w / 2, hdr_ty, "Duration (min)", fontsize=18.5, fontweight="bold", color=HEADER_TEXT, ha="center", va="center", zorder=4)
    ax.text(x_err, hdr_ty, "Relative error", fontsize=18.5, fontweight="bold", color=HEADER_TEXT, ha="right", va="center", zorder=4)

    # Data rows
    for idx, (key, label, color, ls, lw, is_ref) in enumerate(row_specs):
        row = df.loc[key]
        ry = hdr_y - (idx + 1) * row_h
        ry_mid = ry + row_h * 0.5

        if is_ref:
            row_bg = SOLAR_AMBER_BG
        else:
            row_bg = BG_WHITE if idx % 2 == 0 else CARD_BG

        rect = patches.Rectangle((cx, ry), cw, row_h, facecolor=row_bg, edgecolor="none", zorder=2)
        rect.set_clip_path(card_clip)
        ax.add_patch(rect)

        if is_ref:
            # Warm amber highlight border & left stripe for BS2005-OP reference row
            stripe = patches.Rectangle((cx, ry), 0.008, row_h, facecolor=SOLAR_AMBER, edgecolor="none", zorder=5)
            stripe.set_clip_path(card_clip)
            ax.add_patch(stripe)
            top_rule = patches.Rectangle((cx, ry + row_h - 0.003), cw, 0.004, facecolor=SOLAR_AMBER_BORDER, edgecolor="none", zorder=4)
            top_rule.set_clip_path(card_clip)
            ax.add_patch(top_rule)
        elif idx > 0:
            ax.plot([cx, cx + cw], [ry + row_h, ry + row_h], color=DIVIDER, linewidth=1.1, zorder=3)

        # Model legend-matched line swatch (matches Figures 2 & 3)
        ax.add_line(
            Line2D(
                [x_swatch_l, x_swatch_r], [ry_mid, ry_mid],
                color=color, linestyle=ls, linewidth=lw,
                solid_capstyle="round", dash_capstyle="round", zorder=4,
            )
        )
        if is_ref:
            ax.scatter([0.5 * (x_swatch_l + x_swatch_r)], [ry_mid], s=42, color=color, edgecolor=BG_WHITE, linewidth=0.9, zorder=5)

        weight = "bold" if is_ref else "normal"
        text_color = NAVY if is_ref else DARK_SLATE

        # Model name
        ax.text(x_model, ry_mid, label, fontsize=19.0, fontweight=weight, color=text_color, ha="left", va="center", zorder=4)

        # Dimensionless coefficient alpha
        alpha_val = float(row["alpha"])
        ax.text(x_alpha, ry_mid, f"{alpha_val:.3f}", fontsize=19.0, fontweight=weight, color=text_color, ha="center", va="center", zorder=4)

        # Fall time (min)
        t_val = float(row["fall_time_min"])
        ax.text(
            x_time, ry_mid, f"{t_val:.2f}",
            fontsize=19.5, fontweight="bold" if is_ref else "normal",
            color=SOLAR_AMBER_DARK if is_ref else DARK_SLATE,
            ha="right", va="center", zorder=4,
        )

        # Sleek horizontal comparison bar (0 to 45 min)
        bar_h = 0.030
        bar_y = ry_mid - bar_h / 2
        ax.add_patch(
            patches.FancyBboxPatch(
                (x_bar_l, bar_y), x_bar_w, bar_h,
                boxstyle="round,pad=0.0,rounding_size=0.009",
                facecolor=BAR_TRACK, edgecolor="none", zorder=3,
            )
        )
        fill_w = x_bar_w * min(t_val / bar_max_min, 1.0)
        ax.add_patch(
            patches.FancyBboxPatch(
                (x_bar_l, bar_y), fill_w, bar_h,
                boxstyle="round,pad=0.0,rounding_size=0.009",
                facecolor=color, edgecolor="none",
                alpha=0.95 if is_ref else 0.78, zorder=4,
            )
        )

        # Relative error / Reference badge
        if is_ref:
            pill_w, pill_h = 0.132, 0.072
            ax.add_patch(
                patches.FancyBboxPatch(
                    (x_err - pill_w, ry_mid - pill_h / 2), pill_w, pill_h,
                    boxstyle="round,pad=0.0,rounding_size=0.017",
                    facecolor=SOLAR_AMBER_PILL, edgecolor=SOLAR_AMBER_BORDER,
                    linewidth=1.45, zorder=4,
                )
            )
            ax.text(
                x_err - pill_w / 2, ry_mid, "Reference",
                fontsize=15.5, fontweight="bold", color=SOLAR_AMBER_DEEP,
                ha="center", va="center", zorder=5,
            )
        else:
            err_val = float(row["relative_error_pct"])
            err_str = format_signed_pct(err_val)
            ax.text(
                x_err, ry_mid, err_str,
                fontsize=19.0, fontweight="normal", color=SLATE,
                ha="right", va="center", zorder=4,
            )

    # Dashed reference line across all bars at BS2005-OP fall time (30.65 min)
    x_ref = x_bar_l + x_bar_w * (ref_time / bar_max_min)
    ax.plot(
        [x_ref, x_ref], [cy + 0.012, hdr_y - 0.012],
        color=SOLAR_AMBER_DARK, linestyle=(0, (3.2, 2.2)),
        linewidth=1.45, alpha=0.85, zorder=6,
    )

    # Subtle outer card border on top of clipped patches
    ax.add_patch(
        patches.FancyBboxPatch(
            (cx, cy), cw, ch,
            boxstyle=f"round,pad=0.0,rounding_size={rounding}",
            facecolor="none", edgecolor=CARD_BORDER, linewidth=1.6, zorder=7,
        )
    )

    # Minimal scale ticks directly beneath the bar column
    for tick_val in (0, 15, 30, 45):
        tx = x_bar_l + x_bar_w * (tick_val / bar_max_min)
        ax.text(tx, cy - 0.048, f"{tick_val}", fontsize=16.5, color=MUTED_SLATE, ha="center", va="center")

    OUTPUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUTPUT_PNG, dpi=300, facecolor=BG_WHITE, bbox_inches="tight", pad_inches=0.14)
    plt.close(fig)
    print(f"Saved {OUTPUT_PNG}")


if __name__ == "__main__":
    main()
