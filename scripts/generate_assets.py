#!/usr/bin/env python3
"""
4x-Supersampled Pure Vector + Split-Layer Character Asset Generator for:
Husky Fire & EMT Special Edition (Amazfit Balance 480x480 AMOLED, Zepp OS v3, appId 1089915)

Visual Engineering:
- Neutral deep graphite dial (#111214 / #181A1D) with ZERO AMOLED blue shift
- 4x supersampled SVG rendering (cairosvg -> LANCZOS) for razor-sharp bezel, arcs, icons
- Independent split layers for Hero Husky illustration, Left/Right high-saturation Battenburg
  curved emergency light bars + ECG waves, and porthole glow arcs to maintain 256-color sharpness
- Opaque RGB premixed backgrounds on all typography to eliminate alpha-edge fringing
- 4 customizable editable:1 slots (3 bottom radial sectors + 1 porthole bottom pill)
  with 10 fixed synced candidate items (excluding ALTIMETER and STAND)
"""

import io
import math
import os
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import cairosvg

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets" / "balance"
HERO_RAW = ROOT / "scripts" / "husky_hero_raw.jpg"
SCALE = 4

# Neutral deep graphite palette (zero AMOLED blue tint)
BG_HEX = "#111214"
BG_RGB = (17, 18, 20)
WING_HEX = "#16181B"
RING_HEX = "#2B2E33"
TEXT_WHITE = (246, 248, 250)
TEXT_LABEL = (186, 192, 202)
TEXT_UNIT = (178, 186, 196)
SEC_COLOR = (232, 240, 246)

# Fixed 10 candidate complications (excluding ALTIMETER & STAND)
ITEMS = [
    {"key": "heart",     "label": "心率",   "accent": "#FF3B4E", "unit": "bpm",  "sample": "78"},
    {"key": "spo2",      "label": "血氧",   "accent": "#00D8FF", "unit": "%",    "sample": "99"},
    {"key": "stress",    "label": "壓力",   "accent": "#FFB300", "unit": "",     "sample": "32"},
    {"key": "battery",   "label": "電量",   "accent": "#00E676", "unit": "%",    "sample": "88"},
    {"key": "readiness", "label": "準備度", "accent": "#26E6A8", "unit": "分",   "sample": "86"},
    {"key": "sleep",     "label": "睡眠",   "accent": "#66B2FF", "unit": "",     "sample": "7:35"},
    {"key": "pai",       "label": "7日PAI", "accent": "#FF5E8A", "unit": "",     "sample": "112"},
    {"key": "weather",   "label": "氣溫",   "accent": "#FFD166", "unit": "°C",   "sample": "24"},
    {"key": "cal",       "label": "卡路里", "accent": "#FF7A2F", "unit": "kcal", "sample": "486"},
    {"key": "distance",  "label": "距離",   "accent": "#38BDF8", "unit": "km",   "sample": "5.4"},
]


def find_font(candidates, fc_pattern=None):
    for p in candidates:
        if os.path.exists(p):
            return p
    if fc_pattern:
        out = subprocess.check_output(["fc-match", "-f", "%{file}", fc_pattern], text=True).strip()
        if out and os.path.exists(out):
            return out
    raise FileNotFoundError(f"Could not locate font: {candidates} / {fc_pattern}")


FONT_GEO_EXTRABOLD = find_font([
    "/usr/share/fonts/opentype/montserrat/Montserrat-ExtraBold.otf",
], "Montserrat:weight=extrabold")

FONT_GEO_BOLD = find_font([
    "/usr/share/fonts/opentype/montserrat/Montserrat-Bold.otf",
    "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
], "Montserrat:weight=bold")

FONT_CJK_BOLD = find_font([
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
], "Noto Sans CJK TC:style=Bold")


def ensure_dir(p: Path):
    p.mkdir(parents=True, exist_ok=True)


def svg_to_pil(svg_str: str, w: int, h: int, bg_rgb=None) -> Image.Image:
    png_bytes = cairosvg.svg2png(
        bytestring=svg_str.encode("utf-8"),
        output_width=w * SCALE,
        output_height=h * SCALE,
    )
    img_hi = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    img = img_hi.resize((w, h), Image.Resampling.LANCZOS)
    if bg_rgb is not None:
        base = Image.new("RGBA", (w, h), (*bg_rgb, 255))
        base.alpha_composite(img)
        return base.convert("RGB")
    return img


def render_text_tile(
    text: str,
    w: int,
    h: int,
    font_path: str,
    font_size: int,
    color_rgb: tuple,
    bg_rgb: tuple,
    y_offset: int = 0,
    x_offset: int = 0,
    align: str = "center",
    font_index: int = 0,
) -> Image.Image:
    """4x supersampled opaque premixed RGB text tile (zero alpha halo)."""
    W, H = w * SCALE, h * SCALE
    img = Image.new("RGB", (W, H), bg_rgb)
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(font_path, font_size * SCALE, index=font_index)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    if align == "center":
        tx = (W - tw) / 2 - bbox[0] + x_offset * SCALE
    elif align == "left":
        tx = x_offset * SCALE - bbox[0]
    else:
        tx = W - tw - bbox[0] + x_offset * SCALE
    ty = (H - th) / 2 - bbox[1] + y_offset * SCALE
    draw.text((tx, ty), text, font=font, fill=color_rgb)
    return img.resize((w, h), Image.Resampling.LANCZOS)


