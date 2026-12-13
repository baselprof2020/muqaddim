"""Scene rendering for muqaddim — designed 1080x1920 frames with Pillow.

Arabic text is shaped natively via libraqm/HarfBuzz when Pillow provides
it, otherwise via arabic-reshaper + python-bidi (the same approach as the
sister project bitaqa). The bundled Cairo font (SIL OFL 1.1) is used, so
no font setup is needed.
"""

from __future__ import annotations

import io
from dataclasses import dataclass
from importlib import resources

import arabic_reshaper
from bidi.algorithm import get_display
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

_HAS_RAQM = features.check("raqm")
_TEXT_KWARGS = {"direction": "rtl", "language": "ar"} if _HAS_RAQM else {}

__all__ = ["THEMES", "Theme", "DEFAULT_SIZE", "render_scene", "shape_text"]

#: Default vertical video size (Facebook Reels / TikTok / WhatsApp).
DEFAULT_SIZE = (1080, 1920)


@dataclass(frozen=True)
class Theme:
    """A colour theme (all colours are RGB tuples)."""

    top: tuple
    bottom: tuple
    text: tuple
    subtitle: tuple
    accent: tuple


#: Built-in themes: vertical gradient background + text/accent colours.
THEMES = {
    "midnight": Theme(
        top=(10, 15, 38), bottom=(27, 42, 82),
        text=(245, 214, 123), subtitle=(232, 227, 213),
        accent=(212, 175, 55),
    ),
    "teal": Theme(
        top=(4, 47, 46), bottom=(10, 104, 98),
        text=(247, 243, 232), subtitle=(217, 232, 226),
        accent=(123, 211, 192),
    ),
    "sunset": Theme(
        top=(59, 17, 85), bottom=(232, 93, 61),
        text=(255, 255, 255), subtitle=(255, 236, 220),
        accent=(255, 209, 102),
    ),
    "sand": Theme(
        top=(247, 234, 210), bottom=(236, 217, 184),
        text=(74, 50, 32), subtitle=(107, 79, 53),
        accent=(176, 125, 60),
    ),
}


def shape_text(text: str) -> str:
    """Prepare Arabic text for display (native raqm, else reshaper+bidi)."""
    if _HAS_RAQM:
        return text
    return get_display(arabic_reshaper.reshape(text))


def _font_bytes() -> bytes:
    return resources.files("muqaddim").joinpath(
        "assets", "Cairo.ttf").read_bytes()


def _load_font(size: int, weight: int = 700) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(io.BytesIO(_font_bytes()), size)
    try:
        axes = font.get_variation_axes()
        values = [axis["default"] for axis in axes]
        for i, axis in enumerate(axes):
            if axis["name"] in (b"Weight", "Weight"):
                values[i] = weight
        font.set_variation_by_axes(values)
    except Exception:
        pass
    return font


def _wrap(draw, text, font, max_width) -> list:
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            continue
        current = words[0]
        for word in words[1:]:
            candidate = f"{current} {word}"
            if draw.textlength(shape_text(candidate), font=font) <= max_width:
                current = candidate
            else:
                lines.append(shape_text(current))
                current = word
        lines.append(shape_text(current))
    return lines


def _fit(draw, text, max_width, max_height, start_size, weight=700):
    size = start_size
    while True:
        font = _load_font(size, weight)
        lines = _wrap(draw, text, font, max_width)
        advance = int(size * 1.55)
        if len(lines) * advance <= max_height or size <= 20:
            return font, lines, size, advance
        size = max(20, size - 4)


def _gradient(size, top, bottom) -> Image.Image:
    width, height = size
    img = Image.new("RGB", size)
    draw = ImageDraw.Draw(img)
    for y in range(height):
        ratio = y / max(height - 1, 1)
        color = tuple(round(top[i] + (bottom[i] - top[i]) * ratio)
                      for i in range(3))
        draw.line([(0, y), (width, y)], fill=color)
    return img


