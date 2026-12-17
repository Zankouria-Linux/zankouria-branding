#!/usr/bin/env python3
"""Genera los previews de SDDM y del tema global desde exports propios.

Requiere Pillow (solo regeneración local; CI valida los PNG resultantes sin Pillow).
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
EXPORTS = ROOT / "exports"
PACKAGES = ROOT.parent / "packages/branding"


def render(
    out: Path,
    size: tuple[int, int],
    wallpaper: str,
    logo: str,
    panel: tuple[int, int, int, int],
    logo_width: int,
    fill: tuple[int, int, int, int],
    border: tuple[int, int, int, int],
) -> None:
    canvas = (
        Image.open(EXPORTS / wallpaper)
        .convert("RGB")
        .resize(size, Image.Resampling.LANCZOS)
        .convert("RGBA")
    )
    overlay = Image.new("RGBA", size, (0, 0, 0, 0))
    x, y, width, height = panel
    ImageDraw.Draw(overlay).rounded_rectangle(
        (x, y, x + width, y + height),
        radius=22,
        fill=fill,
        outline=border,
        width=2,
    )
    canvas = Image.alpha_composite(canvas, overlay)

    logo_image = Image.open(EXPORTS / logo).convert("RGBA")
    logo_height = round(logo_image.height * logo_width / logo_image.width)
    logo_image = logo_image.resize(
        (logo_width, logo_height), Image.Resampling.LANCZOS
    )
    canvas.alpha_composite(
        logo_image,
        (x + (width - logo_image.width) // 2, y + (height - logo_image.height) // 2),
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out, optimize=True)
    print("Preview:", out.relative_to(ROOT.parent))


def main() -> None:
    render(
        PACKAGES / "zankouria-branding/sddm/preview.png",
        (1280, 720),
        "wallpaper-dark-1920x1080.png",
        "logo-horizontal-512.png",
        (340, 235, 600, 250),
        420,
        (20, 18, 26, 185),
        (213, 215, 224, 70),
    )
    render(
        PACKAGES
        / "zankouria-kde-theme/look-and-feel/org.zankouria.desktop/contents/previews/preview.png",
        (600, 337),
        "wallpaper-dark-1920x1080.png",
        "logo-horizontal-256.png",
        (120, 95, 360, 147),
        248,
        (20, 18, 26, 180),
        (213, 215, 224, 70),
    )
    render(
        PACKAGES
        / "zankouria-kde-theme/look-and-feel/org.zankouria.light.desktop/contents/previews/preview.png",
        (600, 337),
        "wallpaper-light-1920x1080.png",
        "logo-mono-dark-1024.png",
        (120, 95, 360, 147),
        248,
        (240, 237, 242, 190),
        (48, 43, 56, 90),
    )


if __name__ == "__main__":
    main()
