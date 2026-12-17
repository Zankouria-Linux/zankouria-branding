#!/usr/bin/env python3
"""Genera los fondos SVG originales del Sistema Visual Zankou.

Interpretación propia inspirada en la paleta canónica Zankou (cabello plateado,
vestimenta oscura, lavanda/violetas y carmesí/rosados). No se copia artwork
protegido de Neverness to Everness ni de otras distribuciones.

Los logos aprobados (symbol, logo-*, app-icon, installer, boot y sus PNG) son
activos congelados que este script no redibuja ni modifica.

Licencia de los recursos: CC BY-SA 4.0.
"""

from __future__ import annotations

from pathlib import Path

OUT = Path(__file__).resolve().parent

# Tokens canónicos del Sistema Visual Zankou (ver docs/ZANKOU_DESIGN_SYSTEM.md).
NIGHT_INK = "#14131B"
OBSIDIAN_PLUM = "#201D29"
RAISED_PLUM = "#2C2638"
PEARL = "#ECEAF2"
SILVER_MIST = "#B9B5C6"
LAVENDER_MIST = "#B6A6D0"
AMETHYST = "#75608F"
DEEP_VIOLET = "#493651"
CRIMSON = "#A92D4B"
SCARLET = "#C44260"
BLOSSOM = "#DCA8C2"
CANVAS = "#F4F1F7"
SURFACE = "#FFFFFF"
SURFACE_SECONDARY = "#ECE7F1"
PRIMARY_TEXT = "#211D29"
SECONDARY_TEXT = "#62596E"
BORDER = "#D7D0E1"


def wallpaper_defs(variant: str) -> str:
    light = variant == "light"
    if light:
        bg_stops = (
            f'<stop offset="0" stop-color="{CANVAS}"/>'
            f'<stop offset="0.52" stop-color="{SURFACE}"/>'
            f'<stop offset="1" stop-color="{SURFACE_SECONDARY}"/>'
        )
        strand_stops = (
            f'<stop offset="0" stop-color="{SURFACE}"/>'
            f'<stop offset="0.55" stop-color="{SILVER_MIST}"/>'
            f'<stop offset="1" stop-color="{LAVENDER_MIST}"/>'
        )
        panel_stops = (
            f'<stop offset="0" stop-color="{LAVENDER_MIST}"/>'
            f'<stop offset="1" stop-color="{SURFACE_SECONDARY}"/>'
        )
    elif variant == "alt":
        bg_stops = (
            f'<stop offset="0" stop-color="{OBSIDIAN_PLUM}"/>'
            f'<stop offset="0.5" stop-color="{NIGHT_INK}"/>'
            f'<stop offset="1" stop-color="{DEEP_VIOLET}"/>'
        )
        strand_stops = (
            f'<stop offset="0" stop-color="{PEARL}"/>'
            f'<stop offset="0.5" stop-color="{SILVER_MIST}"/>'
            f'<stop offset="1" stop-color="{LAVENDER_MIST}"/>'
        )
        panel_stops = (
            f'<stop offset="0" stop-color="{RAISED_PLUM}"/>'
            f'<stop offset="1" stop-color="{OBSIDIAN_PLUM}"/>'
        )
    else:
        bg_stops = (
            f'<stop offset="0" stop-color="{NIGHT_INK}"/>'
            f'<stop offset="0.52" stop-color="{OBSIDIAN_PLUM}"/>'
            f'<stop offset="1" stop-color="{NIGHT_INK}"/>'
        )
        strand_stops = (
            f'<stop offset="0" stop-color="{PEARL}"/>'
            f'<stop offset="0.5" stop-color="{SILVER_MIST}"/>'
            f'<stop offset="1" stop-color="{LAVENDER_MIST}"/>'
        )
        panel_stops = (
            f'<stop offset="0" stop-color="{RAISED_PLUM}"/>'
            f'<stop offset="1" stop-color="{OBSIDIAN_PLUM}"/>'
        )
    return f"""
<defs>
  <linearGradient id="zbg" x1="0" y1="0" x2="1" y2="1">{bg_stops}</linearGradient>
  <linearGradient id="zstrand" x1="0" y1="0" x2="1" y2="1">{strand_stops}</linearGradient>
  <linearGradient id="zpanel" x1="0" y1="0" x2="1" y2="1">{panel_stops}</linearGradient>
  <linearGradient id="zcrimson" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{SCARLET}"/>
    <stop offset="1" stop-color="{CRIMSON}"/>
  </linearGradient>
  <radialGradient id="zglowv" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{AMETHYST}" stop-opacity="0.55"/>
    <stop offset="1" stop-color="{AMETHYST}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="zglowc" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{CRIMSON}" stop-opacity="0.45"/>
    <stop offset="1" stop-color="{CRIMSON}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="zglowb" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{BLOSSOM}" stop-opacity="0.32"/>
    <stop offset="1" stop-color="{BLOSSOM}" stop-opacity="0"/>
  </radialGradient>
</defs>"""