def _decorate(img: Image.Image, theme: Theme) -> Image.Image:
    width, height = img.size
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    r = int(width * 0.34)
    draw.ellipse([-r // 2, -r // 2, r, r], fill=theme.accent + (26,))
    draw.ellipse([width - r, height - r, width + r // 2, height + r // 2],
                 fill=theme.accent + (26,))
    r2 = int(width * 0.17)
    draw.ellipse([width - r2, int(height * 0.30) - r2 // 2,
                  width + r2 // 2, int(height * 0.30) + r2],
                 fill=theme.accent + (18,))
    overlay = overlay.filter(ImageFilter.GaussianBlur(radius=width * 0.03))
    return Image.alpha_composite(img.convert("RGBA"), overlay)


def _draw_centered(draw, cx, y, lines, font, fill, advance):
    for line in lines:
        draw.text((cx, y), line, font=font, fill=fill, anchor="ma",
                  **_TEXT_KWARGS)
        y += advance
    return y


def render_scene(scene, business: str, *, theme: str = "teal",
                 size=DEFAULT_SIZE, footer: str = None,
                 index: int = 0, total: int = 1) -> Image.Image:
    """Render one scene frame as an RGB ``PIL.Image``.

    Layout: business branding at the top, the big headline in the middle,
    the narration as a burned-in caption box near the bottom, an optional
    footer line (e.g. address/phone on the final scene) and progress dots.
    """
    if theme not in THEMES:
        raise ValueError(
            f"unknown theme {theme!r}; choose from {sorted(THEMES)}")
    colors = THEMES[theme]
    width, height = size
    cx = width // 2
    u = width / 1080.0  # scale unit relative to the reference width

    img = _decorate(_gradient(size, colors.top, colors.bottom), colors)
    draw = ImageDraw.Draw(img, "RGBA")

    # --- business branding (top) ---
    brand_font, brand_lines, brand_size, brand_adv = _fit(
        draw, business, int(width * 0.84), int(150 * u), int(64 * u), 800)
    y = int(height * 0.055)
    y = _draw_centered(draw, cx, y, brand_lines, brand_font,
                       colors.subtitle, brand_adv)
    line_w = int(width * 0.16)
    line_h = max(4, int(8 * u))
    draw.rounded_rectangle(
        [cx - line_w // 2, y + int(10 * u),
         cx + line_w // 2, y + int(10 * u) + line_h],
        radius=line_h // 2, fill=colors.accent + (255,))

    # --- headline (middle) ---
    head_font, head_lines, head_size, head_adv = _fit(
        draw, scene.headline, int(width * 0.86), int(height * 0.34),
        int(118 * u), 800)
    head_h = len(head_lines) * head_adv
    head_y = int(height * 0.40) - head_h // 2
    _draw_centered(draw, cx, head_y, head_lines, head_font,
                   colors.text, head_adv)

    # --- footer (address / phone, usually final scene) ---
    if footer:
        foot_font, foot_lines, _, foot_adv = _fit(
            draw, footer, int(width * 0.84), int(220 * u), int(56 * u), 600)
        _draw_centered(draw, cx, int(height * 0.585), foot_lines,
                       foot_font, colors.subtitle, foot_adv)

    # --- burned-in caption box (narration) ---
    cap_font, cap_lines, cap_size, cap_adv = _fit(
        draw, scene.narration, int(width * 0.80), int(height * 0.16),
        int(52 * u), 600)
    cap_h = len(cap_lines) * cap_adv
    pad = int(34 * u)
    box_top = int(height * 0.80) - cap_h // 2 - pad
    box_bottom = int(height * 0.80) + cap_h // 2 + pad
    draw.rounded_rectangle(
        [int(width * 0.06), box_top, int(width * 0.94), box_bottom],
        radius=int(36 * u), fill=(0, 0, 0, 110))
    _draw_centered(draw, cx, int(height * 0.80) - cap_h // 2,
                   cap_lines, cap_font, (255, 255, 255), cap_adv)

    # --- progress dots ---
    if total > 1:
        dot_r = max(4, int(10 * u))
        gap = int(42 * u)
        total_w = gap * (total - 1)
        dot_y = int(height * 0.935)
        for i in range(total):
            dx = cx - total_w // 2 + i * gap
            fill = colors.accent + (255,) if i == index else (255, 255, 255, 90)
            draw.ellipse([dx - dot_r, dot_y - dot_r, dx + dot_r, dot_y + dot_r],
                         fill=fill)

    return img.convert("RGB")
