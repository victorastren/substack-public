#!/usr/bin/env python3
r"""
Generate publication-quality experimental design schematic:
"Experimental Design of the Wallal Astrometric Test (1922)"

Designed to accompany the section "Preparing the Wallal Experiment".
Color Palette: Cosmic Dark Slate (#0b0f19) matching the article's
scientific diagrams (deflection_predictions_comparison & light_deflection_geometry)
at the same 2400px canvas width and high-legibility typography hierarchy.
Visualizes the two separate comparisons:
1. Tahiti reference field vs. Wallal eclipse field (measures gravitational deflection)
2. Wallal check field (tests whether comparable shifts arise from instrumental systematics)
"""

from pathlib import Path
import random
import math
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
DEFAULT_OUT = PROJECT_DIR / "images" / "wallal_experimental_design.png"

# Color Palette: Cosmic Dark Slate (#0b0f19) matching other scientific diagrams
BG_COLOR = (11, 15, 25, 255)         # #0b0f19
CARD_BG = (15, 23, 42, 255)          # #0f172a (deep midnight slate)
HEADER_BG = (30, 41, 59, 255)        # #1e293b
HEADER_BORDER = (71, 85, 105, 255)   # #475569
TEXT_WHITE = (255, 255, 255, 255)    # #ffffff
TEXT_MUTED = (203, 213, 225, 255)    # #cbd5e1
BORDER_SUBTLE = (51, 65, 85, 255)    # #334155

# Tahiti Accent: Cyan / Sky Blue
CYAN_ACCENT = (56, 189, 248, 255)    # #38bdf8
CYAN_DARK = (3, 105, 161, 255)       # #0369a1
CYAN_LIGHT = (186, 230, 253, 255)    # #bae6fd
CYAN_BORDER = (2, 132, 199, 255)     # #0284c7

# Wallal Eclipse Accent: Mint / Emerald Green
MINT_ACCENT = (52, 211, 153, 255)    # #34d399
MINT_DARK = (6, 95, 70, 255)         # #065f46
MINT_LIGHT = (167, 243, 208, 255)    # #a7f3d0
MINT_BORDER = (5, 150, 105, 255)     # #059669

# Check Field Accent: Lavender / Indigo
INDIGO_ACCENT = (165, 180, 252, 255) # #a5b4fc
INDIGO_DARK = (55, 48, 163, 255)     # #3730a3
INDIGO_LIGHT = (199, 210, 254, 255)  # #c7d2fe
INDIGO_BORDER = (99, 102, 241, 255)  # #6366f1


def get_font(size, bold=False, dejavu=False):
    """Load LiberationSans (compact, crisp) or DejaVuSans (for math symbols like ∝)."""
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


def draw_star(draw, cx, cy, r=4, color=(255, 255, 255, 255)):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)