def hair_ribbons(width: int, height: int, light: bool, opacity: float) -> str:
    w, h = width, height
    stroke = "url(#zstrand)"
    halo = SILVER_MIST if light else LAVENDER_MIST
    return f"""
<g fill="none" stroke-linecap="round">
  <path d="M {w*0.98:.0f} {h*0.06:.0f} C {w*0.82:.0f} {h*0.07:.0f}, {w*0.73:.0f} {h*0.23:.0f}, {w*0.59:.0f} {h*0.38:.0f} S {w*0.34:.0f} {h*0.72:.0f}, {w*0.02:.0f} {h*0.63:.0f}"
        stroke="{halo}" stroke-width="{min(w, h)*0.036:.0f}" opacity="{0.10*opacity:.2f}"/>
  <path d="M {w*0.98:.0f} {h*0.06:.0f} C {w*0.82:.0f} {h*0.07:.0f}, {w*0.73:.0f} {h*0.23:.0f}, {w*0.59:.0f} {h*0.38:.0f} S {w*0.34:.0f} {h*0.72:.0f}, {w*0.02:.0f} {h*0.63:.0f}"
        stroke="{stroke}" stroke-width="{min(w, h)*0.009:.0f}" opacity="{0.42*opacity:.2f}"/>
  <path d="M {w*0.96:.0f} {h*0.11:.0f} C {w*0.80:.0f} {h*0.14:.0f}, {w*0.72:.0f} {h*0.29:.0f}, {w*0.58:.0f} {h*0.45:.0f} S {w*0.33:.0f} {h*0.79:.0f}, {w*0.03:.0f} {h*0.72:.0f}"
        stroke="{stroke}" stroke-width="{min(w, h)*0.0045:.0f}" opacity="{0.34*opacity:.2f}"/>
  <path d="M {w*0.92:.0f} {h*0.02:.0f} C {w*0.79:.0f} {h*0.10:.0f}, {w*0.68:.0f} {h*0.21:.0f}, {w*0.55:.0f} {h*0.31:.0f} S {w*0.29:.0f} {h*0.58:.0f}, {w*0.11:.0f} {h*0.50:.0f}"
        stroke="{LAVENDER_MIST}" stroke-width="{min(w, h)*0.003:.0f}" opacity="{0.26*opacity:.2f}"/>
  <path d="M {w*0.89:.0f} {h*0.17:.0f} C {w*0.76:.0f} {h*0.24:.0f}, {w*0.67:.0f} {h*0.36:.0f}, {w*0.55:.0f} {h*0.52:.0f} S {w*0.36:.0f} {h*0.84:.0f}, {w*0.15:.0f} {h*0.87:.0f}"
        stroke="{stroke}" stroke-width="{min(w, h)*0.0025:.0f}" opacity="{0.22*opacity:.2f}"/>
</g>"""


