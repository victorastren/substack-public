#!/usr/bin/env python3
r"""
Generate publication-grade technical schematic:
"Twin 15-Foot Einstein Cameras · Wallal (1922)"

Accompanies the section "The Eclipse of 21 September 1922".
Aesthetic:
- Cosmic dark slate (#0b0f19) matching light_deflection_geometry, deflection_predictions_comparison,
  and wallal_experimental_design at 2400px canvas width with true >=14 pt-equivalent typography.
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SCRIPT_DIR.parent
DEFAULT_OUT = PROJECT_DIR / "images" / "wallal_twin_cameras_schematic.png"
W, H = 2400, 1980

# --- COLOR PALETTE ---
BG_COLOR = (11, 15, 25, 255)
GRID_COLOR = (19, 27, 46, 255)

CARD_BG = (15, 23, 42, 255)
CARD_BORDER = (51, 65, 85, 255)
CARD_HEADER_BG = (3, 105, 161, 255)
CARD_HEADER_BRD = (56, 189, 248, 255)

CYAN_BRIGHT = (56, 189, 248, 255)
CYAN_SOFT = (125, 211, 252, 255)
CYAN_PALE = (186, 230, 253, 255)
CYAN_DEEP = (2, 132, 199, 255)

MINT_BRIGHT = (52, 211, 153, 255)
MINT_SOFT = (110, 231, 183, 255)
MINT_DEEP = (5, 150, 105, 255)

AMBER_BRIGHT = (251, 191, 36, 255)
AMBER_WARM = (245, 158, 11, 255)
AMBER_DEEP = (180, 83, 9, 255)

INDIGO_ACCENT = (129, 140, 248, 255)
INDIGO_SOFT = (199, 210, 254, 255)

TEXT_WHITE = (255, 255, 255, 255)
TEXT_CYAN = (125, 211, 252, 255)
TEXT_YELLOW = (253, 224, 71, 255)
TEXT_SLATE = (203, 213, 225, 255)

TUBE_TOP = (30, 41, 59, 255)
TUBE_SHADED = (15, 23, 42, 255)
PIER_FILL = (30, 41, 59, 255)
PIER_BORDER = (71, 85, 105, 255)
GROUND_LINE = (71, 85, 105, 255)


def get_font(size, bold=False, italic=False):
    if bold:
        paths = [
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
    elif italic:
        paths = [
            "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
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


def draw_arrow(draw, x1, y1, x2, y2, color, width=3, arrow_size=13):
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


def draw_callout_box(draw, x, y, title, subtitle_lines, accent_color, width=740, font_t=None, font_s=None, align_right=False):
    """Draw a spacious callout box supporting multi-line subtitles with guaranteed padding."""
    lines = [subtitle_lines] if isinstance(subtitle_lines, str) else list(subtitle_lines)
    sub_step = 46
    box_h = 78 + len(lines) * sub_step + 18
    box_w = width
    bx = x - box_w if align_right else x
    by = y - box_h // 2

    draw.rounded_rectangle([bx, by, bx + box_w, by + box_h], radius=12, fill=CARD_BG, outline=CARD_BORDER, width=2)
    bar_x = bx + box_w - 8 if align_right else bx
    draw.rounded_rectangle([bar_x, by + 6, bar_x + 8, by + box_h - 6], radius=4, fill=accent_color)
    tx = bx + 26 if not align_right else bx + 20
    draw.text((tx, by + 18), title, font=font_t, fill=TEXT_WHITE)

    if accent_color == CYAN_BRIGHT:
        sub_col = TEXT_CYAN
    elif accent_color == MINT_BRIGHT:
        sub_col = MINT_SOFT
    elif accent_color == INDIGO_ACCENT:
        sub_col = INDIGO_SOFT
    elif accent_color == AMBER_BRIGHT:
        sub_col = TEXT_YELLOW
    else:
        sub_col = TEXT_SLATE

    sub_y = by + 76
    for sl in lines:
        draw.text((tx, sub_y), sl, font=font_s, fill=sub_col)
        sub_y += sub_step

    return bx, by, box_w, box_h


def draw_astronomer_figure(draw, base_x, base_y):
    plat_w, plat_h = 108, 30
    plat_x1 = base_x - 40
    plat_y1 = base_y - plat_h
    draw.rectangle([plat_x1, plat_y1, plat_x1 + plat_w, base_y], fill=(69, 26, 3, 255), outline=AMBER_WARM, width=2)
    draw.line([(plat_x1 + 12, plat_y1 + 15), (plat_x1 + plat_w - 12, plat_y1 + 15)], fill=AMBER_DEEP, width=1)

    feet_y = plat_y1
    head_cy = feet_y - 196
    head_r = 15
    draw.ellipse([base_x - head_r, head_cy - head_r, base_x + head_r, head_cy + head_r], fill=(148, 163, 184, 255))
    draw.line([(base_x - 20, head_cy - 5), (base_x + 25, head_cy - 5)], fill=TEXT_WHITE, width=4)
    draw.rectangle([base_x - 12, head_cy - 18, base_x + 12, head_cy - 5], fill=TEXT_WHITE)

    neck_y = head_cy + 16
    waist_y = feet_y - 90
    draw.polygon([
        (base_x - 17, neck_y), (base_x + 17, neck_y), (base_x + 20, waist_y), (base_x - 17, waist_y)
    ], fill=(71, 85, 105, 255), outline=TEXT_SLATE, width=1)

    knee_y = feet_y - 45
    draw.polygon([
        (base_x - 17, waist_y), (base_x + 20, waist_y), (base_x + 22, knee_y), (base_x - 15, knee_y)
    ], fill=(71, 85, 105, 255), outline=TEXT_SLATE, width=1)

    sh_r = (base_x + 14, neck_y + 10)
    elb_r = (base_x + 40, neck_y + 34)
    hand_r = (base_x + 65, neck_y + 20)
    draw.line([sh_r, elb_r, hand_r], fill=(148, 163, 184, 255), width=9)
    draw.ellipse([hand_r[0] - 5, hand_r[1] - 5, hand_r[0] + 5, hand_r[1] + 5], fill=TEXT_WHITE)

    sh_l = (base_x - 14, neck_y + 10)
    elb_l = (base_x - 20, neck_y + 36)
    hand_l = (base_x - 14, waist_y - 5)
    draw.line([sh_l, elb_l, hand_l], fill=(100, 116, 139, 255), width=8)

    draw.line([(base_x - 7, knee_y), (base_x - 9, feet_y)], fill=(100, 116, 139, 255), width=10)
    draw.line([(base_x + 11, knee_y), (base_x + 13, feet_y)], fill=(100, 116, 139, 255), width=10)

    draw.rectangle([base_x - 17, feet_y - 7, base_x - 2, feet_y], fill=(51, 65, 85, 255))
    draw.rectangle([base_x + 6, feet_y - 7, base_x + 23, feet_y], fill=(51, 65, 85, 255))


def create_schematic(output_path=None):
    if output_path is None:
        output_path = DEFAULT_OUT
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    img = Image.new('RGBA', (W, H), BG_COLOR)
    draw = ImageDraw.Draw(img)

    # 1. Subtle Cosmic Background Stars (Masked away from all UI cards and text)
    np.random.seed(1922)
    num_stars = 360
    star_x = np.random.uniform(20, W - 20, num_stars)
    star_y = np.random.uniform(20, H - 20, num_stars)
    star_r = np.random.uniform(1.0, 2.8, num_stars)
    star_a = np.random.uniform(35, 110, num_stars)

    def in_mask(px, py):
        if 20 <= px <= W - 20 and 15 <= py <= 198:      # Header
            return True
        if py >= 1515:                                    # Bottom takeaways
            return True
        if 20 <= px <= 890 and 205 <= py <= 820:          # Specs Card
            return True
        if 900 <= px <= 1650 and 205 <= py <= 430:        # Objectives Callout
            return True
        if 20 <= px <= 780 and 830 <= py <= 1300:         # Left Callouts
            return True
        if 40 <= px <= 720 and 1360 <= py <= 1480:        # Scale figure label
            return True
        if 1600 <= px <= W - 20 and 660 <= py <= 1220:    # Right Callouts
            return True
        if 1700 <= px <= W - 20 and 200 <= py <= 350:     # Starlight text
            return True
        if 1000 <= px <= 1400 and 1210 <= py <= 1480:     # Clock drive / sidereal
            return True
        return False

    for i in range(num_stars):
        if in_mask(star_x[i], star_y[i]):
            continue
        col = (255, 255, 255, int(star_a[i]))
        r = star_r[i]
        draw.ellipse([star_x[i] - r, star_y[i] - r, star_x[i] + r, star_y[i] + r], fill=col)

    # 2. Subtle Blueprint Grid
    for gx in range(0, W, 48):
        draw.line([(gx, 0), (gx, H)], fill=GRID_COLOR, width=1)
    for gy in range(0, H, 48):
        draw.line([(0, gy), (W, gy)], fill=GRID_COLOR, width=1)

    # TRUE >=14 pt-equivalent typography at 2400px width (14 pt @ 200 dpi = 38.9 px)
    font_main_title = get_font(60, bold=True)
    font_main_sub = get_font(49, bold=False)
    font_card_title = get_font(37, bold=True)
    font_card_bold = get_font(36, bold=True)
    font_card_body = get_font(36, bold=False)
    font_callout_t = get_font(40, bold=True)
    font_callout_s = get_font(37, bold=False)
    font_dim = get_font(38, bold=True)
    font_label_bold = get_font(40, bold=True)
    font_scale_label = get_font(39, bold=True)
    font_track = get_font(38, bold=True)
    font_mini = get_font(38, bold=True)
    font_tk_title = get_font(38, bold=True)
    font_tk_body = get_font(39, bold=False)

    # Top Title Header Banner
    head_box_x = 30
    head_box_y = 24
    head_box_w = W - 60
    head_box_h = 166
    draw.rounded_rectangle([head_box_x, head_box_y, head_box_x + head_box_w, head_box_y + head_box_h],
                           radius=12, fill=CARD_BG, outline=CARD_BORDER, width=2)
    draw.text((head_box_x + 32, head_box_y + 18),
              "TWIN 15-FOOT EINSTEIN CAMERAS · WALLAL (1922)",
              font=font_main_title, fill=TEXT_WHITE)
    draw.text((head_box_x + 32, head_box_y + 94),
              "Technical reconstruction of the Lick Observatory cameras used for the light-deflection measurements",
              font=font_main_sub, fill=CYAN_SOFT)

    ground_y = 1468
    draw.line([(30, ground_y), (W - 30, ground_y)], fill=GROUND_LINE, width=3)
    for sx_g in range(44, W - 44, 28):
        draw.line([(sx_g, ground_y + 4), (sx_g - 14, ground_y + 26)], fill=GRID_COLOR, width=2)

    # Concrete Piers (shifted down cleanly so entire drawing + rays sit well below header)
    p1_x1, p1_x2 = 850, 996
    p1_y1, p1_y2 = 1178, ground_y
    draw.rectangle([p1_x1, p1_y1, p1_x2, p1_y2], fill=PIER_FILL, outline=PIER_BORDER, width=2)
    draw.line([(p1_x1 + 7, p1_y1), (p1_x1 + 7, p1_y2)], fill=CYAN_BRIGHT, width=3)

    p2_x1, p2_x2 = 1396, 1542
    p2_y1, p2_y2 = 988, ground_y
    draw.rectangle([p2_x1, p2_y1, p2_x2, p2_y2], fill=PIER_FILL, outline=PIER_BORDER, width=2)
    draw.line([(p2_x1 + 7, p2_y1), (p2_x1 + 7, p2_y2)], fill=CYAN_BRIGHT, width=3)

    # Polar Axis Bearings
    b1_pt = (p1_x1 + 73, p1_y1)   # (923, 1178)
    b2_pt = (p2_x1 + 73, p2_y1)   # (1469, 988)

    draw.line([(b1_pt[0] - 88, b1_pt[1] + 34), (b2_pt[0] + 88, b2_pt[1] - 34)], fill=TEXT_SLATE, width=22)
    draw.line([(b1_pt[0] - 88, b1_pt[1] + 34), (b2_pt[0] + 88, b2_pt[1] - 34)], fill=CYAN_DEEP, width=12)

    draw.rounded_rectangle([b1_pt[0] - 36, b1_pt[1] - 20, b1_pt[0] + 36, b1_pt[1] + 20],
                           radius=5, fill=CARD_BG, outline=CYAN_BRIGHT, width=3)
    draw.rounded_rectangle([b2_pt[0] - 36, b2_pt[1] - 20, b2_pt[0] + 36, b2_pt[1] + 20],
                           radius=5, fill=CARD_BG, outline=CYAN_BRIGHT, width=3)

    # Clock Drive Box between piers with large crisp label
    cd_x1, cd_y1 = 1045, ground_y - 186
    cd_x2, cd_y2 = 1125, ground_y - 62
    draw.rectangle([cd_x1, cd_y1, cd_x2, cd_y2], fill=CARD_BG, outline=CYAN_BRIGHT, width=3)
    draw.line([(cd_x1 + 40, cd_y1 + 18), (cd_x1 + 40, cd_y2 - 22)], fill=TEXT_SLATE, width=3)
    draw.rectangle([cd_x1 + 29, cd_y2 - 52, cd_x1 + 51, cd_y2 - 22], fill=AMBER_WARM, outline=TEXT_WHITE, width=2)
    draw.text((1118, cd_y2 + 28), "Clock Drive", font=font_mini, fill=TEXT_WHITE, anchor="mm")

    # Worm shaft from clock drive to polar axis
    draw.line([(cd_x1 + 40, cd_y1), (b1_pt[0] + 86, b1_pt[1] + 10)], fill=CYAN_BRIGHT, width=3)

    # Camera geometry
    cradle_cx = (b1_pt[0] + b2_pt[0]) / 2 + 10  # 1206
    cradle_cy = (b1_pt[1] + b2_pt[1]) / 2 - 18  # 1065

    tube_angle = math.radians(33.5)
    cos_t = math.cos(tube_angle)
    sin_t = math.sin(tube_angle)
    norm_x = -sin_t
    norm_y = -cos_t
    depth_x = 32
    depth_y = -20

    def pt(dist, sky_offset=0, depth_idx=0):
        bx = cradle_cx + dist * cos_t + sky_offset * norm_x + depth_idx * depth_x
        by = cradle_cy - dist * sin_t + sky_offset * norm_y + depth_idx * depth_y
        return bx, by

    breech_dist = -335
    obj_dist = 735
    tube_h = 48
    cam_gap = 20

    # Camera 2 (Background)
    c2_sky_base = cam_gap / 2 + 12
    c2_b_bl = pt(breech_dist, c2_sky_base, depth_idx=1)
    c2_b_tl = pt(breech_dist, c2_sky_base + tube_h, depth_idx=1)
    c2_o_bl = pt(obj_dist, c2_sky_base, depth_idx=1)
    c2_o_tl = pt(obj_dist, c2_sky_base + tube_h, depth_idx=1)

    draw.polygon([c2_b_bl, c2_b_tl, c2_o_tl, c2_o_bl], fill=TUBE_TOP, outline=CYAN_DEEP, width=2)

    c2_obj_c = pt(obj_dist + 28, c2_sky_base + tube_h / 2, depth_idx=1)
    draw.polygon([
        c2_o_bl, c2_o_tl,
        pt(obj_dist + 26, c2_sky_base + tube_h + 5, depth_idx=1),
        pt(obj_dist + 26, c2_sky_base - 5, depth_idx=1)
    ], fill=CYAN_DEEP, outline=CYAN_BRIGHT, width=2)
    draw.ellipse([c2_obj_c[0] - 13, c2_obj_c[1] - 9, c2_obj_c[0] + 13, c2_obj_c[1] + 9], fill=CYAN_PALE, outline=CYAN_BRIGHT, width=2)

    draw.polygon([
        c2_b_bl, c2_b_tl,
        pt(breech_dist - 38, c2_sky_base + tube_h + 14, depth_idx=1),
        pt(breech_dist - 38, c2_sky_base - 14, depth_idx=1)
    ], fill=(30, 41, 59, 255), outline=CYAN_BRIGHT, width=2)

    # Guiding Telescope
    g_sky = 0
    g_r = 14
    g_breech = breech_dist - 72
    g_obj = obj_dist + 38

    g_bl = pt(g_breech, g_sky - g_r, depth_idx=0.5)
    g_tl = pt(g_breech, g_sky + g_r, depth_idx=0.5)
    g_tr = pt(g_obj, g_sky + g_r, depth_idx=0.5)
    g_br = pt(g_obj, g_sky - g_r, depth_idx=0.5)

    draw.polygon([g_bl, g_tl, g_tr, g_br], fill=(120, 53, 15, 255), outline=AMBER_WARM, width=2)

    for r_d in [-155, 65, 285, 510]:
        r_p = pt(r_d, g_sky, depth_idx=0.5)
        draw.ellipse([r_p[0] - 18, r_p[1] - 18, r_p[0] + 18, r_p[1] + 18], fill=None, outline=AMBER_BRIGHT, width=3)

    g_front = pt(g_obj + 16, g_sky, depth_idx=0.5)
    draw.rounded_rectangle([g_front[0] - 17, g_front[1] - 11, g_front[0] + 17, g_front[1] + 11], radius=3, fill=AMBER_WARM, outline=TEXT_WHITE, width=2)
    draw.ellipse([g_front[0] - 11, g_front[1] - 7, g_front[0] + 11, g_front[1] + 7], fill=CYAN_PALE, outline=CYAN_BRIGHT, width=2)

    g_eye = pt(g_breech - 25, g_sky, depth_idx=0.5)
    draw.rectangle([g_eye[0] - 18, g_eye[1] - 13, g_eye[0] + 18, g_eye[1] + 13], fill=AMBER_WARM, outline=TEXT_WHITE, width=2)
    draw.rectangle([g_eye[0] - 33, g_eye[1] - 7, g_eye[0] - 18, g_eye[1] + 7], fill=(51, 65, 85, 255), outline=TEXT_WHITE, width=2)
    draw.line([(g_eye[0] - 5, g_eye[1] + 13), (g_eye[0] - 5, g_eye[1] + 34)], fill=AMBER_BRIGHT, width=3)
    draw.ellipse([g_eye[0] - 11, g_eye[1] + 30, g_eye[0] + 2, g_eye[1] + 43], fill=AMBER_WARM, outline=TEXT_WHITE, width=2)

    # Camera 1 (Foreground)
    c1_sky_base = -cam_gap / 2 - tube_h - 12
    c1_b_bl = pt(breech_dist, c1_sky_base, depth_idx=0)
    c1_b_tl = pt(breech_dist, c1_sky_base + tube_h, depth_idx=0)
    c1_o_bl = pt(obj_dist, c1_sky_base, depth_idx=0)
    c1_o_tl = pt(obj_dist, c1_sky_base + tube_h, depth_idx=0)

    draw.polygon([c1_b_bl, c1_b_tl, c1_o_tl, c1_o_bl], fill=TUBE_SHADED, outline=CYAN_BRIGHT, width=3)
    draw.line([c1_b_tl, c1_o_tl], fill=CYAN_BRIGHT, width=3)

    bands = [-200, -66, 66, 200, 333, 466, 600]
    for b_idx in range(len(bands) - 1):
        bd1, bd2 = bands[b_idx], bands[b_idx + 1]
        draw.line([pt(bd1, c1_sky_base, 0), pt(bd2, c1_sky_base + tube_h, 0)], fill=CYAN_DEEP, width=2)
        draw.line([pt(bd1, c1_sky_base + tube_h, 0), pt(bd2, c1_sky_base, 0)], fill=CYAN_DEEP, width=2)

    for band_d in bands:
        draw.line([pt(band_d, c1_sky_base - 2, 0), pt(band_d, c1_sky_base + tube_h + 2, 0)], fill=CYAN_BRIGHT, width=3)

    c1_obj_c = pt(obj_dist + 28, c1_sky_base + tube_h / 2, depth_idx=0)
    draw.polygon([
        c1_o_bl, c1_o_tl,
        pt(obj_dist + 26, c1_sky_base + tube_h + 5, depth_idx=0),
        pt(obj_dist + 26, c1_sky_base - 5, depth_idx=0)
    ], fill=CYAN_DEEP, outline=CYAN_BRIGHT, width=3)
    draw.ellipse([c1_obj_c[0] - 15, c1_obj_c[1] - 10, c1_obj_c[0] + 15, c1_obj_c[1] + 10], fill=CYAN_PALE, outline=CYAN_BRIGHT, width=2)

    c1_pl_bl = pt(breech_dist - 38, c1_sky_base - 15, depth_idx=0)
    c1_pl_tl = pt(breech_dist - 38, c1_sky_base + tube_h + 15, depth_idx=0)
    draw.polygon([c1_b_bl, c1_b_tl, c1_pl_tl, c1_pl_bl], fill=(30, 41, 59, 255), outline=CYAN_BRIGHT, width=3)
    draw.line([pt(breech_dist - 20, c1_sky_base - 11, 0), pt(breech_dist - 20, c1_sky_base + tube_h + 11, 0)], fill=CYAN_PALE, width=3)

    # Cradle crossheads
    crd_p1 = pt(-180, c1_sky_base - 14, depth_idx=0)
    crd_p2 = pt(-180, c2_sky_base + tube_h + 14, depth_idx=1)
    crd_p3 = pt(245, c2_sky_base + tube_h + 14, depth_idx=1)
    crd_p4 = pt(245, c1_sky_base - 14, depth_idx=0)
    draw.line([crd_p1, crd_p2], fill=CYAN_BRIGHT, width=7)
    draw.line([crd_p4, crd_p3], fill=CYAN_BRIGHT, width=7)
    draw.rectangle([cradle_cx - 40, cradle_cy - 26, cradle_cx + 40, cradle_cy + 26], fill=CARD_BG, outline=CYAN_BRIGHT, width=3)

    # 4. INCOMING STARLIGHT BEAM (Completely below header banner!)
    ray_len = 340
    r1_start = (c1_obj_c[0] + ray_len * cos_t, c1_obj_c[1] - ray_len * sin_t)
    r2_start = (c2_obj_c[0] + ray_len * cos_t, c2_obj_c[1] - ray_len * sin_t)

    beam_mask = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d_beam = ImageDraw.Draw(beam_mask)
    d_beam.polygon([
        (r1_start[0], r1_start[1]),
        (r2_start[0] + 22, r2_start[1] - 12),
        (c2_obj_c[0] + 18 * cos_t, c2_obj_c[1] - 18 * sin_t),
        (c1_obj_c[0] + 18 * cos_t, c1_obj_c[1] - 18 * sin_t),
    ], fill=(251, 191, 36, 28))
    img.alpha_composite(beam_mask)

    draw_arrow(draw, r1_start[0], r1_start[1], c1_obj_c[0] + 16 * cos_t, c1_obj_c[1] - 16 * sin_t, AMBER_BRIGHT, width=4, arrow_size=16)
    draw_arrow(draw, r2_start[0], r2_start[1], c2_obj_c[0] + 16 * cos_t, c2_obj_c[1] - 16 * sin_t, TEXT_YELLOW, width=4, arrow_size=16)

    draw.text((2025, 290), "Starlight from\neclipse field", font=font_label_bold, fill=TEXT_YELLOW, align="center", anchor="mm", spacing=8)

    # 5. Dimension Line
    dim_sky = c2_sky_base + tube_h + 76
    d_p1 = pt(breech_dist, dim_sky, depth_idx=1)
    d_p2 = pt(obj_dist, dim_sky, depth_idx=1)

    draw.line([pt(breech_dist, c2_sky_base + tube_h + 8, 1), (d_p1[0] + 8 * norm_x, d_p1[1] + 8 * norm_y)], fill=CARD_BORDER, width=2)
    draw.line([pt(obj_dist, c2_sky_base + tube_h + 8, 1), (d_p2[0] + 8 * norm_x, d_p2[1] + 8 * norm_y)], fill=CARD_BORDER, width=2)

    dim_mx = (d_p1[0] + d_p2[0]) / 2
    dim_my = (d_p1[1] + d_p2[1]) / 2
    dim_str = "15 ft (4.57 m) Focal Length"
    dbb = draw.textbbox((0, 0), dim_str, font=font_dim)
    db_w = dbb[2] - dbb[0] + 48
    db_h = 64

    draw.line([(d_p1[0], d_p1[1]), (d_p2[0], d_p2[1])], fill=CYAN_BRIGHT, width=3)
    draw_arrow(draw, d_p1[0] + 36 * cos_t, d_p1[1] - 36 * sin_t, d_p1[0], d_p1[1], CYAN_BRIGHT, width=3, arrow_size=13)
    draw_arrow(draw, d_p2[0] - 36 * cos_t, d_p2[1] + 36 * sin_t, d_p2[0], d_p2[1], CYAN_BRIGHT, width=3, arrow_size=13)

    draw.rounded_rectangle([dim_mx - db_w / 2, dim_my - db_h / 2, dim_mx + db_w / 2, dim_my + db_h / 2],
                           radius=9, fill=CARD_BG, outline=CYAN_BRIGHT, width=2)
    draw.text((dim_mx, dim_my), dim_str, font=font_dim, fill=TEXT_WHITE, anchor="mm")

    # 6. Astronomer Figure
    h_x = 768
    h_y = ground_y
    draw_astronomer_figure(draw, h_x, h_y)
    draw.text((668, 1412), "Scale figure (~1.8 m / 6 ft)", font=font_scale_label, fill=TEXT_WHITE, anchor="rm")

    # 7. Tracking Motion Curved Arrow (cleanly between clock drive and right pier)
    tr_cx, tr_cy = 1272, 1218
    draw.arc([tr_cx - 42, tr_cy - 42, tr_cx + 42, tr_cy + 42], start=40, end=190, fill=CYAN_BRIGHT, width=4)
    draw_arrow(draw, tr_cx - 40, tr_cy + 9, tr_cx - 37, tr_cy + 24, CYAN_BRIGHT, width=3, arrow_size=10)
    draw.text((tr_cx, tr_cy + 98), "Sidereal\ntracking", font=font_track, fill=TEXT_WHITE, anchor="mm", align="center", spacing=6)

    # 8. CALLOUT BOXES

    # --- TOP-CENTER: Objectives Callout ---
    c_obj_x, c_obj_y = 925, 344
    draw_callout_box(draw, c_obj_x, c_obj_y, "Twin 5-inch (12.7 cm) Objectives",
                     ["Hastings–Brashear quadruplet lenses", "Photographic objectives (f/36)"],
                     CYAN_BRIGHT, width=740, font_t=font_callout_t, font_s=font_callout_s)
    tgt_obj = (c2_obj_c[0] - 24, c2_obj_c[1] + 20)
    draw_arrow(draw, c_obj_x + 740, c_obj_y + 20, tgt_obj[0], tgt_obj[1], TEXT_WHITE, width=3, arrow_size=14)

    # --- RIGHT SIDE (2 bold, ultra-readable callouts) ---
    c_guide_x, c_guide_y = 1680, 825
    draw_callout_box(draw, c_guide_x, c_guide_y, "Attached Guiding Telescope",
                     ["Visual refractor with cross wire", "Mounted rigidly between girders"],
                     MINT_BRIGHT, width=690, font_t=font_callout_t, font_s=font_callout_s)
    g_tgt = pt(450, g_sky, depth_idx=0.5)
    draw.line([(c_guide_x, c_guide_y), (g_tgt[0] + 10, g_tgt[1])], fill=MINT_BRIGHT, width=3)
    draw.ellipse([g_tgt[0] + 6, g_tgt[1] - 4, g_tgt[0] + 14, g_tgt[1] + 4], fill=MINT_BRIGHT)

    c_mnt_x, c_mnt_y = 1640, 1135
    draw_callout_box(draw, c_mnt_x, c_mnt_y, "Redesigned Polar Mounting",
                     ["Rigid timber cradle on piers", "Driven by clock-controlled drive"],
                     INDIGO_ACCENT, width=730, font_t=font_callout_t, font_s=font_callout_s)
    mnt_tgt = (b2_pt[0] + 24, b2_pt[1] + 10)
    draw.line([(c_mnt_x, c_mnt_y), (mnt_tgt[0], mnt_tgt[1])], fill=INDIGO_ACCENT, width=3)
    draw.ellipse([mnt_tgt[0] - 4, mnt_tgt[1] - 4, mnt_tgt[0] + 4, mnt_tgt[1] + 4], fill=INDIGO_ACCENT)

    # --- LEFT SIDE (2 bold, ultra-readable callouts below Specifications Card) ---
    c_pl_x, c_pl_y = 30, 960
    draw_callout_box(draw, c_pl_x, c_pl_y, "17 × 17 in Photographic Plates",
                     ["Glass photographic plates", "≈ 5° field (scale ≈ 45″/mm)"],
                     CYAN_BRIGHT, width=710, font_t=font_callout_t, font_s=font_callout_s)
    pl_tgt = (c2_b_tl[0] - 28, c2_b_tl[1] + 16)
    draw_arrow(draw, c_pl_x + 710, c_pl_y, pl_tgt[0], pl_tgt[1], TEXT_WHITE, width=3, arrow_size=14)

    c_ret_x, c_ret_y = 30, 1185
    draw_callout_box(draw, c_ret_x, c_ret_y, "Guiding Eyepiece & Cross Wire",
                     ["Trumpler held star on cross wire", "Corrected drift during exposures"],
                     MINT_BRIGHT, width=710, font_t=font_callout_t, font_s=font_callout_s)
    obs_tgt = (g_eye[0] - 10, g_eye[1] + 14)
    lead_ret_corner_x = 815
    draw.line([(c_ret_x + 710, c_ret_y), (lead_ret_corner_x, c_ret_y)], fill=MINT_BRIGHT, width=3)
    draw.line([(lead_ret_corner_x, c_ret_y), (obs_tgt[0], obs_tgt[1])], fill=MINT_BRIGHT, width=3)
    draw.ellipse([obs_tgt[0] - 4, obs_tgt[1] - 4, obs_tgt[0] + 4, obs_tgt[1] + 4], fill=MINT_BRIGHT)

    # --- Inset Technical Specifications Card (Top Left) ---
    sp_x1, sp_y1 = 30, 214
    sp_w, sp_h = 845, 594
    draw.rounded_rectangle([sp_x1, sp_y1, sp_x1 + sp_w, sp_y1 + sp_h], radius=12, fill=CARD_BG, outline=CYAN_DEEP, width=2)
    draw.rounded_rectangle([sp_x1, sp_y1, sp_x1 + sp_w, sp_y1 + 74], radius=12, fill=CARD_HEADER_BG, outline=CARD_HEADER_BRD, width=2)
    draw.text((sp_x1 + 26, sp_y1 + 37), "OPTICAL & MECHANICAL SPECIFICATIONS", font=font_card_title, fill=TEXT_WHITE, anchor="lm")

    specs = [
        ("Aperture:", "5.0 in (12.7 cm)"),
        ("Focal Length:", "15 feet (4.57 m), f/36"),
        ("Plate Size:", "17 × 17 in (43 × 43 cm) glass"),
        ("Field of View:", "≈ 5° field (scale ≈ 45″/mm)"),
        ("Configuration:", "Two parallel cameras"),
        ("Guiding Scope:", "Visual refractor w/ cross wire"),
        ("Mounting:", "Rigid polar mounting"),
        ("Drive System:", "Clock-controlled drive"),
    ]

    sy = sp_y1 + 104
    for lbl, val in specs:
        draw.text((sp_x1 + 26, sy), lbl, font=font_card_bold, fill=CYAN_SOFT)
        draw.text((sp_x1 + 312, sy), val, font=font_card_body, fill=CYAN_PALE)
        sy += 60

    # --- Bottom Summary Strip (3 Extra-Readable Takeaway Cards) ---
    b_y1 = 1538
    b_y2 = 1948
    col_w = (W - 60 - 48) // 3  # 764 px each

    takeaways = [
        {
            "num": "1",
            "title": "PHYSICAL SCALE (15 FT)",
            "lines": [
                "A 15-ft focal length gave a plate",
                "scale of ≈45″/mm. A 1.75″ limb",
                "deflection corresponded to",
                "≈39 μm on the plate.",
            ],
            "accent": CYAN_BRIGHT,
            "badge_col": CYAN_BRIGHT,
            "hdr_fill": (3, 105, 161, 255),
        },
        {
            "num": "2",
            "title": "TWIN CAMERA PAIR",
            "lines": [
                "Two parallel cameras recorded",
                "the same field simultaneously,",
                "producing independent plates",
                "at the same image scale.",
            ],
            "accent": CYAN_DEEP,
            "badge_col": CYAN_SOFT,
            "hdr_fill": (2, 132, 199, 255),
        },
        {
            "num": "3",
            "title": "REAL-TIME GUIDING",
            "lines": [
                "Trumpler kept a guide star on",
                "the cross wire, correcting small",
                "clock-drive errors during each",
                "exposure.",
            ],
            "accent": MINT_BRIGHT,
            "badge_col": MINT_BRIGHT,
            "hdr_fill": MINT_DEEP,
        },
    ]

    for idx, item in enumerate(takeaways):
        tx1 = 30 + idx * (col_w + 24)
        tx2 = tx1 + col_w
        draw.rounded_rectangle([tx1, b_y1, tx2, b_y2], radius=12, fill=CARD_BG, outline=item["accent"], width=3)
        draw.rounded_rectangle([tx1, b_y1, tx2, b_y1 + 76], radius=12, fill=item["hdr_fill"], outline=item["accent"], width=2)

        draw.ellipse([tx1 + 18, b_y1 + 15, tx1 + 64, b_y1 + 61], fill=CARD_BG, outline=item["badge_col"], width=2)
        draw.text((tx1 + 41, b_y1 + 38), item["num"], font=font_tk_title, fill=item["badge_col"], anchor="mm")
        draw.text((tx1 + 80, b_y1 + 38), item["title"], font=font_tk_title, fill=TEXT_WHITE, anchor="lm")

        dy = b_y1 + 112
        for dl in item["lines"]:
            draw.text((tx1 + 28, dy), dl, font=font_tk_body, fill=TEXT_SLATE)
            dy += 68

    draw.rectangle([0, 0, W - 1, H - 1], outline=CARD_BORDER, width=2)

    img.save(output_path, "PNG", optimize=True)
    print(f"Twin cameras schematic saved to: {output_path} ({W}x{H} px)")


if __name__ == "__main__":
    create_schematic()