def polar_xy(cx, cy, r, deg):
    """deg: 0 = 12 o'clock, clockwise positive."""
    rad = math.radians(deg - 90)
    return cx + r * math.cos(rad), cy + r * math.sin(rad)


def annular_sector_path(cx, cy, r_in, r_out, deg1, deg2):
    """SVG path for an annular ring segment from deg1 to deg2 (clockwise)."""
    x1_out, y1_out = polar_xy(cx, cy, r_out, deg1)
    x2_out, y2_out = polar_xy(cx, cy, r_out, deg2)
    x2_in, y2_in = polar_xy(cx, cy, r_in, deg2)
    x1_in, y1_in = polar_xy(cx, cy, r_in, deg1)
    large = 1 if abs(deg2 - deg1) > 180 else 0
    return (
        f"M {x1_out:.2f} {y1_out:.2f} "
        f"A {r_out} {r_out} 0 {large} 1 {x2_out:.2f} {y2_out:.2f} "
        f"L {x2_in:.2f} {y2_in:.2f} "
        f"A {r_in} {r_in} 0 {large} 0 {x1_in:.2f} {y1_in:.2f} Z"
    )


def render_bg():
    """Layer 1: Neutral deep graphite 480x480 tactical bezel, porthole rim & bottom radial sector dividers."""
    cx, cy = 240, 240
    ticks = []
    for i in range(60):
        deg = i * 6
        is_cardinal = (i % 15 == 0)
        is_five = (i % 5 == 0)
        if is_cardinal:
            r1, r2, sw, col = 223, 237, 2.8, "#D8DCE2"
        elif is_five:
            r1, r2, sw, col = 226, 237, 2.0, "#8A909A"
        else:
            r1, r2, sw, col = 230, 237, 1.1, "#454952"
        x1, y1 = polar_xy(cx, cy, r1, deg)
        x2, y2 = polar_xy(cx, cy, r2, deg)
        ticks.append(
            f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>'
        )

    # Diagonal structural wing frames separating top clock, side wings, and bottom 3 radial sectors
    # Upper-left & upper-right diagonals (~305 deg and ~55 deg)
    ul1 = polar_xy(cx, cy, 124, 304)
    ul2 = polar_xy(cx, cy, 220, 304)
    ur1 = polar_xy(cx, cy, 124, 56)
    ur2 = polar_xy(cx, cy, 220, 56)
    # Lower-left & lower-right diagonals (~232 deg and ~128 deg)
    ll1 = polar_xy(cx, cy, 124, 232)
    ll2 = polar_xy(cx, cy, 220, 232)
    lr1 = polar_xy(cx, cy, 124, 128)
    lr2 = polar_xy(cx, cy, 220, 128)
    # Bottom 3-sector subtle dividers (vertical-angled between left/center/right bottom slots)
    d1_a, d1_b = (188, 358), (186, 434)
    d2_a, d2_b = (292, 358), (294, 434)

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="480" viewBox="0 0 480 480">
  <defs>
    <clipPath id="dialClip"><circle cx="240" cy="240" r="240"/></clipPath>
    <linearGradient id="bezelGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#272A30"/>
      <stop offset="50%" stop-color="#191B1F"/>
      <stop offset="100%" stop-color="#23262B"/>
    </linearGradient>
    <linearGradient id="portRim" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#3E434C"/>
      <stop offset="50%" stop-color="#22252A"/>
      <stop offset="100%" stop-color="#383D45"/>
    </linearGradient>
  </defs>
  <rect width="480" height="480" fill="{BG_HEX}"/>
  <g clip-path="url(#dialClip)">
    <!-- Outer metallic graphite bezel ring -->
    <circle cx="240" cy="240" r="230" fill="none" stroke="url(#bezelGrad)" stroke-width="20"/>
    <circle cx="240" cy="240" r="220" fill="none" stroke="#2D3138" stroke-width="1.4"/>
    <circle cx="240" cy="240" r="239" fill="none" stroke="#30343B" stroke-width="1.5"/>

    <!-- Subtle neutral graphite side wing recessed sectors -->
    <path d="{annular_sector_path(cx, cy, 122, 218, 234, 302)}" fill="{WING_HEX}" stroke="#26292F" stroke-width="1.0"/>
    <path d="{annular_sector_path(cx, cy, 122, 218, 58, 126)}" fill="{WING_HEX}" stroke="#26292F" stroke-width="1.0"/>

    <!-- Structural radial lines -->
    <line x1="{ul1[0]:.1f}" y1="{ul1[1]:.1f}" x2="{ul2[0]:.1f}" y2="{ul2[1]:.1f}" stroke="#2D3138" stroke-width="1.6"/>
    <line x1="{ur1[0]:.1f}" y1="{ur1[1]:.1f}" x2="{ur2[0]:.1f}" y2="{ur2[1]:.1f}" stroke="#2D3138" stroke-width="1.6"/>
    <line x1="{ll1[0]:.1f}" y1="{ll1[1]:.1f}" x2="{ll2[0]:.1f}" y2="{ll2[1]:.1f}" stroke="#2D3138" stroke-width="1.6"/>
    <line x1="{lr1[0]:.1f}" y1="{lr1[1]:.1f}" x2="{lr2[0]:.1f}" y2="{lr2[1]:.1f}" stroke="#2D3138" stroke-width="1.6"/>

    <!-- Bottom 3 radial sector dividers -->
    <line x1="{d1_a[0]}" y1="{d1_a[1]}" x2="{d1_b[0]}" y2="{d1_b[1]}" stroke="#272A30" stroke-width="1.3"/>
    <line x1="{d2_a[0]}" y1="{d2_a[1]}" x2="{d2_b[0]}" y2="{d2_b[1]}" stroke="#272A30" stroke-width="1.3"/>

    <!-- 60-second tactical ticks -->
    <g>{"".join(ticks)}</g>

    <!-- Central Hero Porthole Frame (cx=240, cy=246, r=114) -->
    <circle cx="240" cy="246" r="117" fill="{BG_HEX}" stroke="url(#portRim)" stroke-width="5.5"/>
    <circle cx="240" cy="246" r="111.5" fill="none" stroke="#1E2025" stroke-width="1.5"/>

    <!-- Micro tactical unit labels along upper diagonals -->
    <text x="111" y="138" fill="#6F7682" font-family="Montserrat, Inter, sans-serif" font-weight="700" font-size="8.2" letter-spacing="0.8" transform="rotate(34 111 138)" text-anchor="middle">K9 FIRE-EMT</text>
    <text x="369" y="138" fill="#6F7682" font-family="Montserrat, Inter, sans-serif" font-weight="700" font-size="8.2" letter-spacing="0.8" transform="rotate(-34 369 138)" text-anchor="middle">HUSKY RESCUE</text>
  </g>