def diamond_lattice(
    cx: float, cy: float, size: float, light: bool, opacity: float
) -> str:
    stroke_outer = AMETHYST if not light else LAVENDER_MIST
    stroke_inner = LAVENDER_MIST if not light else AMETHYST
    accent = CRIMSON if not light else CRIMSON
    half = size / 2
    return f"""
<g fill="none">
  <rect x="{cx-half:.0f}" y="{cy-half:.0f}" width="{size:.0f}" height="{size:.0f}"
        transform="rotate(45 {cx:.0f} {cy:.0f})" stroke="{stroke_outer}"
        stroke-width="{size*0.006:.1f}" opacity="{0.42*opacity:.2f}"/>
  <rect x="{cx-half*0.72:.0f}" y="{cy-half*0.72:.0f}" width="{size*0.72:.0f}" height="{size*0.72:.0f}"
        transform="rotate(45 {cx:.0f} {cy:.0f})" stroke="{stroke_inner}"
        stroke-width="{size*0.004:.1f}" opacity="{0.38*opacity:.2f}"/>
  <rect x="{cx-half*0.44:.0f}" y="{cy-half*0.44:.0f}" width="{size*0.44:.0f}" height="{size*0.44:.0f}"
        transform="rotate(45 {cx:.0f} {cy:.0f})" stroke="{BLOSSOM if not light else CRIMSON}"
        stroke-width="{size*0.003:.1f}" opacity="{0.34*opacity:.2f}"/>
  <line x1="{cx:.0f}" y1="{cy-size*0.78:.0f}" x2="{cx:.0f}" y2="{cy+size*0.78:.0f}"
        stroke="{accent}" stroke-width="{size*0.0025:.1f}" opacity="{0.18*opacity:.2f}"/>
  <line x1="{cx-size*0.78:.0f}" y1="{cy:.0f}" x2="{cx+size*0.78:.0f}" y2="{cy:.0f}"
        stroke="{stroke_inner}" stroke-width="{size*0.0025:.1f}" opacity="{0.18*opacity:.2f}"/>
</g>"""


def tailored_panels(width: int, height: int, light: bool, opacity: float) -> str:
    w, h = width, height
    fill_a = f"url(#zpanel)"
    line_a = LAVENDER_MIST if not light else AMETHYST
    line_b = AMETHYST if not light else DEEP_VIOLET
    fill_b = f'fill="{DEEP_VIOLET}"' if not light else f'fill="{LAVENDER_MIST}"'
    return f"""
<g>
  <polygon points="{w*0.55:.0f},{h*1.04:.0f} {w*0.70:.0f},{h*0.54:.0f} {w*0.83:.0f},{h*0.61:.0f} {w*1.03:.0f},{h*0.93:.0f} {w*1.03:.0f},{h*1.04:.0f}"
           fill="{fill_a}" opacity="{0.86*opacity:.2f}"/>
  <polygon points="{w*0.70:.0f},{h*0.54:.0f} {w*0.83:.0f},{h*0.61:.0f} {w*0.74:.0f},{h*1.04:.0f} {w*0.63:.0f},{h*1.04:.0f}"
           {fill_b} opacity="{0.36*opacity:.2f}"/>
  <path d="M {w*0.70:.0f} {h*0.54:.0f} L {w*0.63:.0f} {h*1.04:.0f}"
        stroke="{line_a}" stroke-width="{min(w, h)*0.0018:.1f}" opacity="{0.38*opacity:.2f}"/>
  <path d="M {w*0.83:.0f} {h*0.61:.0f} L {w*0.74:.0f} {h*1.04:.0f}"
        stroke="{line_b}" stroke-width="{min(w, h)*0.0014:.1f}" opacity="{0.46*opacity:.2f}"/>
  <path d="M {w*0.70:.0f} {h*0.54:.0f} L {w*0.83:.0f} {h*0.61:.0f}"
        stroke="{line_a}" stroke-width="{min(w, h)*0.0014:.1f}" opacity="{0.34*opacity:.2f}"/>
  <path d="M {w*0.63:.0f} {h*1.04:.0f} L {w*0.55:.0f} {h*1.04:.0f}"
        stroke="{SCARLET if not light else CRIMSON}" stroke-width="{min(w, h)*0.0022:.1f}" opacity="{0.42*opacity:.2f}"/>
</g>"""


