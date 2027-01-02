#!/usr/bin/env python3
r"""
Generate publication-quality editorial timeline for Medium:
"From Zel'dovich to the Cosmic Web: Nonlinear Structure Formation"

Figure for Section "From Linear Perturbations to the Cosmic Web" of:
"From Primordial Fluctuations to Galaxies and the Cosmic Web"

Design specifications:
- Canvas: 2000 x 1066 px (spacious proportions for globally enlarged fonts).
- Single horizontal chronological spine with alternating milestones (below/above).
- Outlined date pills with soft tinted background and color-coded accents.
- Exact typographic & semantic hierarchy of previous timelines (32 : 27 : 27 : 23 : 23 scale):
  1. Title (49 px bold Navy #0f172a)
  2. Scientist(s) (41 px single-line / 36 px multi-line or group bold Navy #0f172a)
  3. Publication year (41 px bold pill)
  4. Original paper title (35 px italic regular Slate #334155)
  5. Principal scientific contribution (35 px bold Navy #0f172a)
- 7 milestones:
  1. Lynden-Bell (1967) — Below
  2. Zel'dovich (1970) — Above
  3. Gunn & Gott (1972) — Below
  4. Press & Schechter (1974) — Above
  5. Jõeveer / Einasto / Tago (1978) — Below
  6. Davis / Efstathiou / Frenk / White (1985) — Above
  7. Bond / Kofman / Pogosyan (1996) — Below
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_OUT = SCRIPT_DIR.parent / "images" / "cosmic_web_timeline.png"

# Color Palette (High-contrast editorial)
BG_COLOR = (255, 255, 255, 255)
NAVY = (15, 23, 42, 255)            # #0f172a (primary names & concepts)
DARK_SLATE = (30, 41, 59, 255)      # #1e293b
PROMINENT_SLATE = (51, 65, 85, 255) # #334155 (paper title line)
SPINE_COLOR = (203, 213, 225, 255)  # #cbd5e1 (central rail)
TITLE_BG = (248, 250, 252, 255)     # #f8fafc (title badge background)
TITLE_BORDER = (203, 213, 225, 255) # #cbd5e1 (title badge border)

MILESTONES = [
    {
        "id": "lynden_bell",
        "position": "below",
        "name": "Lynden-Bell",
        "year": "1967",
        "work": "Statistical Mechanics\nof Violent Relaxation\nin Stellar Systems",
        "concept": "Violent Relaxation and\nHalo Equilibration",
        "accent": (30, 64, 175),     # Deep Royal Blue (#1e40af)
        "light": (239, 246, 255),    # #eff6ff
    },
    {
        "id": "zeldovich",
        "position": "above",
        "name": "Zel'dovich",
        "year": "1970",
        "work": "Gravitational Instability:\nAn Approximate Theory for\nLarge Density Perturbations",
        "concept": "Anisotropic Collapse,\nPancakes and Filaments",
        "accent": (14, 116, 144),    # Deep Cyan / Teal (#0e7490)
        "light": (236, 254, 255),    # #ecfeff
    },
    {
        "id": "gunn_gott",
        "position": "below",
        "name": "Gunn & Gott",
        "year": "1972",
        "work": "On the Infall of Matter Into\nClusters of Galaxies\nand Some Effects on\nTheir Evolution",
        "concept": "Spherical Collapse\nand Turnaround",
        "accent": (109, 40, 217),    # Deep Purple / Violet (#6d28d9)
        "light": (245, 243, 255),    # #f5f3ff
    },
    {
        "id": "press_schechter",
        "position": "above",
        "name": "Press & Schechter",
        "year": "1974",
        "work": "Formation of Galaxies and\nClusters of Galaxies by\nSelf-Similar Gravitational\nCondensation",
        "concept": "Collapse Threshold and\nStatistical Halo Abundance",
        "accent": (67, 56, 202),     # Deep Indigo (#4338ca)
        "light": (238, 242, 255),    # #eef2ff
    },
    {
        "id": "joeveer_einasto_tago",
        "position": "below",
        "name": "Jõeveer / Einasto / Tago",
        "year": "1978",
        "work": "Spatial Distribution of\nGalaxies and of Clusters of\nGalaxies in the Southern\nGalactic Hemisphere",
        "concept": "Early Observational\nEvidence for Filaments\nand Voids",
        "accent": (4, 120, 87),      # Deep Emerald (#047857)
        "light": (236, 253, 245),    # #ecfdf5
    },
    {
        "id": "davis_efstathiou_frenk_white",
        "position": "above",
        "name": "Davis / Efstathiou /\nFrenk / White",
        "year": "1985",
        "work": "The Evolution of Large-Scale\nStructure in a Universe\nDominated by Cold Dark\nMatter",
        "concept": "N-Body Simulations of\nCDM Structure Formation",
        "accent": (180, 83, 9),      # Warm Amber / Bronze (#b45309)
        "light": (254, 243, 199),    # #fef3c7
    },
    {
        "id": "bond_kofman_pogosyan",
        "position": "below",
        "name": "Bond / Kofman / Pogosyan",
        "year": "1996",
        "work": "How Filaments of\nGalaxies Are Woven\ninto the Cosmic Web",
        "concept": "Cosmic Web Geometry\nfrom the Initial\nDensity Field",
        "accent": (190, 18, 60),     # Deep Crimson / Ruby (#be123c)
        "light": (255, 241, 242),    # #fff1f2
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

    # Canvas dimensions: 2000 x 1066 px
    W, H = 2000, 1066
    img = Image.new('RGBA', (W, H), BG_COLOR)
    draw = ImageDraw.Draw(img)

    # Typography (32 : 27 : 27 : 23 : 23 scale matching Figures 7, 11 & 17)
    font_title = get_font(49, bold=True)
    font_name_single = get_font(41, bold=True)
    font_name_group = get_font(36, bold=True)
    font_name_multi = get_font(36, bold=True)
    font_year = get_font(41, bold=True)
    font_work = get_font(35, italic=True)
    font_concept = get_font(35, bold=True)

    # 1. Title in Editorial Badge Box
    title_text = "From Zel'dovich to the Cosmic Web: Nonlinear Structure Formation"
    title_bbox = draw.textbbox((0, 0), title_text, font=font_title)
    tw = title_bbox[2] - title_bbox[0]
    th = title_bbox[3] - title_bbox[1]

    pad_x = 30
    pad_y = 14
    bw = tw + 2 * pad_x
    bh = th + 2 * pad_y
    bx = (W - bw) // 2
    by = 22

    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=10, fill=TITLE_BG, outline=TITLE_BORDER, width=2)
    draw.text((bx + pad_x - title_bbox[0], by + pad_y - title_bbox[1]), title_text, font=font_title, fill=NAVY)

    # 2. Timeline Axis Geometry
    spine_y = 570
    start_x = 245
    end_x = 1735
    step_x = (end_x - start_x) / (len(MILESTONES) - 1)  # ~248.3 px between milestones

    # Draw continuous horizontal rail
    draw.line([(start_x - 75, spine_y), (end_x + 75, spine_y)], fill=SPINE_COLOR, width=6)

    # Terminal arrow pointing right
    draw.polygon([
        (end_x + 98, spine_y),
        (end_x + 75, spine_y - 10),
        (end_x + 75, spine_y + 10)
    ], fill=(100, 116, 139, 255))

    # Render each milestone
    for i, m in enumerate(MILESTONES):
        cx = start_x + i * step_x
        accent = m["accent"]
        is_above = (m["position"] == "above")

        # Spine Node (Circle with colored core)
        draw.ellipse([cx - 13, spine_y - 13, cx + 13, spine_y + 13],
                     fill=(255, 255, 255, 255), outline=accent + (255,), width=4)
        draw.ellipse([cx - 5, spine_y - 5, cx + 5, spine_y + 5],
                     fill=accent + (255,))

        name_lines = m["name"].split("\n")
        if len(name_lines) > 1:
            f_name = font_name_multi
        elif "/" in m["name"]:
            f_name = font_name_group
        else:
            f_name = font_name_single

        if is_above:
            # UPPER MILESTONES (Zel'dovich, Press & Schechter, Davis / Efstathiou / Frenk / White)
            cur_y = 118 if len(name_lines) > 1 else 138

            # 1. Scientist / Entity
            for n_idx, n_line in enumerate(name_lines):
                n_bbox = draw.textbbox((0, 0), n_line, font=f_name)
                n_w = n_bbox[2] - n_bbox[0]
                draw.text((cx - n_w / 2, cur_y), n_line, font=f_name, fill=NAVY)
                if len(name_lines) > 1:
                    cur_y += 42 if n_idx < len(name_lines) - 1 else 48
                else:
                    cur_y += 56

            # 2. Year badge pill (41 px bold)
            y_bbox = draw.textbbox((0, 0), m["year"], font=font_year)
            y_w = y_bbox[2] - y_bbox[0] + 36
            y_h = 48
            y_left = cx - y_w / 2
            draw.rounded_rectangle([y_left, cur_y, y_left + y_w, cur_y + y_h],
                                   radius=24, fill=m["light"] + (255,), outline=accent + (220,), width=2)
            draw.text((y_left + 18 - y_bbox[0], cur_y + (y_h - (y_bbox[3] - y_bbox[1])) / 2 - y_bbox[1]),
                      m["year"], font=font_year, fill=accent + (255,))
            cur_y += 64

            # 3. Original Paper Title (35 px italic Slate)
            work_lines = m["work"].split("\n")
            for w_idx, w_line in enumerate(work_lines):
                w_bbox = draw.textbbox((0, 0), w_line, font=font_work)
                w_w = w_bbox[2] - w_bbox[0]
                draw.text((cx - w_w / 2, cur_y), w_line, font=font_work, fill=PROMINENT_SLATE)
                cur_y += 38 if w_idx < len(work_lines) - 1 else 45

            # 4. Principal Scientific Contribution (35 px bold Navy)
            concept_lines = m["concept"].split("\n")
            for c_idx, c_line in enumerate(concept_lines):
                c_bbox = draw.textbbox((0, 0), c_line, font=font_concept)
                c_w = c_bbox[2] - c_bbox[0]
                draw.text((cx - c_w / 2, cur_y), c_line, font=font_concept, fill=NAVY)
                cur_y += 40 if c_idx < len(concept_lines) - 1 else 42

            # Vertical stem line from bottom of text cluster down to spine node
            stem_top = cur_y + 12
            draw.line([(cx, stem_top), (cx, spine_y - 13)], fill=accent + (255,), width=3)
            # Anchor dot at top of stem
            draw.ellipse([cx - 5, stem_top - 5, cx + 5, stem_top + 5], fill=accent + (255,))

        else:
            # LOWER MILESTONES (Lynden-Bell, Gunn & Gott, Jõeveer / Einasto / Tago, Bond / Kofman / Pogosyan)
            stem_bot = spine_y + 40
            draw.line([(cx, spine_y + 13), (cx, stem_bot)], fill=accent + (255,), width=3)
            # Anchor dot at bottom of stem
            draw.ellipse([cx - 5, stem_bot - 5, cx + 5, stem_bot + 5], fill=accent + (255,))

            # Text content stacked below stem
            cur_y = stem_bot + 16

            # 1. Scientist / Entity
            for n_idx, n_line in enumerate(name_lines):
                n_bbox = draw.textbbox((0, 0), n_line, font=f_name)
                n_w = n_bbox[2] - n_bbox[0]
                draw.text((cx - n_w / 2, cur_y), n_line, font=f_name, fill=NAVY)
                cur_y += 54

            # 2. Year badge pill (41 px bold)
            y_bbox = draw.textbbox((0, 0), m["year"], font=font_year)
            y_w = y_bbox[2] - y_bbox[0] + 36
            y_h = 48
            y_left = cx - y_w / 2
            draw.rounded_rectangle([y_left, cur_y, y_left + y_w, cur_y + y_h],
                                   radius=24, fill=m["light"] + (255,), outline=accent + (220,), width=2)
            draw.text((y_left + 18 - y_bbox[0], cur_y + (y_h - (y_bbox[3] - y_bbox[1])) / 2 - y_bbox[1]),
                      m["year"], font=font_year, fill=accent + (255,))
            cur_y += 64

            # 3. Original Paper Title (35 px italic Slate)
            work_lines = m["work"].split("\n")
            for w_idx, w_line in enumerate(work_lines):
                w_bbox = draw.textbbox((0, 0), w_line, font=font_work)
                w_w = w_bbox[2] - w_bbox[0]
                draw.text((cx - w_w / 2, cur_y), w_line, font=font_work, fill=PROMINENT_SLATE)
                cur_y += 38 if w_idx < len(work_lines) - 1 else 45

            # 4. Principal Scientific Contribution (35 px bold Navy)
            concept_lines = m["concept"].split("\n")
            for c_idx, c_line in enumerate(concept_lines):
                c_bbox = draw.textbbox((0, 0), c_line, font=font_concept)
                c_w = c_bbox[2] - c_bbox[0]
                draw.text((cx - c_w / 2, cur_y), c_line, font=font_concept, fill=NAVY)
                cur_y += 40 if c_idx < len(concept_lines) - 1 else 42

    # Subtle outer framing border
    draw.rectangle([0, 0, W - 1, H - 1], outline=(226, 232, 240, 255), width=1)

    img.save(output_path, "PNG", optimize=True)
    print(f"Timeline saved to: {output_path} ({W}x{H} px)")


if __name__ == "__main__":
    create_timeline()