</svg>'''
    img = svg_to_pil(svg, 480, 480, bg_rgb=BG_RGB)
    img.save(ASSETS / "bg.png")
    return img


def render_hero_husky():
    """Layer 2: Independent 256-color circular Hero Husky Fire-EMT illustration (218x218 at x=131, y=137)."""
    raw = Image.open(HERO_RAW).convert("RGB")
    rw, rh = raw.size
    # Crop tightly around our Husky hero so he fills the porthole boldly while keeping top strobe & bottom truck visible
    # Raw is 1024x1024; subject spans roughly x: 7%..93%, y: 4%..88%
    crop_box = (int(rw * 0.05), int(rh * 0.03), int(rw * 0.95), int(rh * 0.93))
    cropped = raw.crop(crop_box)
    # Slight vibrance & sharpness boost for AMOLED pop
    cropped = ImageEnhance.Contrast(cropped).enhance(1.06)
    cropped = ImageEnhance.Color(cropped).enhance(1.08)

    size = 218
    # Scale hero cleanly so glowing helmet strobe sits below top arch and bottom has clean dark space for Slot 4
    scaled = cropped.resize((size, size), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (size, size), BG_RGB)
    canvas.paste(scaled, (0, -3))

    # Smooth dark neutral graphite bottom vignette (y=168..218) so Slot 4 pill sits on solid #111214
    overlay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    odraw = ImageDraw.Draw(overlay)
    for y in range(166, size):
        t = min(1.0, (y - 166) / 20.0)
        alpha = int(255 * (t ** 1.4))
        odraw.line([(0, y), (size, y)], fill=(*BG_RGB, alpha))
    canvas_rgba = canvas.convert("RGBA")
    canvas_rgba.alpha_composite(overlay)

    # Circular mask (r=108.5) with 4x supersampled anti-aliased edge
    mask_hi = Image.new("L", (size * SCALE, size * SCALE), 0)
    ImageDraw.Draw(mask_hi).ellipse((2, 2, size * SCALE - 3, size * SCALE - 3), fill=255)
    mask = mask_hi.resize((size, size), Image.Resampling.LANCZOS)

    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(canvas_rgba, (0, 0), mask)
    out.save(ASSETS / "hero_husky.png")
    return out


def render_side_lightbars():
    """
    Layer 3a & 3b: Independent high-saturation curved Battenburg emergency light bars + ECG pulse waves.
    Rendered in full 480x480 coordinate space then cropped to exact left (x=22..118, y=126..364)
    and right (x=362..458, y=126..364) independent layers for razor-sharp 256-color palettes!
    """
    cx, cy = 240, 240

    def build_battenburg_wing(side: str) -> str:
        segs = []
        # Outer glowing strobe pills (top & bottom of wing) + middle crimson bar
        if side == "left":
            top_strobe = annular_sector_path(cx, cy, 198, 211, 294, 300)
            bot_strobe = annular_sector_path(cx, cy, 198, 211, 240, 246)
            mid_strobe = annular_sector_path(cx, cy, 198, 211, 267, 273)
            # Upper Battenburg checker (277..292, 5 blocks x 2 rows)
            up_angles = [(276 + i * 3.2, 276 + (i + 1) * 3.2 - 0.5) for i in range(5)]
            dn_angles = [(248 + i * 3.2, 248 + (i + 1) * 3.2 - 0.5) for i in range(5)]
            # Inner micro accent ticks hugging porthole
            in_top = [(274 + i * 4.0, 274 + i * 4.0 + 2.6) for i in range(3)]
            in_bot = [(255 + i * 4.0, 255 + i * 4.0 + 2.6) for i in range(3)]
            ecg_path = "M 54 240 L 66 240 L 70 245 L 76 220 L 82 256 L 87 236 L 94 240 L 106 240"
            ecg_col = "#00E5FF"
            ecg_dot = (106, 240)
            in_top_col, in_bot_col = "#00D8FF", "#FF2E43"
        else:
            top_strobe = annular_sector_path(cx, cy, 198, 211, 60, 66)
            bot_strobe = annular_sector_path(cx, cy, 198, 211, 114, 120)
            mid_strobe = annular_sector_path(cx, cy, 198, 211, 87, 93)
            up_angles = [(68 + i * 3.2, 68 + (i + 1) * 3.2 - 0.5) for i in range(5)]
            dn_angles = [(96 + i * 3.2, 96 + (i + 1) * 3.2 - 0.5) for i in range(5)]
            in_top = [(74 + i * 4.0, 74 + i * 4.0 + 2.6) for i in range(3)]
            in_bot = [(95 + i * 4.0, 95 + i * 4.0 + 2.6) for i in range(3)]
            ecg_path = "M 374 240 L 386 240 L 391 236 L 396 256 L 402 220 L 408 245 L 412 240 L 426 240"
            ecg_col = "#FF3B4E"
            ecg_dot = (374, 240)
            in_top_col, in_bot_col = "#FF2E43", "#00D8FF"

        # Cyan top/bottom strobes + crimson middle strobe
        segs.append(f'<path d="{top_strobe}" fill="#00D8FF" stroke="#B3F4FF" stroke-width="0.9"/>')
        segs.append(f'<path d="{bot_strobe}" fill="#00D8FF" stroke="#B3F4FF" stroke-width="0.9"/>')
        segs.append(f'<path d="{mid_strobe}" fill="#FF2438" stroke="#FFA8B0" stroke-width="0.9"/>')

        # High-saturation Battenburg Fire/EMT checker blocks (Neon Lime-Yellow / Red / White)
        row1_cols = ["#E8FF00", "#FF2438", "#FFFFFF", "#FF2438", "#E8FF00"]
        row2_cols = ["#FF2438", "#E8FF00", "#FF2438", "#FFFFFF", "#E8FF00"]
        for group in (up_angles, dn_angles):
            for idx, (a1, a2) in enumerate(group):
                segs.append(f'<path d="{annular_sector_path(cx, cy, 198, 204.5, a1, a2)}" fill="{row1_cols[idx]}"/>')
                segs.append(f'<path d="{annular_sector_path(cx, cy, 205.5, 211.5, a1, a2)}" fill="{row2_cols[idx]}"/>')

        # Inner high-saturation tactical ticks
        for a1, a2 in in_top:
            segs.append(f'<path d="{annular_sector_path(cx, cy, 124, 130, a1, a2)}" fill="{in_top_col}"/>')
        for a1, a2 in in_bot:
            segs.append(f'<path d="{annular_sector_path(cx, cy, 124, 130, a1, a2)}" fill="{in_bot_col}"/>')

        # Glowing side ECG pulse trace
        segs.append(
            f'<path d="{ecg_path}" fill="none" stroke="{ecg_col}" stroke-width="2.4" '
            f'stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)"/>'
        )
        segs.append(f'<circle cx="{ecg_dot[0]}" cy="{ecg_dot[1]}" r="3.2" fill="{ecg_col}" filter="url(#glow)"/>')
        segs.append(f'<circle cx="{ecg_dot[0]}" cy="{ecg_dot[1]}" r="1.5" fill="#FFFFFF"/>')
        return "".join(segs)

    for side, crop_rect, fname in [
        ("left",  (22, 124, 118, 360), "lightbar_left.png"),
        ("right", (362, 124, 458, 360), "lightbar_right.png"),
    ]:
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="480" viewBox="0 0 480 480">
  <defs>
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.0" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  {build_battenburg_wing(side)}
</svg>'''
        full = svg_to_pil(svg, 480, 480)
        cropped = full.crop(crop_rect)
        cropped.save(ASSETS / fname)


