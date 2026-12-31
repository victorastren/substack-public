#!/usr/bin/env python3
r"""
Generate timeline for Medium:
"From Poincaré to Chaos: A Timeline of Dynamical Systems"
Matching the design and visual language of Part I:
the_road_to_modern_dynamics/images/mechanics_conceptual_timeline.png

Features:
- Title styled in an editorial rounded badge box (fill #f8fafc, border #cbd5e1).
- Single horizontal chronological axis with alternating milestones above and below.
- Outlined date capsules with color-coded accents and soft tinted backgrounds.
- High-contrast navy and slate typography matching Part I:
  * Surname (36pt bold Navy #0f172a)
  * Year (23pt bold pill)
  * Work / Reference line (22pt slate #334155; italic for works, roman for topics)
  * Concept line (22pt bold Navy #0f172a)
- Restrained, cohesive editorial palette with visual distinction between Lorenz & Smale.
- Canvas: 1920 x 680 px for 8 milestones with perfectly uniform 4-line stacks and balanced spacing.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OUT = SCRIPT_DIR.parent / "images" / "dynamical_systems_timeline.png"

# Color Palette (High-contrast editorial)
BG_COLOR = (255, 255, 255, 255)
NAVY = (15, 23, 42, 255)            # #0f172a (primary names & concepts)
DARK_SLATE = (30, 41, 59, 255)      # #1e293b
PROMINENT_SLATE = (30, 41, 59, 255) # #1e293b (darker high-contrast work/topic line)
SPINE_COLOR = (203, 213, 225, 255)  # #cbd5e1 (rail)
TITLE_BG = (248, 250, 252, 255)     # #f8fafc (editorial title badge background)
TITLE_BORDER = (203, 213, 225, 255) # #cbd5e1 (editorial title badge border)

MILESTONES = [
    {
        "id": "poincare_1",
        "position": "above",
        "name": "Poincaré",
        "year": "1881–1886",
        "work": "On Curves Defined by\nDifferential Equations",
        "work_italic": True,
        "concept": "Qualitative Theory",
        "accent": (225, 29, 72),     # Rose / Crimson (#e11d48)
        "light": (255, 241, 242),    # #fff1f2
    },
    {
        "id": "poincare_2",
        "position": "below",
        "name": "Poincaré",
        "year": "1890",
        "work": "On the Three-Body Problem\nand the Equations of Dynamics",
        "work_italic": True,
        "concept": "Homoclinic Geometry",
        "accent": (190, 18, 60),     # Deep Crimson (#be123c - matches Part 1)
        "light": (255, 241, 242),    # #fff1f2
    },
    {
        "id": "lyapunov",
        "position": "above",
        "name": "Lyapunov",
        "year": "1892",
        "work": "The General Problem of\nthe Stability of Motion",
        "work_italic": True,
        "concept": "Stability Theory",
        "accent": (29, 78, 216),     # Royal Blue (#1d4ed8)
        "light": (239, 246, 255),    # #eff6ff
    },
    {
        "id": "bendixson",
        "position": "below",
        "name": "Bendixson",
        "year": "1901",
        "work": "On Curves Defined by\nDifferential Equations",
        "work_italic": True,
        "concept": "Planar Dynamics",
        "accent": (14, 116, 144),    # Deep Cyan / Teal (#0e7490)
        "light": (236, 254, 255),    # #ecfeff
    },
    {
        "id": "birkhoff_1",
        "position": "above",
        "name": "Birkhoff",
        "year": "1913",
        "work": "Proof of Poincaré's\nGeometric Theorem",
        "work_italic": True,
        "concept": "Existence of Periodic Orbits",
        "accent": (67, 56, 202),     # Deep Indigo (#4338ca)
        "light": (238, 242, 255),    # #eef2ff
    },
    {
        "id": "birkhoff_2",
        "position": "below",
        "name": "Birkhoff",
        "year": "1927",
        "work": "Dynamical Systems",
        "work_italic": True,
        "concept": "Theory of Dynamical Systems",
        "accent": (109, 40, 217),    # Deep Purple (#6d28d9)
        "light": (245, 243, 255),    # #f5f3ff
    },
    {
        "id": "kam",
        "position": "above",
        "name": "Kolmogorov–Arnold–Moser",
        "year": "1954–1963",
        "work": "Persistence of invariant tori",
        "work_italic": False,
        "concept": "Regular quasiperiodic motion\nsurvives small perturbations",
        "accent": (3, 105, 161),     # Deep Sky / Cobalt Blue (#0369a1)
        "light": (240, 249, 255),    # #f0f9ff
    },
    {
        "id": "lorenz",
        "position": "below",
        "name": "Lorenz",
        "year": "1963",
        "work": "Deterministic Nonperiodic Flow",
        "work_italic": True,
        "concept": "Sensitive Dependence",
        "accent": (194, 65, 12),     # Burnt Orange (#c2410c - numerical/thermal)
        "light": (255, 247, 237),    # #fff7ed
    },
    {
        "id": "smale",
        "position": "above",
        "name": "Smale",
        "year": "1965–1967",
        "work": "Horseshoe &\nhomoclinic theorem",
        "work_italic": False,
        "concept": "Geometric Foundations\nof Chaos",
        "accent": (4, 120, 87),      # Deep Emerald (#047857 - topological)
        "light": (236, 253, 245),    # #ecfdf5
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

    # Canvas dimensions: 2000 x 810 px for 9 milestones (same width so fonts grow 1:1 on Substack)
    W, H = 2000, 810
    img = Image.new('RGBA', (W, H), BG_COLOR)
    draw = ImageDraw.Draw(img)

    # Globally enlarged high-legibility typography (especially paper names)
    font_title = get_font(46, bold=True)
    font_name = get_font(42, bold=True)
    font_year = get_font(29, bold=True)
    font_work_italic = get_font(29, italic=True)
    font_work_roman = get_font(29, bold=False)
    font_concept = get_font(27, bold=True)

    # 1. Title in Editorial Badge Box (#f8fafc with #cbd5e1 border)
    title_text = "From Poincaré to Chaos: A Timeline of Dynamical Systems"
    title_bbox = draw.textbbox((0, 0), title_text, font=font_title)
    tw = title_bbox[2] - title_bbox[0]
    th = title_bbox[3] - title_bbox[1]

    pad_x = 34
    pad_y = 14
    bw = tw + 2 * pad_x
    bh = th + 2 * pad_y
    bx = (W - bw) // 2
    by = 26

    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=10, fill=TITLE_BG, outline=TITLE_BORDER, width=2)
    draw.text((bx + pad_x - title_bbox[0], by + pad_y - title_bbox[1]), title_text, font=font_title, fill=NAVY)

    # 2. Timeline Axis Geometry
    spine_y = 468
    start_x = 185
    end_x = 1815
    step_x = (end_x - start_x) / (len(MILESTONES) - 1)

    # Draw continuous horizontal rail
    draw.line([(start_x - 55, spine_y), (end_x + 55, spine_y)], fill=SPINE_COLOR, width=6)

    # Terminal arrow pointing right
    draw.polygon([
        (end_x + 78, spine_y),
        (end_x + 55, spine_y - 10),
        (end_x + 55, spine_y + 10)
    ], fill=(100, 116, 139, 255))

    def draw_year_pill(cx, top_y, year_text, accent, light):
        yb = draw.textbbox((0, 0), year_text, font=font_year)
        ytw = yb[2] - yb[0]
        yth = yb[3] - yb[1]
        pw = ytw + 28
        ph = 40
        left = cx - pw / 2
        draw.rounded_rectangle([left, top_y, left + pw, top_y + ph],
                               radius=ph // 2, fill=light + (255,),
                               outline=accent + (230,), width=2)
        tx = left + (pw - ytw) / 2 - yb[0]
        ty = top_y + (ph - yth) / 2 - yb[1]
        draw.text((tx, ty), year_text, font=font_year, fill=accent + (255,))
        return ph

    # Render each milestone
    for i, m in enumerate(MILESTONES):
        cx = start_x + i * step_x
        accent = m["accent"]
        is_above = (m["position"] == "above")

        # Spine Node (Circle with colored core)
        draw.ellipse([cx - 13, spine_y - 13, cx + 13, spine_y + 13], fill=(255, 255, 255, 255), outline=accent + (255,), width=4)
        draw.ellipse([cx - 5, spine_y - 5, cx + 5, spine_y + 5], fill=accent + (255,))

        # Choose font for the reference/work line
        font_ref = font_work_italic if m["work_italic"] else font_work_roman

        if is_above:
            # UPPER MILESTONE (Poincaré 1881, Lyapunov 1892, Birkhoff 1913, KAM 1954–1963, Smale 1965–1967)
            cur_y = 132

            # Surname (42px bold Navy)
            n_bbox = draw.textbbox((0, 0), m["name"], font=font_name)
            n_w = n_bbox[2] - n_bbox[0]
            draw.text((cx - n_w / 2 - n_bbox[0], cur_y), m["name"], font=font_name, fill=NAVY)
            cur_y += 52

            # Year badge pill (29px bold)
            y_h = draw_year_pill(cx, cur_y, m["year"], accent, m["light"])
            cur_y += y_h + 14

            # Work title / Topic line (29px high-contrast)
            work_lines = m["work"].split("\n")
            for w_idx, w_line in enumerate(work_lines):
                w_bbox = draw.textbbox((0, 0), w_line, font=font_ref)
                w_w = w_bbox[2] - w_bbox[0]
                draw.text((cx - w_w / 2 - w_bbox[0], cur_y), w_line, font=font_ref, fill=PROMINENT_SLATE)
                cur_y += 35 if w_idx < len(work_lines) - 1 else 42

            # Concept line (27px bold NAVY #0f172a)
            concept_lines = m["concept"].split("\n")
            for c_idx, c_line in enumerate(concept_lines):
                c_bbox = draw.textbbox((0, 0), c_line, font=font_concept)
                c_w = c_bbox[2] - c_bbox[0]
                draw.text((cx - c_w / 2 - c_bbox[0], cur_y), c_line, font=font_concept, fill=NAVY)
                cur_y += 34 if c_idx < len(concept_lines) - 1 else 36

            # Vertical stem line from bottom of text cluster down to spine node
            stem_top = cur_y + 12
            draw.line([(cx, stem_top), (cx, spine_y - 13)], fill=accent + (255,), width=3)
            draw.ellipse([cx - 5, stem_top - 5, cx + 5, stem_top + 5], fill=accent + (255,))

        else:
            # LOWER MILESTONE (Poincaré 1890, Bendixson 1901, Birkhoff 1927, Lorenz 1963)
            stem_bot = spine_y + 42
            draw.line([(cx, spine_y + 13), (cx, stem_bot)], fill=accent + (255,), width=3)
            draw.ellipse([cx - 5, stem_bot - 5, cx + 5, stem_bot + 5], fill=accent + (255,))

            # Text content stacked below stem
            cur_y = stem_bot + 16

            # Surname (42px bold Navy)
            n_bbox = draw.textbbox((0, 0), m["name"], font=font_name)
            n_w = n_bbox[2] - n_bbox[0]
            draw.text((cx - n_w / 2 - n_bbox[0], cur_y), m["name"], font=font_name, fill=NAVY)
            cur_y += 52

            # Year badge pill (29px bold)
            y_h = draw_year_pill(cx, cur_y, m["year"], accent, m["light"])
            cur_y += y_h + 14

            # Work title / Topic line (29px high-contrast)
            work_lines = m["work"].split("\n")
            for w_idx, w_line in enumerate(work_lines):
                w_bbox = draw.textbbox((0, 0), w_line, font=font_ref)
                w_w = w_bbox[2] - w_bbox[0]
                draw.text((cx - w_w / 2 - w_bbox[0], cur_y), w_line, font=font_ref, fill=PROMINENT_SLATE)
                cur_y += 35 if w_idx < len(work_lines) - 1 else 42

            # Concept line (27px bold NAVY #0f172a)
            concept_lines = m["concept"].split("\n")
            for c_idx, c_line in enumerate(concept_lines):
                c_bbox = draw.textbbox((0, 0), c_line, font=font_concept)
                c_w = c_bbox[2] - c_bbox[0]
                draw.text((cx - c_w / 2 - c_bbox[0], cur_y), c_line, font=font_concept, fill=NAVY)
                cur_y += 34 if c_idx < len(concept_lines) - 1 else 36

    # Subtle outer framing border
    draw.rectangle([0, 0, W - 1, H - 1], outline=(226, 232, 240, 255), width=1)

    img.save(output_path, "PNG", optimize=True)
    print(f"Dynamical systems timeline saved to: {output_path} ({W}x{H} px)")
    return output_path


create_figure = create_timeline

if __name__ == "__main__":
    create_timeline()