def crimson_ribbon(width: int, height: int, opacity: float) -> str:
    w, h = width, height
    return f"""
<g fill="none" stroke-linecap="round">
  <path d="M {w*0.66:.0f} {h*0.09:.0f} C {w*0.78:.0f} {h*0.23:.0f}, {w*0.73:.0f} {h*0.43:.0f}, {w*0.88:.0f} {h*0.57:.0f} S {w*0.95:.0f} {h*0.83:.0f}, {w*0.78:.0f} {h*1.01:.0f}"
        stroke="url(#zcrimson)" stroke-width="{min(w, h)*0.013:.0f}" opacity="{0.82*opacity:.2f}"/>
  <path d="M {w*0.69:.0f} {h*0.10:.0f} C {w*0.80:.0f} {h*0.25:.0f}, {w*0.76:.0f} {h*0.44:.0f}, {w*0.91:.0f} {h*0.58:.0f}"
        stroke="{BLOSSOM}" stroke-width="{min(w, h)*0.0022:.0f}" opacity="{0.45*opacity:.2f}"/>
  <path d="M {w*0.60:.0f} {h*0.18:.0f} C {w*0.72:.0f} {h*0.31:.0f}, {w*0.80:.0f} {h*0.48:.0f}, {w*0.93:.0f} {h*0.68:.0f}"
        stroke="{SCARLET}" stroke-width="{min(w, h)*0.002:.0f}" opacity="{0.30*opacity:.2f}"/>
</g>"""


def blossom_petals(width: int, height: int, light: bool, opacity: float) -> str:
    w, h = width, height
    petal = BLOSSOM if not light else CRIMSON
    secondary = PEARL if not light else SURFACE
    r = min(w, h) * 0.0065
    dots = [
        (0.67, 0.12, 0.8), (0.72, 0.29, 0.55), (0.86, 0.55, 0.75),
        (0.91, 0.72, 0.5), (0.79, 0.93, 0.65),
    ]
    out = []
    for x, y, o in dots:
        cx, cy = w * x, h * y
        out.append(
            f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{r:.0f}" ry="{r*0.58:.0f}" '
            f'transform="rotate(-28 {cx:.0f} {cy:.0f})" fill="{petal}" opacity="{o*opacity:.2f}"/>'
        )
    for x, y in ((0.64, 0.21), (0.77, 0.45), (0.89, 0.81), (0.25, 0.42)):
        out.append(
            f'<circle cx="{w*x:.0f}" cy="{h*y:.0f}" r="{r*0.42:.0f}" fill="{secondary}" opacity="{0.5*opacity:.2f}"/>'
        )
    return "<g>" + "".join(out) + "</g>"