def render_porthole_arcs():
    """Layer 3c: Independent glowing top emerald-cyan arch & bottom cyan-gold arch hugging the porthole (244x244)."""
    cx, cy = 122, 122
    top_arc = annular_sector_path(cx, cy, 108, 113.5, 322, 398)
    bot_arc = annular_sector_path(cx, cy, 108, 113.5, 146, 214)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="244" height="244" viewBox="0 0 244 244">
  <defs>
    <linearGradient id="topArcG" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00D8FF"/>
      <stop offset="50%" stop-color="#00E676"/>
      <stop offset="100%" stop-color="#B9FF3B"/>
    </linearGradient>
    <linearGradient id="botArcG" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00B8FF"/>
      <stop offset="50%" stop-color="#00E5D4"/>
      <stop offset="100%" stop-color="#00E676"/>
    </linearGradient>
    <filter id="arcGlow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="1.5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <path d="{top_arc}" fill="url(#topArcG)" filter="url(#arcGlow)"/>
  <path d="{bot_arc}" fill="url(#botArcG)" filter="url(#arcGlow)"/>
</svg>'''
    img = svg_to_pil(svg, 244, 244)
    img.save(ASSETS / "porthole_arcs.png")


def render_time_and_date_assets():
    """Opaque premixed modern geometric bold typography for top date, weekday, HH:MM, AM/PM, :SS."""
    time_dir = ASSETS / "time"
    date_dir = ASSETS / "date"
    week_dir = ASSETS / "week"
    for d in (time_dir, date_dir, week_dir):
        ensure_dir(d)

    # Large bold HH:MM digits (44x62, Montserrat-ExtraBold, opaque on #111214)
    for d in range(10):
        render_text_tile(str(d), 44, 62, FONT_GEO_EXTRABOLD, 58, TEXT_WHITE, BG_RGB, y_offset=-1).save(time_dir / f"{d}.png")

    # Crisp geometric colon (16x62)
    colon_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="16" height="62" viewBox="0 0 16 62">
  <rect width="16" height="62" fill="{BG_HEX}"/>
  <circle cx="8" cy="21" r="4.2" fill="#FF3B4E"/>
  <circle cx="8" cy="43" r="4.2" fill="#00D8FF"/>
</svg>'''
    svg_to_pil(colon_svg, 16, 62, bg_rgb=BG_RGB).save(time_dir / "colon.png")

    # Small seconds colon (10x34)
    scolon_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="10" height="34" viewBox="0 0 10 34">
  <rect width="10" height="34" fill="{BG_HEX}"/>
  <circle cx="5" cy="11" r="2.3" fill="#8C96A4"/>
  <circle cx="5" cy="23" r="2.3" fill="#8C96A4"/>
