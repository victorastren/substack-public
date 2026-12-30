#!/usr/bin/env python3
r"""
Generate publication-quality editorial timeline:
"From Newton to Poincaré: A Timeline of Analytical Mechanics"

Features:
- Title styled in an editorial rounded badge box (fill #f8fafc, border #cbd5e1).
- Generous gap between title badge and top milestone names (~55px).
- Staggered horizontal layout (Euler, Lagrange, Jacobi above; Newton, d’Alembert, Hamilton, Poincaré below).
- Large, high-contrast typography:
  * Surname (36pt bold Navy #0f172a)
  * Year (23pt bold pill)
  * Work / Reference line (25pt prominent slate #334155; italic for works, upright for topics)
  * Concept line (24pt bold Navy #0f172a)
  * Jacobi date: 1837 (Hamilton–Jacobi equation formulation)
- Canvas: 1720 x 720 px with balanced vertical rhythm.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OUT = SCRIPT_DIR.parent / "images" / "mechanics_conceptual_timeline.png"

# Color Palette (High-contrast editorial)
BG_COLOR = (255, 255, 255, 255)
NAVY = (15, 23, 42, 255)            # #0f172a (primary names & concepts)
DARK_SLATE = (30, 41, 59, 255)      # #1e293b
PROMINENT_SLATE = (51, 65, 85, 255) # #334155 (high-contrast work/topic line)
SPINE_COLOR = (203, 213, 225, 255)  # #cbd5e1 (rail)
TITLE_BG = (248, 250, 252, 255)     # #f8fafc (editorial title badge background)
TITLE_BORDER = (203, 213, 225, 255) # #cbd5e1 (editorial title badge border)

MILESTONES = [
    {
        "id": "Newton",
        "position": "below",
        "name": "Newton",
        "year": "1687",
        "work": "Principia",
        "work_italic": True,
        "concept": ["Forces & Gravitation"],
        "accent": (30, 64, 175),     # Deep Royal Blue (#1e40af)
        "light": (239, 246, 255),
    },
    {
        "id": "Euler",
        "position": "above",
        "name": "Euler",
        "year": "1736",
        "work": "Mechanica",
        "work_italic": True,
        "concept": ["Differential Equations"],
        "accent": (3, 105, 161),     # Deep Sky Blue (#0369a1)
        "light": (240, 249, 255),
    },
    {
        "id": "dAlembert",
        "position": "below",
        "name": "d’Alembert",
        "year": "1743",
        "work": "Traité de dynamique",
        "work_italic": True,
        "concept": ["Constraints & Virtual Work"],
        "accent": (29, 78, 216),     # Deep Cobalt (#1d4ed8)
        "light": (239, 246, 255),
    },
    {
        "id": "Lagrange",
        "position": "above",
        "name": "Lagrange",
        "year": "1788",
        "work": "Mécanique analytique",
        "work_italic": True,
        "concept": ["Generalized Coordinates"],
        "accent": (67, 56, 202),     # Deep Indigo (#4338ca)
        "light": (238, 242, 255),
    },
    {
        "id": "Hamilton",
        "position": "below",
        "name": "Hamilton",
        "year": "1834",
        "work": "General Method in Dynamics",
        "work_italic": True,
        "concept": ["Phase Space & Momenta"],
        "accent": (109, 40, 217),    # Deep Purple (#6d28d9)
        "light": (245, 243, 255),
    },
    {
        "id": "Jacobi",
        "position": "above",
        "name": "Jacobi",
        "year": "1837",
        "work": "Hamilton–Jacobi theory",
        "work_italic": False,
        "concept": ["Canonical Transformations"],
        "accent": (126, 34, 206),    # Deep Violet (#7e22ce)
        "light": (250, 245, 255),
    },
    {
        "id": "Poincare",
        "position": "below",
        "name": "Poincaré",
        "year": "1890",
        "work": "Three-body problem",
        "work_italic": False,
        "concept": ["Stability &", "Phase-Space Geometry"],
        "accent": (190, 18, 60),     # Deep Rose/Crimson (#be123c)
        "light": (255, 241, 242),
    },
]

def get_font(size, bold=False, italic=False):
    """Load robust system fonts."""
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

def create_timeline(output_path=None):
    if output_path is None:
        output_path = DEFAULT_OUT
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Canvas dimensions: keep 1720 px width so enlarged typography appears much larger on Substack
    W, H = 1720, 820
    img = Image.new('RGBA', (W, H), BG_COLOR)
    draw = ImageDraw.Draw(img)

    # Significantly enlarged, high-legibility typography
    font_title = get_font(44, bold=True)
    font_name = get_font(48, bold=True)
    font_year = get_font(31, bold=True)
    font_work_italic = get_font(31, italic=True)
    font_work_roman = get_font(31, bold=False)
    font_concept = get_font(29, bold=True)

    # 1. Title in Editorial Badge Box (#f8fafc with #cbd5e1 border)
    title_text = "From Newton to Poincaré: A Timeline of Analytical Mechanics"
    title_bbox = draw.textbbox((0, 0), title_text, font=font_title)
    tw = title_bbox[2] - title_bbox[0]
    th = title_bbox[3] - title_bbox[1]

    pad_x = 34
    pad_y = 14
    bw = tw + 2 * pad_x
    bh = th + 2 * pad_y
    bx = (W - bw) // 2
    by = 28

    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=12, fill=TITLE_BG, outline=TITLE_BORDER, width=3)
    draw.text((bx + pad_x, by + pad_y - title_bbox[1]), title_text, font=font_title, fill=NAVY)

    # 2. Timeline Axis Geometry (generous padding between same-side milestones)
    spine_y = 468
    start_x = 185
    end_x = 1525
    step_x = (end_x - start_x) / 6  # ~223.3 px (446.7 px between same-side neighbors)

    # Draw continuous horizontal rail
    draw.line([(start_x - 75, spine_y), (end_x + 70, spine_y)], fill=SPINE_COLOR, width=6)

    # Terminal arrow pointing right
    draw.polygon([
        (end_x + 98, spine_y),
        (end_x + 68, spine_y - 12),
        (end_x + 68, spine_y + 12)
    ], fill=(100, 116, 139, 255))

    # Render each milestone
    for i, m in enumerate(MILESTONES):
        cx = start_x + i * step_x
        accent = m["accent"]
        is_above = (m["position"] == "above")

        # Spine Node (Circle with colored core)
        draw.ellipse([cx - 16, spine_y - 16, cx + 16, spine_y + 16], fill=(255, 255, 255, 255), outline=accent + (255,), width=5)
        draw.ellipse([cx - 7, spine_y - 7, cx + 7, spine_y + 7], fill=accent + (255,))

        font_ref = font_work_italic if m["work_italic"] else font_work_roman

        if is_above:
            # UPPER MILESTONE (Euler, Lagrange, Jacobi)
            cur_y = 148

            # Surname
            n_bbox = draw.textbbox((0, 0), m["name"], font=font_name)
            n_w = n_bbox[2] - n_bbox[0]
            draw.text((cx - n_w / 2, cur_y - n_bbox[1]), m["name"], font=font_name, fill=NAVY)
            cur_y += 58

            # Year badge pill
            y_bbox = draw.textbbox((0, 0), m["year"], font=font_year)
            y_w = y_bbox[2] - y_bbox[0] + 34
            y_h = 44
            y_left = cx - y_w / 2
            draw.rounded_rectangle([y_left, cur_y, y_left + y_w, cur_y + y_h], radius=22,
                                   fill=m["light"] + (255,), outline=accent + (230,), width=3)
            draw.text((cx, cur_y + y_h / 2), m["year"], font=font_year, fill=accent + (255,), anchor="mm")
            cur_y += 58

            # Work title / Topic line
            w_bbox = draw.textbbox((0, 0), m["work"], font=font_ref)
            w_w = w_bbox[2] - w_bbox[0]
            draw.text((cx - w_w / 2, cur_y - w_bbox[1]), m["work"], font=font_ref, fill=PROMINENT_SLATE)
            cur_y += 44

            # Concept lines
            for c_line in m["concept"]:
                c_bbox = draw.textbbox((0, 0), c_line, font=font_concept)
                c_w = c_bbox[2] - c_bbox[0]
                draw.text((cx - c_w / 2, cur_y - c_bbox[1]), c_line, font=font_concept, fill=NAVY)
                cur_y += 38

            # Vertical stem line from bottom of text cluster down to spine node
            stem_top = cur_y + 18
            draw.line([(cx, stem_top), (cx, spine_y - 16)], fill=accent + (255,), width=4)
            draw.ellipse([cx - 6, stem_top - 6, cx + 6, stem_top + 6], fill=accent + (255,))

        else:
            # LOWER MILESTONE (Newton, d'Alembert, Hamilton, Poincaré)
            stem_bot = spine_y + 62
            draw.line([(cx, spine_y + 16), (cx, stem_bot)], fill=accent + (255,), width=4)
            draw.ellipse([cx - 6, stem_bot - 6, cx + 6, stem_bot + 6], fill=accent + (255,))

            cur_y = stem_bot + 22

            # Surname
            n_bbox = draw.textbbox((0, 0), m["name"], font=font_name)
            n_w = n_bbox[2] - n_bbox[0]
            draw.text((cx - n_w / 2, cur_y - n_bbox[1]), m["name"], font=font_name, fill=NAVY)
            cur_y += 58

            # Year badge pill
            y_bbox = draw.textbbox((0, 0), m["year"], font=font_year)
            y_w = y_bbox[2] - y_bbox[0] + 34
            y_h = 44
            y_left = cx - y_w / 2
            draw.rounded_rectangle([y_left, cur_y, y_left + y_w, cur_y + y_h], radius=22,
                                   fill=m["light"] + (255,), outline=accent + (230,), width=3)
            draw.text((cx, cur_y + y_h / 2), m["year"], font=font_year, fill=accent + (255,), anchor="mm")
            cur_y += 58

            # Work title / Topic line
            w_bbox = draw.textbbox((0, 0), m["work"], font=font_ref)
            w_w = w_bbox[2] - w_bbox[0]
            draw.text((cx - w_w / 2, cur_y - w_bbox[1]), m["work"], font=font_ref, fill=PROMINENT_SLATE)
            cur_y += 44

            # Concept lines
            for c_line in m["concept"]:
                c_bbox = draw.textbbox((0, 0), c_line, font=font_concept)
                c_w = c_bbox[2] - c_bbox[0]
                draw.text((cx - c_w / 2, cur_y - c_bbox[1]), c_line, font=font_concept, fill=NAVY)
                cur_y += 38

    # Subtle outer framing border
    draw.rectangle([0, 0, W - 1, H - 1], outline=(226, 232, 240, 255), width=1)

    img.save(output_path, "PNG", optimize=True)
    print(f"Refined timeline saved to: {output_path} ({W}x{H} px)")
    return output_path


create_figure = create_timeline

if __name__ == "__main__":
    create_timeline()
