#!/usr/bin/env python3
r"""
Generate publication-grade schematic:
"Measuring the Deflection from Photographic Plates (1922)"

Accompanies the section "From Photographic Plates to the Deflection Measurement".
Aesthetic & Design:
- Cosmic dark slate (#0b0f19) matching all other article scientific figures at 2400px width.
- Deep navy/slate panels (#0f172a, #1e293b) with cyan (#38bdf8), mint (#34d399), and amber (#fbbf24).
- Extra-large, bold typography matching the >=14 pt hierarchy of the other 2400px diagrams.
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import textwrap
import io
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams['mathtext.fontset'] = 'dejavusans'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['font.family'] = 'sans-serif'

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
OUT_IMG = PROJECT_DIR / "images" / "wallal_plate_measurement_method.png"
OUT_IMG_2X = PROJECT_DIR / "images" / "wallal_plate_measurement_method_2x.png"

W, H = 2400, 2380

# Palette
BG_COLOR = (11, 15, 25, 255)
CARD_BG = (15, 23, 42, 255)
CARD_BORDER = (51, 65, 85, 255)
CARD_HEADER_BG = (30, 41, 59, 255)

CYAN_BRIGHT = (56, 189, 248, 255)
CYAN_SOFT = (125, 211, 252, 255)
CYAN_DARK = (3, 105, 161, 255)
CYAN_BORDER = (2, 132, 199, 255)

MINT_BRIGHT = (52, 211, 153, 255)
MINT_SOFT = (110, 231, 183, 255)
MINT_DARK = (6, 95, 70, 255)
MINT_BORDER = (5, 150, 105, 255)

AMBER_BRIGHT = (251, 191, 36, 255)
AMBER_WARM = (245, 158, 11, 255)
AMBER_DARK = (120, 53, 15, 255)
AMBER_BORDER = (217, 119, 6, 255)

TEXT_WHITE = (255, 255, 255, 255)
TEXT_MUTED = (203, 213, 225, 255)
BORDER_SUBTLE = (51, 65, 85, 255)
MINT_TEXT_BRIGHT = (165, 255, 220, 255)
CYAN_TEXT_BRIGHT = (180, 240, 255, 255)


def get_font(size, bold=False, dejavu=False):
    if dejavu:
        paths = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
            else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    elif bold:
        paths = [
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
    else:
        paths = [
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_arrow(draw, x1, y1, x2, y2, color, width=3, arrow_size=12):
    draw.line([(x1, y1), (x2, y2)], fill=color, width=width)
    dx = x2 - x1
    dy = y2 - y1
    angle = math.atan2(dy, dx)
    angle1 = angle + math.radians(150)
    angle2 = angle - math.radians(150)
    ax1 = x2 + arrow_size * math.cos(angle1)
    ay1 = y2 + arrow_size * math.sin(angle1)
    ax2 = x2 + arrow_size * math.cos(angle2)
    ay2 = y2 + arrow_size * math.sin(angle2)
    draw.polygon([(x2, y2), (ax1, ay1), (ax2, ay2)], fill=color)


def draw_dashed_circle(draw, cx, cy, r, color, width=4, n_dash=48):
    for i in range(n_dash):
        if i % 2 == 0:
            a1 = 2 * math.pi * i / n_dash
            a2 = 2 * math.pi * (i + 1) / n_dash
            arc_pts = [
                (cx + r * math.cos(a1 + (a2 - a1) * (s / 4.0)),
                 cy + r * math.sin(a1 + (a2 - a1) * (s / 4.0)))
                for s in range(5)
            ]
            draw.line(arc_pts, fill=color, width=width)


def draw_text_centered(draw, cx, cy, text, font, fill, spacing=6):
    bbox = draw.multiline_textbbox((0, 0), text, font=font, spacing=spacing, align="center")
    x = cx - (bbox[0] + bbox[2]) / 2.0
    y = cy - (bbox[1] + bbox[3]) / 2.0
    draw.multiline_text((x, y), text, font=font, fill=fill, spacing=spacing, align="center")
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def render_math_latex(formula, fontsize=36, color='white', bold=True, supersample=3, max_width=None):
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.patch.set_alpha(0)
    fig.text(0, 0, formula, fontsize=fontsize, color=color, weight='bold' if bold else 'normal')
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=72 * supersample, transparent=True, bbox_inches='tight', pad_inches=0.02)
    plt.close(fig)
    buf.seek(0)
    im = Image.open(buf).convert('RGBA')
    target_w = max(1, int(round(im.width / supersample)))
    target_h = max(1, int(round(im.height / supersample)))
    if max_width is not None and target_w > max_width:
        scale = max_width / target_w
        target_w = int(round(target_w * scale))
        target_h = int(round(target_h * scale))
    return im.resize((target_w, target_h), Image.Resampling.LANCZOS)


def paste_math_centered(img, cx, cy, formula, fontsize=36, color='white', bold=True, supersample=3, max_width=None):
    math_img = render_math_latex(formula, fontsize=fontsize, color=color, bold=bold, supersample=supersample, max_width=max_width)
    x = int(round(cx - math_img.width / 2.0))
    y = int(round(cy - math_img.height / 2.0))
    img.alpha_composite(math_img, (x, y))
    return math_img.width, math_img.height


def draw_corona(img, cx, cy, max_r, min_r, color_rgb=(251, 191, 36)):
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    steps = list(range(max_r, min_r, -6))
    for i, cr in enumerate(steps):
        alpha = int(20 + 18 * (i / max(1, len(steps))))
        od.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=color_rgb + (alpha,))
    img.alpha_composite(overlay)


def generate_schematic(output_path=None, output_path_2x=None):
    if output_path is None:
        output_path = OUT_IMG
    if output_path_2x is None:
        output_path_2x = OUT_IMG_2X
    output_path = Path(output_path)
    output_path_2x = Path(output_path_2x)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path_2x.parent.mkdir(parents=True, exist_ok=True)

    img = Image.new("RGBA", (W, H), BG_COLOR)
    draw = ImageDraw.Draw(img)

    # Ambient starfield strictly outside panel bounds
    np.random.seed(101)
    for _ in range(160):
        sx = int(np.random.uniform(10, W - 10))
        sy = int(np.random.uniform(10, H - 10))
        if (20 < sx < W - 20 and 20 < sy < H - 20):
            continue
        sr = float(np.random.uniform(1, 2.5))
        sa = int(np.random.uniform(40, 150))
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 255, 255, sa))

    # --- Typography (TRUE >=14 pt-equivalent hierarchy at 2400px width) ---
    font_main_title = get_font(56, bold=True)
    font_subtitle = get_font(46, bold=False)
    font_badge = get_font(38, bold=True)

    font_panel_title = get_font(43, bold=True)
    font_panel_sub = get_font(39, bold=False)

    font_card_title = get_font(34, bold=True)
    font_card_sub = get_font(34, bold=False)
    font_plate_tag = get_font(32, bold=True)

    font_ret_header = get_font(33, bold=True)
    font_star_label = get_font(33, bold=True)
    font_eyepiece_cap = get_font(34, bold=True, dejavu=True)

    font_micro_title = get_font(36, bold=True)
    font_micro_main = get_font(35, bold=True)
    font_micro_body = get_font(35, bold=False)
    font_micro_bold = get_font(35, bold=True)

    font_sub_title = get_font(39, bold=True)
    font_sub_bullet = get_font(40, bold=False)

    font_call_title = get_font(34, bold=True)
    font_call_b = get_font(34, bold=True)

    font_proc_title = get_font(42, bold=True)
    font_step_title = get_font(39, bold=True, dejavu=True)
    font_step_desc = get_font(39, bold=False)

    # =========================================================================
    # 1. HEADER BANNER (y: 24 to 198)
    # =========================================================================
    hdr_x1, hdr_y1, hdr_x2, hdr_y2 = 28, 24, 2372, 198
    draw.rounded_rectangle([hdr_x1, hdr_y1, hdr_x2, hdr_y2], radius=14, fill=CARD_BG, outline=CARD_BORDER, width=2)

    draw.text((hdr_x1 + 34, hdr_y1 + 22),
              "MEASURING THE DEFLECTION FROM PHOTOGRAPHIC PLATES",
              font=font_main_title, fill=TEXT_WHITE)
    draw.text((hdr_x1 + 34, hdr_y1 + 104),
              "The Intermediate Plate Technique & Outer Reference System · Wallal (1922)",
              font=font_subtitle, fill=CYAN_SOFT)

    badge_w, badge_h = 448, 84
    badge_x = hdr_x2 - badge_w - 28
    badge_y = hdr_y1 + (hdr_y2 - hdr_y1 - badge_h) // 2
    draw.rounded_rectangle([badge_x, badge_y, badge_x + badge_w, badge_y + badge_h],
                           radius=12, fill=CARD_HEADER_BG, outline=BORDER_SUBTLE, width=2)
    draw_text_centered(draw, badge_x + badge_w // 2, badge_y + badge_h // 2,
                       "Plate Scale: ≈ 45″/mm", font=font_badge, fill=AMBER_BRIGHT)

    # =========================================================================
    # 2. LEFT PANEL: THE INTERMEDIATE-PLATE COMPARISON METHOD
    # =========================================================================
    p1_x1, p1_y1, p1_x2, p1_y2 = 28, 222, 1456, 2352
    draw.rounded_rectangle([p1_x1, p1_y1, p1_x2, p1_y2], radius=14, fill=CARD_BG, outline=BORDER_SUBTLE, width=2)

    hdr_h = 128
    draw.rounded_rectangle([p1_x1, p1_y1, p1_x2, p1_y1 + hdr_h], radius=14, fill=CARD_HEADER_BG, outline=BORDER_SUBTLE, width=1)
    draw.rectangle([p1_x1, p1_y1 + 88, p1_x2, p1_y1 + hdr_h], fill=CARD_HEADER_BG)
    draw.line([(p1_x1, p1_y1 + hdr_h), (p1_x2, p1_y1 + hdr_h)], fill=BORDER_SUBTLE, width=2)
    draw.text((p1_x1 + 28, p1_y1 + 18), "1. THE INTERMEDIATE-PLATE COMPARISON METHOD", font=font_panel_title, fill=MINT_BRIGHT)
    draw.text((p1_x1 + 28, p1_y1 + 72), "Differential comparison of eclipse and reference plates", font=font_panel_sub, fill=TEXT_MUTED)

    # --- ROW 1: THE THREE PLATES (y: 378 to 806) ---
    plate_w = 436
    plate_h = 428
    y_pl = 378
    plate_gap = 34

    e_stars = [(-112, -52), (-75, 64), (88, -46), (108, 56), (-44, -84), (50, 86), (-142, 24), (134, -20)]

    # Plate 1: Wallal Eclipse Plate
    pl1_x = p1_x1 + 26
    draw.rounded_rectangle([pl1_x, y_pl, pl1_x + plate_w, y_pl + plate_h], radius=12, fill=(13, 23, 38, 255), outline=MINT_BORDER, width=2)
    draw.rounded_rectangle([pl1_x, y_pl, pl1_x + plate_w, y_pl + 62], radius=12, fill=MINT_DARK, outline=MINT_BORDER, width=1)
    draw.rectangle([pl1_x, y_pl + 42, pl1_x + plate_w, y_pl + 62], fill=MINT_DARK)
    draw_text_centered(draw, pl1_x + plate_w / 2, y_pl + 31, "Wallal Eclipse Plate", font=font_card_title, fill=MINT_SOFT)

    pl1_cx = pl1_x + plate_w // 2
    pl1_cy = y_pl + 196
    draw_corona(img, pl1_cx, pl1_cy, 50, 16)
    draw = ImageDraw.Draw(img)
    draw.ellipse([pl1_cx - 20, pl1_cy - 20, pl1_cx + 20, pl1_cy + 20], fill=(8, 12, 18, 255), outline=AMBER_BRIGHT, width=2)
    for dx, dy in e_stars:
        draw.ellipse([pl1_cx + dx - 4, pl1_cy + dy - 4, pl1_cx + dx + 4, pl1_cy + dy + 4], fill=MINT_BRIGHT)
    draw_text_centered(draw, pl1_cx, y_pl + plate_h - 56, "Direct exposure\nduring eclipse", font=font_card_sub, fill=TEXT_MUTED)

    # Plate 2: Intermediate Plate (Tahiti)
    pl2_x = pl1_x + plate_w + plate_gap
    draw.rounded_rectangle([pl2_x, y_pl, pl2_x + plate_w, y_pl + plate_h], radius=12, fill=(35, 24, 15, 255), outline=AMBER_BORDER, width=2)
    draw.rounded_rectangle([pl2_x, y_pl, pl2_x + plate_w, y_pl + 62], radius=12, fill=AMBER_DARK, outline=AMBER_BORDER, width=1)
    draw.rectangle([pl2_x, y_pl + 42, pl2_x + plate_w, y_pl + 62], fill=AMBER_DARK)
    draw_text_centered(draw, pl2_x + plate_w / 2, y_pl + 31, "Intermediate Plate", font=font_card_title, fill=AMBER_BRIGHT)

    pl2_cx = pl2_x + plate_w // 2
    pl2_cy = y_pl + 196
    for dx, dy in e_stars:
        mdx = -dx
        draw.ellipse([pl2_cx + mdx - 5, pl2_cy + dy - 5, pl2_cx + mdx + 5, pl2_cy + dy + 5],
                     fill=(50, 30, 10, 255), outline=AMBER_BRIGHT, width=2)
    b_x, b_y, b_w_tag, b_h_tag = pl2_x + 16, y_pl + 76, 178, 48
    draw.rounded_rectangle([b_x, b_y, b_x + b_w_tag, b_y + b_h_tag], radius=8, fill=(60, 35, 12, 240), outline=AMBER_WARM, width=2)
    draw_text_centered(draw, b_x + b_w_tag // 2, b_y + b_h_tag // 2, "Reversed", font=font_plate_tag, fill=AMBER_BRIGHT)
    draw_text_centered(draw, pl2_cx, y_pl + plate_h - 56, "Exposed through\nglass (Tahiti)", font=font_card_sub, fill=AMBER_BRIGHT)

    # Plate 3: Tahiti Comparison Plate
    pl3_x = pl2_x + plate_w + plate_gap
    draw.rounded_rectangle([pl3_x, y_pl, pl3_x + plate_w, y_pl + plate_h], radius=12, fill=(12, 25, 42, 255), outline=CYAN_BORDER, width=2)
    draw.rounded_rectangle([pl3_x, y_pl, pl3_x + plate_w, y_pl + 62], radius=12, fill=CYAN_DARK, outline=CYAN_BORDER, width=1)
    draw.rectangle([pl3_x, y_pl + 42, pl3_x + plate_w, y_pl + 62], fill=CYAN_DARK)
    draw_text_centered(draw, pl3_x + plate_w / 2, y_pl + 31, "Tahiti Comparison Plate", font=font_card_title, fill=CYAN_SOFT)

    pl3_cx = pl3_x + plate_w // 2
    pl3_cy = y_pl + 196
    for dx, dy in e_stars:
        draw.ellipse([pl3_cx + dx - 4, pl3_cy + dy - 4, pl3_cx + dx + 4, pl3_cy + dy + 4], fill=CYAN_BRIGHT)
    # Dark pill background behind (Night Reference Field) so no stars overlap text
    draw.rounded_rectangle([pl3_cx - 196, pl3_cy - 26, pl3_cx + 196, pl3_cy + 26],
                           radius=8, fill=(10, 22, 38, 240), outline=CYAN_BORDER, width=1)
    draw_text_centered(draw, pl3_cx, pl3_cy, "(Night Reference Field)", font=font_plate_tag, fill=CYAN_SOFT)
    draw_text_centered(draw, pl3_cx, y_pl + plate_h - 56, "Direct night\nexposure (Tahiti)", font=font_card_sub, fill=TEXT_MUTED)

    # Contact Arrows
    draw_arrow(draw, pl1_x + plate_w + 3, y_pl + 196, pl2_x - 3, y_pl + 196, MINT_BRIGHT, width=4, arrow_size=11)
    draw_arrow(draw, pl3_x - 3, y_pl + 196, pl2_x + plate_w + 3, y_pl + 196, CYAN_BRIGHT, width=4, arrow_size=11)

    # --- ROW 2: MICROSCOPE RETICLE INSETS (y: 834 to 1564) ---
    y_ret = 834
    ret_h = 730
    draw.rounded_rectangle([p1_x1 + 24, y_ret, p1_x2 - 24, y_ret + ret_h], radius=12, fill=(10, 16, 28, 255), outline=CARD_BORDER, width=2)
    draw.text((p1_x1 + 40, y_ret + 24),
              "HIGH-MAGNIFICATION MICROMETER INSET (EMULSION-TO-EMULSION CONTACT)",
              font=font_ret_header, fill=TEXT_WHITE)
    draw.line([(p1_x1 + 40, y_ret + 74), (p1_x2 - 40, y_ret + 74)], fill=BORDER_SUBTLE, width=2)

    ep_r = 186
    ep_cy = y_ret + 356
    ep1_cx = p1_x1 + 236
    ep2_cx = p1_x2 - 236

    # Eyepiece 1
    draw.ellipse([ep1_cx - ep_r - 9, ep_cy - ep_r - 9, ep1_cx + ep_r + 9, ep_cy + ep_r + 9],
                 fill=(30, 41, 59, 255), outline=(71, 85, 105, 255), width=2)
    draw.ellipse([ep1_cx - ep_r, ep_cy - ep_r, ep1_cx + ep_r, ep_cy + ep_r],
                 fill=(6, 11, 20, 255), outline=MINT_BORDER, width=4)
    draw.line([(ep1_cx - ep_r, ep_cy), (ep1_cx + ep_r, ep_cy)], fill=(51, 65, 85, 180), width=1)
    draw.line([(ep1_cx, ep_cy - ep_r), (ep1_cx, ep_cy + ep_r)], fill=(51, 65, 85, 180), width=1)

    s1_x, s1_y = ep1_cx - 82, ep_cy
    s2_x, s2_y = ep1_cx + 82, ep_cy
    draw.ellipse([s1_x - 13, s1_y - 13, s1_x + 13, s1_y + 13], fill=MINT_BRIGHT, outline=TEXT_WHITE, width=2)
    draw_text_centered(draw, s1_x + 2, s1_y - 68, "Wallal Star", font=font_star_label, fill=MINT_BRIGHT)
    draw.line([(s1_x, s1_y - 44), (s1_x, s1_y - 17)], fill=MINT_BRIGHT, width=2)

    draw.ellipse([s2_x - 14, s2_y - 14, s2_x + 14, s2_y + 14], fill=(45, 25, 10, 255), outline=AMBER_BRIGHT, width=3)
    draw_text_centered(draw, s2_x - 20, s2_y - 118, "Intermediate", font=font_star_label, fill=AMBER_BRIGHT)
    draw.line([(s2_x, s2_y - 94), (s2_x, s2_y - 18)], fill=AMBER_BRIGHT, width=2)

    brk_y = s1_y + 46
    draw.line([(s1_x, brk_y), (s2_x, brk_y)], fill=TEXT_WHITE, width=3)
    draw.line([(s1_x, brk_y - 11), (s1_x, brk_y + 11)], fill=TEXT_WHITE, width=3)
    draw.line([(s2_x, brk_y - 11), (s2_x, brk_y + 11)], fill=TEXT_WHITE, width=3)
    paste_math_centered(img, ep1_cx, brk_y + 42, r'$\mathbf{d_1 = x_E - x_I}$', fontsize=38, color='white', bold=True)
    draw = ImageDraw.Draw(img)
    draw_text_centered(draw, ep1_cx, ep_cy + ep_r + 68, "Pair A: Wallal on\nIntermediate (d₁)", font=font_eyepiece_cap, fill=MINT_SOFT)

    # Eyepiece 2
    draw.ellipse([ep2_cx - ep_r - 9, ep_cy - ep_r - 9, ep2_cx + ep_r + 9, ep_cy + ep_r + 9],
                 fill=(30, 41, 59, 255), outline=(71, 85, 105, 255), width=2)
    draw.ellipse([ep2_cx - ep_r, ep_cy - ep_r, ep2_cx + ep_r, ep_cy + ep_r],
                 fill=(6, 11, 20, 255), outline=CYAN_BORDER, width=4)
    draw.line([(ep2_cx - ep_r, ep_cy), (ep2_cx + ep_r, ep_cy)], fill=(51, 65, 85, 180), width=1)
    draw.line([(ep2_cx, ep_cy - ep_r), (ep2_cx, ep_cy + ep_r)], fill=(51, 65, 85, 180), width=1)

    s3_x, s3_y = ep2_cx - 82, ep_cy
    s4_x, s4_y = ep2_cx + 82, ep_cy
    draw.ellipse([s3_x - 13, s3_y - 13, s3_x + 13, s3_y + 13], fill=CYAN_BRIGHT, outline=TEXT_WHITE, width=2)
    draw_text_centered(draw, s3_x + 2, s3_y - 68, "Tahiti Star", font=font_star_label, fill=CYAN_BRIGHT)
    draw.line([(s3_x, s3_y - 44), (s3_x, s3_y - 17)], fill=CYAN_BRIGHT, width=2)

    draw.ellipse([s4_x - 14, s4_y - 14, s4_x + 14, s4_y + 14], fill=(45, 25, 10, 255), outline=AMBER_BRIGHT, width=3)
    draw_text_centered(draw, s4_x - 20, s4_y - 118, "Intermediate", font=font_star_label, fill=AMBER_BRIGHT)
    draw.line([(s4_x, s4_y - 94), (s4_x, s4_y - 18)], fill=AMBER_BRIGHT, width=2)

    draw.line([(s3_x, brk_y), (s4_x, brk_y)], fill=TEXT_WHITE, width=3)
    draw.line([(s3_x, brk_y - 11), (s3_x, brk_y + 11)], fill=TEXT_WHITE, width=3)
    draw.line([(s4_x, brk_y - 11), (s4_x, brk_y + 11)], fill=TEXT_WHITE, width=3)
    paste_math_centered(img, ep2_cx, brk_y + 42, r'$\mathbf{d_2 = x_C - x_I}$', fontsize=38, color='white', bold=True)
    draw = ImageDraw.Draw(img)
    draw_text_centered(draw, ep2_cx, ep_cy + ep_r + 68, "Pair B: Tahiti on\nIntermediate (d₂)", font=font_eyepiece_cap, fill=CYAN_SOFT)

    # Center Card: MEASURING MICROSCOPE
    b_cx = (p1_x1 + p1_x2) // 2
    b_cy = ep_cy
    b_w, b_h = 508, 424
    draw.rounded_rectangle([b_cx - b_w // 2, b_cy - b_h // 2, b_cx + b_w // 2, b_cy + b_h // 2],
                           radius=12, fill=(18, 28, 48, 255), outline=BORDER_SUBTLE, width=2)
    draw_text_centered(draw, b_cx, b_cy - 154, "MEASURING\nMICROSCOPE", font=font_micro_title, fill=AMBER_BRIGHT, spacing=4)
    draw.line([(b_cx - 210, b_cy - 98), (b_cx + 210, b_cy - 98)], fill=BORDER_SUBTLE, width=2)
    draw_text_centered(draw, b_cx, b_cy - 52, "Emulsions in direct contact", font=font_micro_main, fill=TEXT_WHITE)
    draw_text_centered(draw, b_cx, b_cy + 14, "Both stellar images", font=font_micro_body, fill=TEXT_MUTED)
    draw_text_centered(draw, b_cx, b_cy + 58, "viewed together", font=font_micro_body, fill=TEXT_MUTED)
    draw_text_centered(draw, b_cx, b_cy + 122, "Micrometer measures", font=font_micro_bold, fill=MINT_BRIGHT)
    draw_text_centered(draw, b_cx, b_cy + 166, "their separation", font=font_micro_bold, fill=MINT_BRIGHT)

    # --- ROW 3: SUBTRACTION RESULT BANNER (y: 1594 to 2324) ---
    res_y = 1594
    res_h = 730
    draw.rounded_rectangle([p1_x1 + 24, res_y, p1_x2 - 24, res_y + res_h], radius=12, fill=(16, 28, 48, 255), outline=CYAN_BORDER, width=2)
    draw.text((p1_x1 + 48, res_y + 28), "FINAL STEP: SUBTRACTING THE TWO MEASUREMENTS", font=font_sub_title, fill=CYAN_BRIGHT)

    f_box_x1 = p1_x1 + 40
    f_box_y1 = res_y + 94
    f_box_w = (p1_x2 - p1_x1) - 80
    f_box_h = 132
    draw.rounded_rectangle([f_box_x1, f_box_y1, f_box_x1 + f_box_w, f_box_y1 + f_box_h],
                           radius=10, fill=(8, 14, 26, 255), outline=BORDER_SUBTLE, width=2)
    paste_math_centered(
        img,
        f_box_x1 + f_box_w // 2,
        f_box_y1 + f_box_h // 2,
        r'$\mathbf{\Delta x = d_1 - d_2 = (x_{\mathrm{Wallal}} - x_{\mathrm{Inter}}) - (x_{\mathrm{Tahiti}} - x_{\mathrm{Inter}}) = x_{\mathrm{Wallal}} - x_{\mathrm{Tahiti}}}$',
        fontsize=46,
        color='white',
        bold=True,
        max_width=f_box_w - 44,
    )
    draw = ImageDraw.Draw(img)

    bullets = [
        ("• The intermediate plate coordinates cancel out completely", AMBER_BRIGHT, 0),
        ("  from the subtraction.", AMBER_BRIGHT, 54),
        ("• Yields relative stellar shifts (Wallal vs. Tahiti) without", TEXT_MUTED, 134),
        ("  requiring absolute plate coordinates.", TEXT_MUTED, 188),
        ("• At the solar limb, 1.75″ corresponds to ≈ 39 μm", MINT_BRIGHT, 268),
        ("  on the plate.", MINT_BRIGHT, 322),
    ]
    for txt, col, dy in bullets:
        draw.text((p1_x1 + 48, res_y + 272 + dy), txt, font=font_sub_bullet, fill=col)

    # =========================================================================
    # 3. RIGHT PANEL: PLATE REDUCTION & THE 2° BOUNDARY
    # =========================================================================
    p2_x1, p2_y1, p2_x2, p2_y2 = 1484, 222, 2372, 2352
    draw.rounded_rectangle([p2_x1, p2_y1, p2_x2, p2_y2], radius=14, fill=CARD_BG, outline=BORDER_SUBTLE, width=2)

    draw.rounded_rectangle([p2_x1, p2_y1, p2_x2, p2_y1 + hdr_h], radius=14, fill=CARD_HEADER_BG, outline=BORDER_SUBTLE, width=1)
    draw.rectangle([p2_x1, p2_y1 + 88, p2_x2, p2_y1 + hdr_h], fill=CARD_HEADER_BG)
    draw.line([(p2_x1, p2_y1 + hdr_h), (p2_x2, p2_y1 + hdr_h)], fill=BORDER_SUBTLE, width=2)
    draw.text((p2_x1 + 28, p2_y1 + 18), "2. PLATE REDUCTION & 2° BOUNDARY", font=font_panel_title, fill=AMBER_BRIGHT)
    draw.text((p2_x1 + 28, p2_y1 + 72), "Separating plate errors from Einstein deflection", font=font_panel_sub, fill=TEXT_MUTED)

    # --- 17-INCH PLATE VISUALIZATION (580 x 580) ---
    plt_cx = (p2_x1 + p2_x2) // 2
    plt_cy = 678
    plt_size = 580
    plt_half = plt_size // 2

    draw.rounded_rectangle([plt_cx - plt_half, plt_cy - plt_half, plt_cx + plt_half, plt_cy + plt_half],
                           radius=14, fill=(8, 13, 24, 255), outline=CARD_BORDER, width=2)
    for g_off in range(-220, 240, 110):
        draw.line([(plt_cx + g_off, plt_cy - plt_half + 12), (plt_cx + g_off, plt_cy + plt_half - 12)],
                  fill=(22, 34, 58, 150), width=1)
        draw.line([(plt_cx - plt_half + 12, plt_cy + g_off), (plt_cx + plt_half - 12, plt_cy + g_off)],
                  fill=(22, 34, 58, 150), width=1)

    draw.rounded_rectangle([plt_cx - plt_half + 14, plt_cy - plt_half + 12, plt_cx + plt_half - 14, plt_cy - plt_half + 62],
                           radius=8, fill=(14, 24, 42, 235), outline=BORDER_SUBTLE, width=1)
    draw_text_centered(draw, plt_cx, plt_cy - plt_half + 37,
                       "17\" × 17\" Plate (≈ 5° × 5° Field)", font=font_plate_tag, fill=CYAN_SOFT)

    draw_corona(img, plt_cx, plt_cy, 76, 26)
    draw = ImageDraw.Draw(img)
    r_moon = 32
    draw.ellipse([plt_cx - r_moon, plt_cy - r_moon, plt_cx + r_moon, plt_cy + r_moon],
                 fill=(4, 7, 12, 255), outline=AMBER_BRIGHT, width=3)
    draw_text_centered(draw, plt_cx, plt_cy, "Sun", font=get_font(26, bold=True), fill=AMBER_BRIGHT)

    r_boundary = 172
    draw_dashed_circle(draw, plt_cx, plt_cy, r_boundary, AMBER_BRIGHT, width=4, n_dash=44)

    bnd_w, bnd_h = 414, 48
    bnd_x = plt_cx - bnd_w // 2
    bnd_y = plt_cy - r_boundary - bnd_h // 2 - 14
    draw.rounded_rectangle([bnd_x, bnd_y, bnd_x + bnd_w, bnd_y + bnd_h],
                           radius=9, fill=(40, 26, 12, 240), outline=AMBER_BRIGHT, width=2)
    draw_text_centered(draw, plt_cx, bnd_y + bnd_h // 2, "2° Reference Boundary",
                       font=get_font(31, bold=True), fill=AMBER_BRIGHT)

    inner_stars = [
        (58, 25), (66, 145), (70, 225), (62, 315),
        (94, 75), (104, 195), (114, 280), (98, 355),
        (134, 45), (140, 120), (144, 215), (138, 320),
    ]
    for r_s, th_deg in inner_stars:
        th = math.radians(th_deg)
        sx = plt_cx + r_s * math.cos(th)
        sy = plt_cy + r_s * math.sin(th)
        v_len = max(18, int(64.0 * (54.0 / r_s)))
        vx = sx + v_len * math.cos(th)
        vy = sy + v_len * math.sin(th)
        draw.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=(15, 23, 42, 255), outline=(148, 163, 184, 200), width=1)
        draw_arrow(draw, sx, sy, vx, vy, MINT_BRIGHT, width=3, arrow_size=10)
        draw.ellipse([vx - 6, vy - 6, vx + 6, vy + 6], fill=MINT_BRIGHT, outline=TEXT_WHITE, width=1)

    outer_stars = [
        (202, 20), (220, 65), (218, 118), (234, 165),
        (208, 200), (204, 236), (204, 304), (234, 345),
        (244, 48), (244, 134), (240, 315),
    ]
    for r_s, th_deg in outer_stars:
        th = math.radians(th_deg)
        sx = plt_cx + r_s * math.cos(th)
        sy = plt_cy + r_s * math.sin(th)
        draw.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=CYAN_BRIGHT, outline=TEXT_WHITE, width=1)
        draw.line([(sx - 9, sy), (sx + 9, sy)], fill=CYAN_SOFT, width=2)
        draw.line([(sx, sy - 9), (sx, sy + 9)], fill=CYAN_SOFT, width=2)

    # --- TWO DEDICATED CALLOUT CARDS (y: 1002 to 1326) ---
    c_y = 1002
    c_h = 324
    card_w_r = (p2_x2 - p2_x1 - 52) // 2  # 418 px

    # Card A: Inner Stars (< 2°)
    c1_x1 = p2_x1 + 18
    c1_x2 = c1_x1 + card_w_r
    draw.rounded_rectangle([c1_x1, c_y, c1_x2, c_y + c_h], radius=10, fill=(10, 24, 20, 235), outline=MINT_BORDER, width=2)
    draw.text((c1_x1 + 18, c_y + 20), "INNER STARS (< 2°)", font=font_call_title, fill=MINT_BRIGHT)
    draw.text((c1_x1 + 18, c_y + 84), "•", font=font_call_b, fill=TEXT_WHITE)
    draw.text((c1_x1 + 42, c_y + 84), "Larger expected", font=font_call_b, fill=TEXT_WHITE)
    draw.text((c1_x1 + 42, c_y + 128), "deflection", font=font_call_b, fill=TEXT_WHITE)
    draw.text((c1_x1 + 18, c_y + 190), "•", font=font_call_b, fill=MINT_TEXT_BRIGHT)
    draw.text((c1_x1 + 42, c_y + 190), "Measured relative", font=font_call_b, fill=MINT_TEXT_BRIGHT)
    draw.text((c1_x1 + 42, c_y + 234), "to outer reference", font=font_call_b, fill=MINT_TEXT_BRIGHT)
    draw.text((c1_x1 + 42, c_y + 278), "stars", font=font_call_b, fill=MINT_TEXT_BRIGHT)

    # Card B: Outer Stars (> 2°)
    c2_x1 = c1_x2 + 16
    c2_x2 = p2_x2 - 18
    draw.rounded_rectangle([c2_x1, c_y, c2_x2, c_y + c_h], radius=10, fill=(10, 20, 38, 235), outline=CYAN_BORDER, width=2)
    draw.text((c2_x1 + 18, c_y + 20), "OUTER STARS (> 2°)", font=font_call_title, fill=CYAN_BRIGHT)
    draw.text((c2_x1 + 18, c_y + 84), "•", font=font_call_b, fill=TEXT_WHITE)
    draw.text((c2_x1 + 42, c_y + 84), "Small expected", font=font_call_b, fill=TEXT_WHITE)
    draw.text((c2_x1 + 42, c_y + 128), "deflection", font=font_call_b, fill=TEXT_WHITE)
    draw.text((c2_x1 + 18, c_y + 190), "•", font=font_call_b, fill=CYAN_TEXT_BRIGHT)
    draw.text((c2_x1 + 42, c_y + 190), "Used to determine", font=font_call_b, fill=CYAN_TEXT_BRIGHT)
    draw.text((c2_x1 + 42, c_y + 234), "plate corrections", font=font_call_b, fill=CYAN_TEXT_BRIGHT)

    # --- PANEL 2 BOTTOM SUMMARY CARD (y: 1358 to 2324) ---
    s2_y = 1358
    s2_h = 966
    draw.rounded_rectangle([p2_x1 + 18, s2_y, p2_x2 - 18, s2_y + s2_h],
                           radius=12, fill=(16, 24, 38, 255), outline=CARD_BORDER, width=2)
    draw.text((p2_x1 + 38, s2_y + 30), "PLATE REDUCTION PROCEDURE", font=font_proc_title, fill=AMBER_BRIGHT)
    draw.line([(p2_x1 + 38, s2_y + 86), (p2_x2 - 38, s2_y + 86)], fill=BORDER_SUBTLE, width=2)

    r2_bullets = [
        ("Step 1 · Outer Reference Frame",
         "Outer stars determine scale, orientation, and position corrections.", CYAN_BRIGHT),
        ("Step 2 · Inner-Star Displacements",
         "After applying those corrections, inner-star shifts are examined for the expected radial pattern.", MINT_BRIGHT),
        ("Step 3 · Least-Squares Solution",
         "The measured displacements on each plate are combined to estimate the solar-limb deflection.", AMBER_BRIGHT),
    ]

    cur_by = s2_y + 118
    for b_title, b_desc, b_col in r2_bullets:
        draw.text((p2_x1 + 38, cur_by), "▸ " + b_title, font=font_step_title, fill=b_col)
        lines = textwrap.wrap(b_desc, width=34)
        for idx, l in enumerate(lines):
            draw.text((p2_x1 + 66, cur_by + 60 + idx * 50), l, font=font_step_desc, fill=TEXT_MUTED)
        cur_by += 276

    # Outer border
    draw.rectangle([0, 0, W - 1, H - 1], outline=BORDER_SUBTLE, width=2)

    output_path_2x.parent.mkdir(parents=True, exist_ok=True)
    img.save(output_path_2x, "PNG", optimize=True)
    print(f"Saved 2x image to {output_path_2x}")

    img_1x = img.resize((680, int(H * (680.0 / W))), Image.Resampling.LANCZOS)
    img_1x.save(output_path, "PNG", optimize=True)
    print(f"Saved 1x image to {output_path}")


if __name__ == "__main__":
    generate_schematic()