def wallpaper(width: int, height: int, variant: str = "dark") -> str:
    light = variant == "light"
    minimal = variant == "minimal"
    alt = variant == "alt"
    w, h = width, height
    m = min(w, h)
    defs = wallpaper_defs(variant)

    if light:
        glows = f"""
  <circle cx="{w*0.78:.0f}" cy="{h*0.34:.0f}" r="{m*0.52:.0f}" fill="url(#zglowv)" opacity="0.34"/>
  <circle cx="{w*0.58:.0f}" cy="{h*0.76:.0f}" r="{m*0.40:.0f}" fill="url(#zglowb)" opacity="0.42"/>
  <circle cx="{w*0.86:.0f}" cy="{h*0.68:.0f}" r="{m*0.30:.0f}" fill="url(#zglowc)" opacity="0.20"/>"""
    elif alt:
        glows = f"""
  <circle cx="{w*0.64:.0f}" cy="{h*0.42:.0f}" r="{m*0.58:.0f}" fill="url(#zglowv)" opacity="0.46"/>
  <circle cx="{w*0.72:.0f}" cy="{h*0.78:.0f}" r="{m*0.36:.0f}" fill="url(#zglowc)" opacity="0.34"/>
  <circle cx="{w*0.30:.0f}" cy="{h*0.24:.0f}" r="{m*0.30:.0f}" fill="url(#zglowb)" opacity="0.26"/>"""
    elif minimal:
        glows = f"""
  <circle cx="{w*0.82:.0f}" cy="{h*0.30:.0f}" r="{m*0.42:.0f}" fill="url(#zglowv)" opacity="0.22"/>"""
    else:
        glows = f"""
  <circle cx="{w*0.78:.0f}" cy="{h*0.36:.0f}" r="{m*0.56:.0f}" fill="url(#zglowv)" opacity="0.40"/>
  <circle cx="{w*0.62:.0f}" cy="{h*0.74:.0f}" r="{m*0.42:.0f}" fill="url(#zglowc)" opacity="0.30"/>
  <circle cx="{w*0.88:.0f}" cy="{h*0.82:.0f}" r="{m*0.30:.0f}" fill="url(#zglowb)" opacity="0.28"/>"""

    if minimal:
        body = f"""
<rect width="{w}" height="{h}" fill="url(#zbg)"/>
{glows}
<g fill="none" stroke-linecap="round">
  <path d="M {w*0.96:.0f} {h*0.14:.0f} C {w*0.80:.0f} {h*0.16:.0f}, {w*0.74:.0f} {h*0.32:.0f}, {w*0.62:.0f} {h*0.48:.0f} S {w*0.46:.0f} {h*0.78:.0f}, {w*0.24:.0f} {h*0.70:.0f}"
        stroke="url(#zstrand)" stroke-width="{m*0.0045:.0f}" opacity="0.38"/>
  <path d="M {w*0.92:.0f} {h*0.08:.0f} C {w*0.78:.0f} {h*0.14:.0f}, {w*0.71:.0f} {h*0.26:.0f}, {w*0.59:.0f} {h*0.40:.0f}"
        stroke="{LAVENDER_MIST}" stroke-width="{m*0.002:.0f}" opacity="0.24"/>
  <path d="M {w*0.84:.0f} {h*0.58:.0f} C {w*0.88:.0f} {h*0.66:.0f}, {w*0.88:.0f} {h*0.76:.0f}, {w*0.80:.0f} {h*0.84:.0f}"
        stroke="url(#zcrimson)" stroke-width="{m*0.008:.0f}" opacity="0.78"/>
</g>
<g fill="none">
  <rect x="{w*0.80-m*0.06:.0f}" y="{h*0.30-m*0.06:.0f}" width="{m*0.12:.0f}" height="{m*0.12:.0f}"
        transform="rotate(45 {w*0.80:.0f} {h*0.30:.0f})" stroke="{LAVENDER_MIST}" stroke-width="{m*0.0022:.0f}" opacity="0.34"/>
  <rect x="{w*0.80-m*0.032:.0f}" y="{h*0.30-m*0.032:.0f}" width="{m*0.064:.0f}" height="{m*0.064:.0f}"
        transform="rotate(45 {w*0.80:.0f} {h*0.30:.0f})" stroke="{AMETHYST}" stroke-width="{m*0.0018:.0f}" opacity="0.30"/>
</g>
<ellipse cx="{w*0.82:.0f}" cy="{h*0.60:.0f}" rx="{m*0.008:.0f}" ry="{m*0.0045:.0f}"
         transform="rotate(-28 {w*0.82:.0f} {h*0.60:.0f})" fill="{BLOSSOM}" opacity="0.72"/>
<circle cx="{w*0.73:.0f}" cy="{h*0.46:.0f}" r="{m*0.004:.0f}" fill="{PEARL}" opacity="0.38"/>"""

    elif alt:
        cx, cy = w * 0.66, h * 0.44
        body = f"""
<rect width="{w}" height="{h}" fill="url(#zbg)"/>
{glows}
<g>
  <polygon points="{cx:.0f},{h*0.06:.0f} {cx+m*0.20:.0f},{cy:.0f} {cx:.0f},{h*0.94:.0f} {cx-m*0.20:.0f},{cy:.0f}"
           fill="{DEEP_VIOLET}" opacity="0.55"/>
  <polygon points="{cx:.0f},{h*0.15:.0f} {cx+m*0.13:.0f},{cy:.0f} {cx:.0f},{h*0.85:.0f} {cx-m*0.13:.0f},{cy:.0f}"
           fill="{RAISED_PLUM}" opacity="0.70"/>
  <path d="M {cx:.0f} {h*0.06:.0f} L {cx:.0f} {h*0.94:.0f}"
        stroke="{LAVENDER_MIST}" stroke-width="{m*0.0018:.0f}" opacity="0.34"/>
  <path d="M {cx-m*0.20:.0f} {cy:.0f} L {cx+m*0.20:.0f} {cy:.0f}"
        stroke="{AMETHYST}" stroke-width="{m*0.0016:.0f}" opacity="0.42"/>
</g>
<g fill="none" stroke-linecap="round">
  <path d="M {w*0.02:.0f} {h*0.16:.0f} C {w*0.26:.0f} {h*0.14:.0f}, {w*0.38:.0f} {h*0.32:.0f}, {w*0.50:.0f} {h*0.48:.0f} S {w*0.72:.0f} {h*0.82:.0f}, {w*0.98:.0f} {h*0.72:.0f}"
        stroke="url(#zstrand)" stroke-width="{m*0.030:.0f}" opacity="0.09"/>
  <path d="M {w*0.02:.0f} {h*0.16:.0f} C {w*0.26:.0f} {h*0.14:.0f}, {w*0.38:.0f} {h*0.32:.0f}, {w*0.50:.0f} {h*0.48:.0f} S {w*0.72:.0f} {h*0.82:.0f}, {w*0.98:.0f} {h*0.72:.0f}"
        stroke="url(#zstrand)" stroke-width="{m*0.008:.0f}" opacity="0.42"/>
  <path d="M {w*0.04:.0f} {h*0.24:.0f} C {w*0.28:.0f} {h*0.22:.0f}, {w*0.40:.0f} {h*0.40:.0f}, {w*0.54:.0f} {h*0.56:.0f} S {w*0.74:.0f} {h*0.88:.0f}, {w*0.97:.0f} {h*0.80:.0f}"
        stroke="{LAVENDER_MIST}" stroke-width="{m*0.0026:.0f}" opacity="0.30"/>
  <path d="M {cx+m*0.06:.0f} {h*0.04:.0f} C {cx+m*0.17:.0f} {h*0.24:.0f}, {cx+m*0.08:.0f} {h*0.46:.0f}, {cx+m*0.19:.0f} {h*0.62:.0f} S {cx+m*0.12:.0f} {h*0.90:.0f}, {cx+m*0.02:.0f} {h*1.00:.0f}"
        stroke="url(#zcrimson)" stroke-width="{m*0.010:.0f}" opacity="0.80"/>
  <path d="M {cx-m*0.24:.0f} {h*0.30:.0f} C {cx-m*0.42:.0f} {h*0.42:.0f}, {cx-m*0.40:.0f} {h*0.62:.0f}, {cx-m*0.22:.0f} {h*0.78:.0f}"
        stroke="{AMETHYST}" stroke-width="{m*0.003:.0f}" opacity="0.42"/>
</g>
{diamond_lattice(cx, cy, m*0.34, False, 1.0)}
<g>
  <circle cx="{w*0.50:.0f}" cy="{h*0.18:.0f}" r="{m*0.006:.0f}" fill="{BLOSSOM}" opacity="0.78"/>
  <circle cx="{w*0.84:.0f}" cy="{h*0.26:.0f}" r="{m*0.0045:.0f}" fill="{BLOSSOM}" opacity="0.62"/>
  <circle cx="{w*0.78:.0f}" cy="{h*0.76:.0f}" r="{m*0.0055:.0f}" fill="{PEARL}" opacity="0.46"/>
  <ellipse cx="{w*0.36:.0f}" cy="{h*0.70:.0f}" rx="{m*0.010:.0f}" ry="{m*0.005:.0f}"
           transform="rotate(-28 {w*0.36:.0f} {h*0.70:.0f})" fill="{BLOSSOM}" opacity="0.55"/>
</g>"""

    else:
        body = f"""
<rect width="{w}" height="{h}" fill="url(#zbg)"/>
{glows}
{tailored_panels(w, h, light, 1.0 if not light else 0.55)}
{diamond_lattice(w*0.78, h*0.32, m*0.38, light, 1.0)}
{diamond_lattice(w*0.60, h*0.66, m*0.20, light, 0.8)}
{hair_ribbons(w, h, light, 1.0 if not light else 0.78)}
{crimson_ribbon(w, h, 1.0 if not light else 0.86)}
{blossom_petals(w, h, light, 1.0 if not light else 0.85)}"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
{defs}
{body}
</svg>
"""


def write(name: str, content: str) -> None:
    (OUT / name).write_text(content, encoding="utf-8")


def main() -> None:
    write("wallpaper-dark-16x9.svg", wallpaper(3840, 2160, "dark"))
    write("wallpaper-dark-16x10.svg", wallpaper(2560, 1600, "dark"))
    write("wallpaper-dark-21x9.svg", wallpaper(3440, 1440, "dark"))
    write("wallpaper-alt-16x9.svg", wallpaper(3840, 2160, "alt"))
    write("wallpaper-minimal-16x9.svg", wallpaper(3840, 2160, "minimal"))
    write("wallpaper-light-16x9.svg", wallpaper(3840, 2160, "light"))
    print("SVG de wallpapers generados en", OUT)


if __name__ == "__main__":
    main()