</svg>'''
    svg_to_pil(scolon_svg, 10, 34, bg_rgb=BG_RGB).save(time_dir / "scolon.png")

    # Seconds digits (21x34, Montserrat-ExtraBold)
    for d in range(10):
        render_text_tile(str(d), 21, 34, FONT_GEO_EXTRABOLD, 31, SEC_COLOR, BG_RGB, y_offset=-1).save(time_dir / f"s{d}.png")

    # AM / PM crisp labels (46x20, opaque on #111214)
    for tag in ("am", "pm"):
        render_text_tile(tag.upper(), 46, 20, FONT_GEO_BOLD, 16, (218, 226, 236), BG_RGB, y_offset=0).save(time_dir / f"{tag}.png")

    # Date digits (14x22, Montserrat-Bold) + 月 / 日 CJK units
    for d in range(10):
        render_text_tile(str(d), 14, 22, FONT_GEO_BOLD, 19, (236, 240, 246), BG_RGB).save(date_dir / f"{d}.png")
    render_text_tile("月", 20, 22, FONT_CJK_BOLD, 18, (216, 222, 230), BG_RGB, y_offset=-1, font_index=3).save(date_dir / "month.png")
    render_text_tile("日", 20, 22, FONT_CJK_BOLD, 18, (216, 222, 230), BG_RGB, y_offset=-1, font_index=3).save(date_dir / "day.png")

    # Traditional Chinese weekdays (週一..週日)
    weeks_tc = ["週一", "週二", "週三", "週四", "週五", "週六", "週日"]
    for idx, wtxt in enumerate(weeks_tc):
        col = (255, 112, 122) if idx >= 5 else (236, 240, 246)
        render_text_tile(wtxt, 50, 22, FONT_CJK_BOLD, 18, col, BG_RGB, y_offset=-1, font_index=3).save(week_dir / f"{idx}.png")


def icon_svg_path(key: str, accent: str) -> str:
    """Crisp 20x20 pure vector telemetry icon."""
    if key == "heart":
        return (
            f'<path d="M10 17.2 C9 16.4 2.5 11.8 2.5 7.2 C2.5 4.4 4.7 2.5 7.1 2.5 '
            f'C8.6 2.5 9.5 3.3 10 4.4 C10.5 3.3 11.4 2.5 12.9 2.5 C15.3 2.5 17.5 4.4 17.5 7.2 '
            f'C17.5 11.8 11 16.4 10 17.2 Z" fill="{accent}"/>'
        )
    if key == "spo2":
        return (
            f'<path d="M10 2.0 C10 2.0 4 8.8 4 12.8 C4 16.2 6.7 18.2 10 18.2 C13.3 18.2 16 16.2 16 12.8 '
            f'C16 8.8 10 2.0 10 2.0 Z" fill="{accent}"/>'
            f'<circle cx="8" cy="12.6" r="2.1" fill="#E6FBFF"/>'
        )
    if key == "stress":
        return (
            f'<path d="M2 12 L5.5 12 L7.5 4.8 L10 15.6 L12.5 7.8 L14.5 12 L18 12" '
            f'fill="none" stroke="{accent}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if key == "battery":
        return (
            f'<rect x="2" y="5" width="14" height="10" rx="2" fill="none" stroke="{accent}" stroke-width="2.0"/>'
            f'<rect x="16.5" y="8" width="2" height="4" rx="0.8" fill="{accent}"/>'
            f'<rect x="4.6" y="7.6" width="8.4" height="4.8" rx="1" fill="{accent}"/>'
        )
    if key == "readiness":
        return (
            f'<path d="M10 2 L17 4.8 L16.2 11.5 C15.8 14.8 13.2 17 10 18.2 C6.8 17 4.2 14.8 3.8 11.5 L3 4.8 Z" '
            f'fill="none" stroke="{accent}" stroke-width="2.0" stroke-linejoin="round"/>'
            f'<polygon points="10.8,5.4 7.4,10.8 10.1,10.8 9.2,14.8 12.6,9.4 9.9,9.4" fill="{accent}"/>'
        )
    if key == "sleep":
        return (
            f'<path d="M13.5 3.0 A6.9 6.9 0 1 0 16.9 13.8 A5.4 5.4 0 1 1 13.5 3.0 Z" fill="{accent}"/>'
            f'<circle cx="15.2" cy="5.8" r="1.2" fill="#D4EBFF"/>'
        )
    if key == "pai":
        return (
            f'<circle cx="10" cy="10" r="6.8" fill="none" stroke="#3A3F47" stroke-width="2.5"/>'
            f'<path d="M10 3.2 A6.8 6.8 0 1 1 4.2 13.5" fill="none" stroke="{accent}" stroke-width="2.7" stroke-linecap="round"/>'
            f'<circle cx="10" cy="10" r="2.2" fill="{accent}"/>'
        )
    if key == "weather":
        return (
            f'<circle cx="9" cy="9" r="3.8" fill="{accent}"/>'
            f'<line x1="9" y1="2.2" x2="9" y2="4" stroke="{accent}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<line x1="3.8" y1="4.8" x2="5.1" y2="6.1" stroke="{accent}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<line x1="2.2" y1="9" x2="4" y2="9" stroke="{accent}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<path d="M7.5 16.5 L15 16.5 A2.8 2.8 0 0 0 15.2 11 A3.8 3.8 0 0 0 8 11.4 A2.6 2.6 0 0 0 7.5 16.5 Z" fill="#E6ECF2"/>'
        )
    if key == "cal":
        return (
            f'<path d="M10.5 2.0 C10.5 2.0 16 6.4 16 11.4 C16 15.2 13.3 18 10 18 '
            f'C6.7 18 4 15.2 4 11.4 C4 9.2 5.3 7.2 6.8 6.2 C6.6 8 7.5 9.1 8.4 9.1 '
            f'C7.8 6.6 9.1 3.8 10.5 2.0 Z" fill="{accent}"/>'
            f'<path d="M10 15.6 C11.4 15.6 12.4 14.5 12.4 13.1 C12.4 11.7 10.8 10.3 10.2 9.6 '
            f'C9.2 10.8 7.8 11.8 7.8 13.2 C7.8 14.5 8.7 15.6 10 15.6 Z" fill="#FFE0B2"/>'
        )
    if key == "distance":
        return (
            f'<path d="M10 2.0 C6.6 2.0 4 4.6 4 8 C4 12.2 10 18 10 18 C10 18 16 12.2 16 8 '
            f'C16 4.6 13.4 2.0 10 2.0 Z" fill="{accent}"/>'
            f'<circle cx="10" cy="8" r="2.6" fill="{BG_HEX}"/>'
        )
    return ""


def render_slot_assets():
    """Generate opaque premixed digits, units, icons, labels, click overlays, and edit previews for all 4 slots."""
    data_dir = ASSETS / "data"
    icon_dir = ASSETS / "icons"
    lbl_dir = ASSETS / "labels"
    edit_dir = ASSETS / "edit"
    for d in (data_dir, icon_dir, lbl_dir, edit_dir):
        ensure_dir(d)

    # Large slot numeric digits (17x28, Montserrat-Bold, opaque on #111214)
    for d in range(10):
        render_text_tile(str(d), 17, 28, FONT_GEO_BOLD, 25, TEXT_WHITE, BG_RGB, y_offset=-1).save(data_dir / f"{d}.png")
    render_text_tile("-", 11, 28, FONT_GEO_BOLD, 25, TEXT_WHITE, BG_RGB, y_offset=-2).save(data_dir / "minus.png")
    render_text_tile(".", 7, 28, FONT_GEO_BOLD, 25, TEXT_WHITE, BG_RGB, y_offset=-1).save(data_dir / "dot.png")
    render_text_tile(":", 9, 28, FONT_GEO_BOLD, 24, (102, 178, 255), BG_RGB, y_offset=-2).save(data_dir / "colon.png")
    render_text_tile("--", 30, 28, FONT_GEO_BOLD, 22, (112, 118, 128), BG_RGB, y_offset=-2).save(data_dir / "invalid.png")

    # Compact crisp units (opaque on #111214)
    unit_specs = {
        "bpm":  ("bpm",  30, FONT_GEO_BOLD, 12, TEXT_UNIT, 5, 0),
        "pct":  ("%",    16, FONT_GEO_BOLD, 15, TEXT_UNIT, 3, 0),
        "degc": ("°C",   22, FONT_GEO_BOLD, 14, TEXT_UNIT, 2, 0),
        "kcal": ("cal",  24, FONT_GEO_BOLD, 12, TEXT_UNIT, 5, 0),
        "km":   ("km",   24, FONT_GEO_BOLD, 13, TEXT_UNIT, 4, 0),
        "fen":  ("分",   18, FONT_CJK_BOLD, 14, TEXT_UNIT, 3, 3),
    }
    for ukey, (utxt, uw, ufont, usize, ucol, uy, uidx) in unit_specs.items():
        render_text_tile(utxt, uw, 28, ufont, usize, ucol, BG_RGB, y_offset=uy, align="left", x_offset=1, font_index=uidx).save(data_dir / f"u_{ukey}.png")

    # Transparent click overlays for IMG_CLICK
    Image.new("RGBA", (96, 76), (0, 0, 0, 0)).save(ASSETS / "click_v.png")
    Image.new("RGBA", (140, 30), (0, 0, 0, 0)).save(ASSETS / "click_h.png")

    # 10 icons (24x22 opaque on #111214), 10 labels (92x18 opaque on #111214), and vertical + horizontal edit previews
    for item in ITEMS:
        key = item["key"]
        accent = item["accent"]
        label = item["label"]

        # Icon (24x22)
        ic_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="24" height="22" viewBox="0 0 24 22">
  <rect width="24" height="22" fill="{BG_HEX}"/>
  <g transform="translate(2, 1)">{icon_svg_path(key, accent)}</g>
</svg>'''
        ic_img = svg_to_pil(ic_svg, 24, 22, bg_rgb=BG_RGB)
        ic_img.save(icon_dir / f"{key}.png")

        # Label (68x18 — compact width stays 100% inside inner bezel ring)
        lbl_img = render_text_tile(label, 68, 18, FONT_CJK_BOLD, 14, TEXT_LABEL, BG_RGB, y_offset=-1, font_index=3)
        lbl_img.save(lbl_dir / f"{key}.png")

        # Vertical Edit Preview (96x76) for Bottom 3 radial slots
        pv_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="96" height="76" viewBox="0 0 96 76">
  <rect x="1" y="1" width="94" height="74" rx="12" fill="{BG_HEX}" stroke="{accent}" stroke-width="1.6"/>
