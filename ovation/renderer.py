from __future__ import annotations
import warnings
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from ovation.config import Config, TierConfig


def _load_font(font_path: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    try:
        return ImageFont.truetype(font_path, size)
    except OSError:
        raise SystemExit(f"Font file not found: {font_path}")


def render_header(tier: TierConfig, config: Config) -> Image.Image:
    font = _load_font(config.font.path, config.header.font_size)
    # Draw horizontally on a transposed canvas, then rotate into position.
    # Unrotated size: (header.height wide x header.width tall) -> rotate 90 -> (header.width x header.height)
    tmp = Image.new("RGBA", (config.header.height, config.header.width), (0, 0, 0, 0))
    draw = ImageDraw.Draw(tmp)

    bbox = draw.textbbox((0, 0), tier.name, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = (config.header.height - text_w) // 2
    y = (config.header.width - text_h) // 2

    draw.text(
        (x, y),
        tier.name,
        font=font,
        fill=tier.color,
        stroke_width=config.header.outline_width,
        stroke_fill=config.header.outline_color,
    )
    return tmp.rotate(90, expand=True)


def render_patrons(tier: TierConfig, names: list[str], config: Config) -> Image.Image:
    font = _load_font(config.font.path, config.font.size)
    line_height = config.font.size + config.font.line_spacing
    height = len(names) * line_height + 2 * config.padding

    img = Image.new("RGBA", (config.column_width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    max_text_width = config.column_width - 2 * config.padding
    y = config.padding
    for name in names:
        text_width = draw.textlength(name, font=font)
        if text_width > max_text_width:
            warnings.warn(
                f"Patron name '{name}' ({text_width:.0f}px) exceeds available width "
                f"({max_text_width}px) and will be clipped. "
                "Increase column_width or reduce font size.",
                stacklevel=2,
            )
        draw.text(
            (config.padding, y),
            name,
            font=font,
            fill=config.font.color,
            stroke_width=config.font.outline_width,
            stroke_fill=config.font.outline_color,
        )
        y += line_height

    return img


def write_images(
    tier: TierConfig,
    names: list[str],
    config: Config,
    output_dir: Path,
) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    slug = tier.name.lower().replace(" ", "_")
    header_path = output_dir / f"{slug}_header.png"
    patrons_path = output_dir / f"{slug}_patrons.png"
    render_header(tier, config).save(header_path, format="PNG")
    render_patrons(tier, names, config).save(patrons_path, format="PNG")
    return header_path, patrons_path