def create_schematic(output_path=None):
    if output_path is None:
        output_path = DEFAULT_OUT
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Canvas dimensions: 2400 x 1970 px (tight bottom padding, extra-large typography)
    W, H = 2400, 1970
    img = Image.new('RGBA', (W, H), BG_COLOR)
    draw = ImageDraw.Draw(img)

    # Background subtle starfield outside card bounds
    random.seed(101)
    for _ in range(160):
        sx = random.randint(10, W - 10)
        sy = random.randint(10, H - 10)
        if (20 <= sx <= W - 20) and (130 <= sy <= H - 20):
            continue
        sr = random.choice([1, 2, 2, 3])
        s_alpha = random.randint(35, 110)
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(255, 255, 255, s_alpha))

    # Typography: main title stays 52px; badges, labels, bullets, and bottom banners enlarged further
    font_main_title = get_font(52, bold=True, dejavu=True)
    font_card_title = get_font(46, bold=True)
    font_badge = get_font(38, bold=True)
    font_body_bold = get_font(42, bold=True)
    font_body = get_font(42, bold=False)
    font_mini_label = get_font(38, bold=True)
    font_comp_arrow = get_font(22, bold=True)
    font_banner_title = get_font(42, bold=True)
    font_banner_title_r = get_font(40, bold=True)
    font_banner_body_l = get_font(44, bold=False)
    font_banner_body_l_math = get_font(42, bold=False, dejavu=True)
    font_banner_body_r = get_font(40, bold=False)

    # 1. Main Title Badge Box at top
    title_text = "Experimental Design of the Wallal Astrometric Test (1922)"
    tb = draw.textbbox((0, 0), title_text, font=font_main_title)
    tw = tb[2] - tb[0]
    th = tb[3] - tb[1]
    pad_x, pad_y = 44, 20
    bw = tw + 2 * pad_x
    bh = th + 2 * pad_y
    bx = (W - bw) // 2
    by = 28

    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=12, fill=HEADER_BG, outline=HEADER_BORDER, width=2)
    draw.text((W / 2, by + bh / 2), title_text, font=font_main_title, fill=TEXT_WHITE, anchor="mm")

    # 2. Main 3 Column Cards
    card_top = by + bh + 34  # ~154
    card_bottom = 1344

    # Horizontal layout: 24 + 720 + 160 + 722 + 30 + 720 + 24 = 2400
    c1_x1, c1_x2 = 24, 744
    c2_x1, c2_x2 = 904, 1626
    c3_x1, c3_x2 = 1656, 2376

    disc_r = 82
    disc_cy = card_top + 276

    star_offsets = [(-55, -41), (-32, 26), (45, -45), (55, 23), (-14, -59), (20, 50), (-59, 0), (38, -11), (-7, 14)]

    # Helper to draw bullet blocks with clean hanging indent (supports inline continuation or label-only line 1)
    def draw_bullets(x1, start_y, bullets, accent, line_gap=51, block_gap=32):
        cur_y = start_y
        for lbl, lines in bullets:
            draw.ellipse([x1 + 26, cur_y + 16, x1 + 40, cur_y + 30], fill=accent)
            draw.text((x1 + 54, cur_y), lbl, font=font_body_bold, fill=TEXT_WHITE)
            w_lbl = draw.textbbox((0, 0), lbl, font=font_body_bold)[2]
            draw.text((x1 + 54 + w_lbl, cur_y), lines[0], font=font_body, fill=TEXT_MUTED)
            for idx, extra in enumerate(lines[1:], start=1):
                draw.text((x1 + 54, cur_y + idx * line_gap), extra, font=font_body, fill=TEXT_MUTED)
            cur_y += len(lines) * line_gap + block_gap

    # ================= CARD 1: TAHITI REFERENCE FIELD =================
    draw.rounded_rectangle([c1_x1, card_top, c1_x2, card_bottom], radius=16, fill=CARD_BG, outline=CYAN_BORDER, width=3)
    c1_cx = (c1_x1 + c1_x2) // 2

    draw.text((c1_cx, card_top + 52), "Tahiti Reference Field", font=font_card_title, fill=TEXT_WHITE, anchor="mm")

    b1 = "Reference field · May 1922"
    b1_bb = draw.textbbox((0, 0), b1, font=font_badge)
    b1_w = b1_bb[2] - b1_bb[0] + 48
    b1_top, b1_h = card_top + 96, 66
    draw.rounded_rectangle([c1_cx - b1_w // 2, b1_top, c1_cx + b1_w // 2, b1_top + b1_h],
                           radius=33, fill=CYAN_DARK, outline=CYAN_ACCENT, width=2)
    draw.text((c1_cx, b1_top + b1_h / 2), b1, font=font_badge, fill=CYAN_LIGHT, anchor="mm")

    draw.ellipse([c1_cx - disc_r, disc_cy - disc_r, c1_cx + disc_r, disc_cy + disc_r],
                 fill=(7, 10, 19, 255), outline=CYAN_ACCENT, width=4)
    for ox, oy in star_offsets:
        draw_star(draw, c1_cx + ox, disc_cy + oy, r=4, color=(255, 255, 255, 255))
    draw_star(draw, c1_cx + 55, disc_cy + 23, r=5, color=(254, 240, 138, 255))
    draw_star(draw, c1_cx - 55, disc_cy - 41, r=5, color=(254, 240, 138, 255))

    draw.text((c1_cx, disc_cy + disc_r + 58), "Sun far from field\nNight observation",
              font=font_mini_label, fill=CYAN_ACCENT, anchor="mm", align="center", spacing=8)

    sep_y = card_top + 502
    draw.line([(c1_x1 + 32, sep_y), (c1_x2 - 32, sep_y)], fill=BORDER_SUBTLE, width=2)

    c1_bullets = [
        ("Target: ", ["Same stars as the", "eclipse field"]),
        ("Timing: ", ["Night observations", "in May 1922"]),
        ("Control: ", ["Similar latitude;", "matched hour angle, zenith", "distance, and temperature"]),
        ("Reference: ", ["Stellar positions", "with negligible solar", "deflection"]),
    ]
    draw_bullets(c1_x1, sep_y + 38, c1_bullets, CYAN_ACCENT)

    # ================= CONNECTOR BETWEEN 1 & 2 =================
    arr_cx = (c1_x2 + c2_x1) // 2  # 824
    arr_cy = disc_cy

    draw.line([(c1_x2 + 3, arr_cy), (c1_x2 + 12, arr_cy)], fill=MINT_ACCENT, width=5)
    draw.line([(c2_x1 - 12, arr_cy), (c2_x1 - 3, arr_cy)], fill=MINT_ACCENT, width=5)
    draw.polygon([(c2_x1 - 2, arr_cy), (c2_x1 - 14, arr_cy - 9), (c2_x1 - 14, arr_cy + 9)], fill=MINT_ACCENT)
    draw.polygon([(c1_x2 + 2, arr_cy), (c1_x2 + 14, arr_cy - 9), (c1_x2 + 14, arr_cy + 9)], fill=MINT_ACCENT)

    box_w, box_h = 138, 76
    draw.rounded_rectangle([arr_cx - box_w // 2, arr_cy - box_h // 2, arr_cx + box_w // 2, arr_cy + box_h // 2],
                           radius=14, fill=HEADER_BG, outline=MINT_ACCENT, width=3)
    draw.text((arr_cx, arr_cy - 14), "COMPARED", font=font_comp_arrow, fill=MINT_ACCENT, anchor="mm")
    draw.text((arr_cx, arr_cy + 14), "WITH", font=font_comp_arrow, fill=MINT_ACCENT, anchor="mm")

    # ================= CARD 2: WALLAL ECLIPSE FIELD =================
    draw.rounded_rectangle([c2_x1, card_top, c2_x2, card_bottom], radius=16, fill=CARD_BG, outline=MINT_BORDER, width=3)
    c2_cx = (c2_x1 + c2_x2) // 2

    draw.text((c2_cx, card_top + 52), "Wallal Eclipse Field", font=font_card_title, fill=TEXT_WHITE, anchor="mm")

    b2 = "Totality Sky · 21 Sept 1922"
    b2_bb = draw.textbbox((0, 0), b2, font=font_badge)
    b2_w = b2_bb[2] - b2_bb[0] + 48
    draw.rounded_rectangle([c2_cx - b2_w // 2, b1_top, c2_cx + b2_w // 2, b1_top + b1_h],
                           radius=33, fill=MINT_DARK, outline=MINT_ACCENT, width=2)
    draw.text((c2_cx, b1_top + b1_h / 2), b2, font=font_badge, fill=MINT_LIGHT, anchor="mm")

    draw.ellipse([c2_cx - disc_r, disc_cy - disc_r, c2_cx + disc_r, disc_cy + disc_r],
                 fill=(7, 10, 19, 255), outline=MINT_ACCENT, width=4)
    for cr in range(44, 23, -2):
        alpha = int(95 * (1 - (cr - 23) / 21))
        draw.ellipse([c2_cx - cr, disc_cy - cr, c2_cx + cr, disc_cy + cr],
                     outline=(251, 191, 36, alpha), width=2)
    draw.ellipse([c2_cx - 24, disc_cy - 24, c2_cx + 24, disc_cy + 24],
                 fill=(0, 0, 0, 255), outline=(251, 191, 36, 255), width=3)

    for ox, oy in star_offsets:
        dist = math.hypot(ox, oy)
        if dist > 28:
            scale_out = 1.0 + (16.0 / dist)
            sx = int(ox * scale_out)
            sy = int(oy * scale_out)
            draw.line([(c2_cx + ox, disc_cy + oy), (c2_cx + sx, disc_cy + sy)],
                      fill=(248, 113, 113, 235), width=3)
            draw_star(draw, c2_cx + sx, disc_cy + sy, r=4, color=(254, 240, 138, 255))
        else:
            draw_star(draw, c2_cx + ox, disc_cy + oy, r=4, color=(255, 255, 255, 255))

    draw.text((c2_cx, disc_cy + disc_r + 58), "Sun present\nOutward shift (δθ)",
              font=font_mini_label, fill=MINT_ACCENT, anchor="mm", align="center", spacing=8)

    draw.line([(c2_x1 + 32, sep_y), (c2_x2 - 32, sep_y)], fill=BORDER_SUBTLE, width=2)

    c2_bullets = [
        ("Target: ", ["Same stars", "surrounding the Sun", "during totality"]),
        ("Timing: ", ["Totality on 21 Sept", "1922 (duration > 5 min)"]),
        ("Cameras: ", ["15-foot and 5-foot", "twin camera pairs"]),
        ("Deflection: ", ["Gravitational shift", "+ instrumental systematics"]),
    ]
    draw_bullets(c2_x1, sep_y + 38, c2_bullets, MINT_ACCENT)

    # ================= VERTICAL DIVIDER BETWEEN 2 & 3 =================
    div_x = (c2_x2 + c3_x1) // 2
    for dy in range(card_top + 24, card_bottom - 24, 20):
        draw.line([(div_x, dy), (div_x, dy + 10)], fill=BORDER_SUBTLE, width=4)

    # ================= CARD 3: CHECK FIELD =================
    draw.rounded_rectangle([c3_x1, card_top, c3_x2, card_bottom], radius=16, fill=CARD_BG, outline=INDIGO_BORDER, width=3)
    c3_cx = (c3_x1 + c3_x2) // 2

    draw.text((c3_cx, card_top + 52), "Auxiliary Check Field", font=font_card_title, fill=TEXT_WHITE, anchor="mm")

    b3 = "Instrumental Control · 21 Sept 1922"
    b3_bb = draw.textbbox((0, 0), b3, font=font_badge)
    b3_w = b3_bb[2] - b3_bb[0] + 40
    draw.rounded_rectangle([c3_cx - b3_w // 2, b1_top, c3_cx + b3_w // 2, b1_top + b1_h],
                           radius=33, fill=INDIGO_DARK, outline=INDIGO_ACCENT, width=2)
    draw.text((c3_cx, b1_top + b1_h / 2), b3, font=font_badge, fill=INDIGO_LIGHT, anchor="mm")

    draw.ellipse([c3_cx - disc_r, disc_cy - disc_r, c3_cx + disc_r, disc_cy + disc_r],
                 fill=(7, 10, 19, 255), outline=INDIGO_ACCENT, width=4)
    check_star_offsets = [(-45, -32), (25, -52), (57, 13), (-20, 45), (-51, 25), (38, -11), (0, -20), (13, 32)]
    for ox, oy in check_star_offsets:
        draw_star(draw, c3_cx + ox, disc_cy + oy, r=4, color=(255, 255, 255, 255))
    draw_star(draw, c3_cx - 20, disc_cy + 45, r=5, color=(199, 210, 254, 255))
    draw_star(draw, c3_cx + 57, disc_cy + 13, r=5, color=(199, 210, 254, 255))

    draw.text((c3_cx, disc_cy + disc_r + 58), "More than 90° from the Sun\n(negligible solar deflection)",
              font=font_mini_label, fill=INDIGO_ACCENT, anchor="mm", align="center", spacing=8)

    draw.line([(c3_x1 + 32, sep_y), (c3_x2 - 32, sep_y)], fill=BORDER_SUBTLE, width=2)

    c3_bullets = [
        ("Target: ", ["Auxiliary check field", "(matched declination)"]),
        ("Position: ", ["Located > 90° away", "from the eclipsed Sun"]),
        ("Plates: ", ["Exposed on the same", "photographic plates"]),
        ("Control: ", ["Tests residual", "instrumental systematics", "& plate-scale errors"]),
    ]
    draw_bullets(c3_x1, sep_y + 38, c3_bullets, INDIGO_ACCENT)

    # ================= 3. BOTTOM COMPARISON BANNERS =================
    banner_top = 1380
    banner_bottom = 1934

    # BANNER 1 (Under Cards 1 & 2): Measures Gravitational Deflection
    b1_x1, b1_x2 = c1_x1, c2_x2
    draw.rounded_rectangle([b1_x1, banner_top, b1_x2, banner_bottom], radius=16, fill=CARD_BG, outline=MINT_BORDER, width=3)
    draw.text((b1_x1 + 40, banner_top + 40),
              "COMPARISON 1: GRAVITATIONAL LIGHT DEFLECTION (EINSTEIN TEST)",
              font=font_banner_title, fill=MINT_ACCENT)

    draw.text((b1_x1 + 40, banner_top + 134), "•", font=font_banner_body_l, fill=TEXT_WHITE)
    draw.text((b1_x1 + 74, banner_top + 134), "Differential displacement:",
              font=font_banner_body_l, fill=TEXT_WHITE)
    draw.text((b1_x1 + 74, banner_top + 194), "[Wallal Eclipse Field] − [Tahiti Reference Field]",
              font=font_banner_body_l, fill=TEXT_WHITE)

    draw.text((b1_x1 + 40, banner_top + 304), "•", font=font_banner_body_l, fill=TEXT_MUTED)
    draw.text((b1_x1 + 74, banner_top + 304), "Measures apparent radial displacement predicted by GR:",
              font=font_banner_body_l, fill=TEXT_MUTED)
    draw.text((b1_x1 + 74, banner_top + 374), "δθ ∝ 1/b, reaching 1.75″ at the solar limb.",
              font=font_banner_body_l_math, fill=MINT_ACCENT)

    # BANNER 2 (Under Card 3): Measures Instrumental Control
    b2_x1, b2_x2 = c3_x1, c3_x2
    draw.rounded_rectangle([b2_x1, banner_top, b2_x2, banner_bottom], radius=16, fill=CARD_BG, outline=INDIGO_BORDER, width=3)
    draw.text((b2_x1 + 32, banner_top + 32),
              "COMPARISON 2:\nINSTRUMENTAL CONTROL",
              font=font_banner_title_r, fill=INDIGO_ACCENT, spacing=8)

    b2_bullets = [
        ("Solar deflection negligible", "at > 90° from the Sun.", True),
        ("Tests systematic distortion", "from lenses, tilt, or optics.", False),
        ("Checks whether shifts arise", "from systematics.", False),
    ]

    cur_by = banner_top + 162
    for l1, l2, is_lead in b2_bullets:
        col = TEXT_WHITE if is_lead else TEXT_MUTED
        draw.text((b2_x1 + 30, cur_by), "•", font=font_banner_body_r, fill=col)
        draw.text((b2_x1 + 60, cur_by), l1, font=font_banner_body_r, fill=col)
        draw.text((b2_x1 + 60, cur_by + 48), l2, font=font_banner_body_r, fill=col)
        cur_by += 132

    # Subtle outer framing border
    draw.rectangle([0, 0, W - 1, H - 1], outline=BORDER_SUBTLE, width=2)

    img.save(output_path, "PNG", optimize=True)
    print(f"Wallal experimental design schematic saved to: {output_path} ({W}x{H} px)")


if __name__ == "__main__":
    create_schematic()