</svg>'''
        pv = svg_to_pil(pv_svg, 96, 76, bg_rgb=BG_RGB)
        pv.paste(ic_img, (36, 4))
        sample_disp = item["sample"] + (item["unit"] if item["unit"] in ("%", "°C", "分") else "")
        val_t = render_text_tile(sample_disp, 88, 28, FONT_GEO_BOLD if item["unit"] != "分" else FONT_CJK_BOLD, 21, TEXT_WHITE, BG_RGB, y_offset=-1, font_index=3 if item["unit"] == "分" else 0)
        pv.paste(val_t, (4, 27))
        pv.paste(lbl_img, (14, 55))
        pv.save(edit_dir / f"prev_v_{key}.png")

        # Horizontal Edit Preview (140x30) for Porthole Bottom Slot 4
        ph_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="140" height="30" viewBox="0 0 140 30">
  <rect x="1" y="1" width="138" height="28" rx="12" fill="{BG_HEX}" stroke="{accent}" stroke-width="1.5"/>
</svg>'''
        ph = svg_to_pil(ph_svg, 140, 30, bg_rgb=BG_RGB)
        ph.paste(ic_img, (12, 4))
        htxt = f"{item['sample']} {item['unit']}".strip()
        hval = render_text_tile(htxt, 94, 24, FONT_GEO_BOLD if item["unit"] != "分" else FONT_CJK_BOLD, 18, TEXT_WHITE, BG_RGB, y_offset=-1, align="left", x_offset=2, font_index=3 if item["unit"] == "分" else 0)
        ph.paste(hval, (40, 3))
        ph.save(edit_dir / f"prev_h_{key}.png")

    # Edit mode masks & selection frames
    Image.new("RGBA", (480, 480), (0, 0, 0, 175)).save(edit_dir / "mask100.png")
    Image.new("RGBA", (480, 480), (0, 0, 0, 85)).save(edit_dir / "mask70.png")

    # Vertical slot frames (96x76)
    svg_to_pil('<svg xmlns="http://www.w3.org/2000/svg" width="96" height="76"><rect x="1.5" y="1.5" width="93" height="73" rx="12" fill="none" stroke="#00D8FF" stroke-width="3"/></svg>', 96, 76).save(edit_dir / "sel_v.png")
    svg_to_pil('<svg xmlns="http://www.w3.org/2000/svg" width="96" height="76"><rect x="1.5" y="1.5" width="93" height="73" rx="12" fill="none" stroke="#8C94A0" stroke-width="1.8" stroke-dasharray="5 4"/></svg>', 96, 76).save(edit_dir / "unsel_v.png")

    # Horizontal slot frames (140x30)
    svg_to_pil('<svg xmlns="http://www.w3.org/2000/svg" width="140" height="30"><rect x="1.5" y="1.5" width="137" height="27" rx="12" fill="none" stroke="#00D8FF" stroke-width="2.8"/></svg>', 140, 30).save(edit_dir / "sel_h.png")
    svg_to_pil('<svg xmlns="http://www.w3.org/2000/svg" width="140" height="30"><rect x="1.5" y="1.5" width="137" height="27" rx="12" fill="none" stroke="#8C94A0" stroke-width="1.6" stroke-dasharray="5 4"/></svg>', 140, 30).save(edit_dir / "unsel_h.png")

    # Tips pill background (156x34)
    svg_to_pil('<svg xmlns="http://www.w3.org/2000/svg" width="156" height="34"><rect x="1" y="1" width="154" height="32" rx="16" fill="#17191C" stroke="#00D8FF" stroke-width="1.6"/></svg>', 156, 34).save(edit_dir / "tips_bg.png")


def compose_preview():
    """Composite exact 1:1 480x480 watchface preview + 10-card inspection sheet."""
    canvas = Image.open(ASSETS / "bg.png").convert("RGBA")

    # Independent split layers
    hero = Image.open(ASSETS / "hero_husky.png").convert("RGBA")
    canvas.alpha_composite(hero, (131, 137))
    canvas.alpha_composite(Image.open(ASSETS / "lightbar_left.png").convert("RGBA"), (22, 124))
    canvas.alpha_composite(Image.open(ASSETS / "lightbar_right.png").convert("RGBA"), (362, 124))
    canvas.alpha_composite(Image.open(ASSETS / "porthole_arcs.png").convert("RGBA"), (118, 124))

    # Top Date: 12月26日 週六 (y=34)
    x = 156
    for fname in ("1.png", "2.png", "month.png", "2.png", "6.png", "day.png"):
        tile = Image.open(ASSETS / "date" / fname)
        canvas.paste(tile, (x, 34))
        x += tile.width + 1
    canvas.paste(Image.open(ASSETS / "week" / "5.png"), (x + 8, 34))

    # Top Giant Time: 10:42 AM :35 (y=60)
    canvas.paste(Image.open(ASSETS / "time" / "1.png"), (114, 60))
    canvas.paste(Image.open(ASSETS / "time" / "0.png"), (160, 60))
    canvas.paste(Image.open(ASSETS / "time" / "colon.png"), (206, 60))
    canvas.paste(Image.open(ASSETS / "time" / "4.png"), (224, 60))
    canvas.paste(Image.open(ASSETS / "time" / "2.png"), (270, 60))
    canvas.paste(Image.open(ASSETS / "time" / "am.png"), (326, 62))
    canvas.paste(Image.open(ASSETS / "time" / "scolon.png"), (320, 86))
    canvas.paste(Image.open(ASSETS / "time" / "s3.png"), (331, 86))
    canvas.paste(Image.open(ASSETS / "time" / "s5.png"), (353, 86))

    # Helper to draw digits + optional unit centered in a box
    def draw_val(bx, by, bw, digits, unit_file):
        dw = len(digits) * 18 - 1
        uw = Image.open(ASSETS / "data" / f"{unit_file}.png").width if unit_file else 0
        tw = dw + (1 + uw if uw else 0)
        vx = bx + (bw - tw) // 2
        for d in digits:
            canvas.paste(Image.open(ASSETS / "data" / f"{d}.png"), (vx, by))
            vx += 18
        if unit_file:
            canvas.paste(Image.open(ASSETS / "data" / f"{unit_file}.png"), (vx, by))

    # Slot 4 (Porthole Bottom Pill, x=170, y=318, w=140, h=30): BATTERY 88%
    canvas.paste(Image.open(ASSETS / "icons" / "battery.png"), (194, 322))
    draw_val(218, 319, 76, ["8", "8"], "u_pct")

    # Slot 1 (Bottom-Left, x=88, y=338, w=96, h=76): HEART 78 bpm
    canvas.paste(Image.open(ASSETS / "icons" / "heart.png"), (88 + 36, 340))
    draw_val(88, 364, 96, ["7", "8"], "u_bpm")
    canvas.paste(Image.open(ASSETS / "labels" / "heart.png"), (88 + 14, 394))

    # Slot 2 (Bottom-Center, x=192, y=366, w=96, h=76): SPO2 99 %
    canvas.paste(Image.open(ASSETS / "icons" / "spo2.png"), (192 + 36, 368))
    draw_val(192, 392, 96, ["9", "9"], "u_pct")
    canvas.paste(Image.open(ASSETS / "labels" / "spo2.png"), (192 + 14, 422))

    # Slot 3 (Bottom-Right, x=296, y=338, w=96, h=76): STRESS 32
    canvas.paste(Image.open(ASSETS / "icons" / "stress.png"), (296 + 36, 340))
    draw_val(296, 364, 96, ["3", "2"], None)
    canvas.paste(Image.open(ASSETS / "labels" / "stress.png"), (296 + 14, 394))

    # Apply circular bezel mask for realistic Amazfit Balance preview
    mask = Image.new("L", (480, 480), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 479, 479), fill=255)
    out = Image.new("RGBA", (480, 480), (0, 0, 0, 0))
    out.paste(canvas, (0, 0), mask)
    out.save(ROOT / "preview_480.png")

    # Watchface icon (192x192)
    out.resize((192, 192), Image.Resampling.LANCZOS).save(ASSETS / "icon.png")

    # 10-card inspection sheet (2x5 vertical edit previews)
    sheet = Image.new("RGB", (5 * 108 + 12, 2 * 88 + 12), BG_RGB)
    for idx, item in enumerate(ITEMS):
        col = idx % 5
        row = idx // 5
        card = Image.open(ASSETS / "edit" / f"prev_v_{item['key']}.png")
        sheet.paste(card, (12 + col * 108, 12 + row * 88))
    sheet.save(ROOT / "preview_10_slots.png")


def main():
    ensure_dir(ASSETS)
    render_bg()
    render_hero_husky()
    render_side_lightbars()
    render_porthole_arcs()
    render_time_and_date_assets()
    render_slot_assets()
    compose_preview()
    print("Husky Fire & EMT assets and previews generated successfully!")


if __name__ == "__main__":
    main()
