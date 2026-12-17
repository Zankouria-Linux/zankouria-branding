#!/usr/bin/env python3
"""Valida contraste WCAG, estructura KDE/SDDM/Konsole, wallpapers y staging de paquetes."""

from __future__ import annotations

import argparse
import colorsys
import hashlib
import json
import os
import posixpath
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import OrderedDict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
KDE_THEME = Path("packages/branding/zankouria-kde-theme")
BRANDING_PKG = Path("packages/branding/zankouria-branding")
WALLPAPER_PKG = Path("packages/branding/zankouria-wallpapers")
PACKAGES = {
    "zankouria-branding": BRANDING_PKG,
    "zankouria-kde-theme": KDE_THEME,
    "zankouria-wallpapers": WALLPAPER_PKG,
}
EXPECTED_LICENSE = "CC-BY-SA-4.0"
TEXT_MIN = 4.5
NON_TEXT_MIN = 3.0
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# Sistema Visual Zankou: tokens canónicos del brief (fuente de verdad).
CANONICAL = {
    "Night Ink": "#14131B",
    "Obsidian Plum": "#201D29",
    "Raised Plum": "#2C2638",
    "Pearl": "#ECEAF2",
    "Silver Mist": "#B9B5C6",
    "Lavender Mist": "#B6A6D0",
    "Amethyst": "#75608F",
    "Deep Violet": "#493651",
    "Crimson": "#A92D4B",
    "Scarlet": "#C44260",
    "Blossom": "#DCA8C2",
    "Canvas": "#F4F1F7",
    "Surface": "#FFFFFF",
    "Surface Secondary": "#ECE7F1",
    "Primary Text": "#211D29",
    "Secondary Text": "#62596E",
    "Border": "#D7D0E1",
}
DERIVED = {
    "error.dark": "#F293A8",
    "warning.dark": "#DCA8C2",
    "success.dark": "#86D6B8",
    "error.light": "#94213D",
    "warning.light": "#7D2A50",
    "success.light": "#1E6152",
    "disabled.light": "#A098AC",
    "terminal.bg.intense": "#0F0E15",
    "konsole.red": "#F293A8",
    "konsole.red.faint": "#D9758C",
    "konsole.red.intense": "#FFB3C2",
    "konsole.green": "#86D6B8",
    "konsole.green.faint": "#6FC2A3",
    "konsole.green.intense": "#A6E8CF",
    "konsole.pink": "#DCA8C2",
    "konsole.pink.faint": "#C48FAA",
    "konsole.pink.intense": "#F2C4DA",
    "konsole.blue": "#A9B8F0",
    "konsole.blue.faint": "#8E9CD4",
    "konsole.blue.intense": "#C7D2FF",
    "konsole.magenta": "#C99BD4",
    "konsole.magenta.faint": "#AE81BB",
    "konsole.magenta.intense": "#E3BCEB",
    "konsole.cyan": "#8FC7E8",
    "konsole.cyan.faint": "#75ADCF",
    "konsole.cyan.intense": "#B3DEF6",
}
FORBIDDEN_HEX = {
    # Paleta Obsidian/Crimson/Amethyst + Gold retirada y tintes antiguos.
    "#14121A", "#1E1927", "#302B38", "#0C0A10", "#3A3444",
    "#A8324C", "#C64B65", "#8E2A42", "#856A9F", "#D5D7E0", "#9EA2B5",
    "#F0EDF2", "#E3DEE8", "#B49A68", "#B77D95", "#D99AAE", "#D693A8",
    "#C4B3DB", "#5A5266", "#CFC8D8", "#6B4C86", "#9C253D", "#665000",
    "#155C3D", "#F2C14E", "#E5B85A", "#D2A448", "#F26D6D", "#5BD6A2",
    "#22404A", "#2B5F6B", "#7BC8E8", "#69B4D5", "#A3DFF6", "#8AB4F8",
    "#79A2E6", "#B3CEFF", "#FF9A9A", "#E06060", "#D99AAE",
}
ALLOWED_WALLPAPER = set(CANONICAL.values())
ALLOWED_SPLASH = set(CANONICAL.values()) | set(DERIVED.values()) | {"#FFFFFF", "#000000"}


def normalize_hex(value: str) -> str:
    value = value.upper()
    if len(value) == 9:  # QML #AARRGGBB
        value = "#" + value[3:]
    return value


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = normalize_hex(value).lstrip("#")
    return (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


def is_yellow_or_gold(value: str) -> bool:
    red, green, blue = (channel / 255 for channel in hex_to_rgb(value))
    hue, lightness, saturation = colorsys.rgb_to_hls(red, green, blue)
    degrees = hue * 360
    return (
        25.0 <= degrees <= 75.0
        and saturation >= 0.22
        and 0.10 <= lightness <= 0.92
    )


def assert_no_forbidden_colors(path: Path, allowed: set[str] | None = None) -> None:
    text = path.read_text(encoding="utf-8")
    for match in re.finditer(r"#[0-9A-Fa-f]{6}(?:[0-9A-Fa-f]{2})?\b", text):
        raw = match.group(0)
        color = normalize_hex(raw)
        if color in FORBIDDEN_HEX or is_yellow_or_gold(color):
            fail(f"color prohibido (amarillo/dorado o paleta antigua) en {path}: {raw}")
        if allowed is not None and color not in allowed:
            fail(f"color fuera de la paleta canónica en {path}: {raw}")
    if path.suffix != ".md" and "gold" in text.lower():
        fail(f"referencia a Gold/dorado en activo activo {path}")


class ThemeError(Exception):
    pass


def fail(message: str) -> None:
    raise ThemeError(message)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_kde_ini(path: Path) -> OrderedDict[tuple[str, ...], OrderedDict[str, str]]:
    groups: OrderedDict[tuple[str, ...], OrderedDict[str, str]] = OrderedDict()
    current: tuple[str, ...] | None = None
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith(("#", ";")):
            continue
        if line.startswith("[") and line.endswith("]"):
            parts = tuple(re.findall(r"\[([^\]]+)\]", line))
            if not parts:
                fail(f"cabecera inválida en {path}:{lineno}")
            current = parts
            groups.setdefault(current, OrderedDict())
            continue
        if "=" not in line or current is None:
            fail(f"línea inválida en {path}:{lineno}: {raw!r}")
        key, value = line.split("=", 1)
        groups[current][key.strip()] = value.strip()
    return groups


def parse_rgb(value: str, context: str) -> tuple[int, int, int]:
    match = re.fullmatch(r"(\d{1,3}),(\d{1,3}),(\d{1,3})", value)
    if not match:
        fail(f"color RGB inválido en {context}: {value!r}")
    rgb = tuple(int(part) for part in match.groups())
    if any(channel > 255 for channel in rgb):
        fail(f"componente RGB fuera de rango en {context}: {value!r}")
    return rgb  # type: ignore[return-value]


def rgb_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    def linear(channel: int) -> float:
        value = channel / 255
        if value <= 0.04045:
            return value / 12.92
        return ((value + 0.055) / 1.055) ** 2.4

    red, green, blue = (linear(channel) for channel in rgb)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast_ratio(first: tuple[int, int, int], second: tuple[int, int, int]) -> float:
    lighter, darker = sorted(
        (relative_luminance(first), relative_luminance(second)), reverse=True
    )
    return (lighter + 0.05) / (darker + 0.05)


def check_contrast(
    rows: list[dict[str, object]],
    scheme: str,
    section: str,
    background_key: str,
    background: tuple[int, int, int],
    element: str,
    foreground: tuple[int, int, int],
    threshold: float,
    kind: str,
) -> float:
    ratio = contrast_ratio(foreground, background)
    rows.append(
        {
            "scheme": scheme,
            "section": section,
            "background": f"{background_key} {rgb_hex(background)}",
            "element": f"{element} {rgb_hex(foreground)}",
            "ratio": ratio,
            "threshold": threshold,
            "kind": kind,
        }
    )
    if ratio + 1e-9 < threshold:
        fail(
            f"contraste insuficiente en {scheme}/{section} ({element} {rgb_hex(foreground)} "
            f"sobre {background_key} {rgb_hex(background)}): {ratio:.2f} < {threshold:.1f}:1"
        )
    return ratio


COLOR_GROUPS = (
    ("Colors:Window",),
    ("Colors:View",),
    ("Colors:Button",),
    ("Colors:Selection",),
    ("Colors:Tooltip",),
    ("Colors:Complementary",),
    ("Colors:Header",),
    ("Colors:Header", "Inactive"),
)
FOREGROUND_KEYS = (
    ("ForegroundNormal", "texto principal"),
    ("ForegroundInactive", "texto inactivo"),
    ("ForegroundActive", "texto activo"),
    ("ForegroundLink", "enlace"),
    ("ForegroundVisited", "enlace visitado"),
    ("ForegroundNegative", "error"),
    ("ForegroundNeutral", "aviso"),
    ("ForegroundPositive", "correcto"),
)
DECORATION_KEYS = (
    ("DecorationFocus", "foco"),
    ("DecorationHover", "hover"),
)


def validate_color_schemes(
    root: Path, rows: list[dict[str, object]]
) -> tuple[dict[str, OrderedDict[tuple[str, ...], OrderedDict[str, str]]], list[str]]:
    pkg = root / KDE_THEME
    scheme_paths = sorted(pkg.glob("*.colors"))
    names = [path.stem for path in scheme_paths]
    if names != ["ZankouriaDark", "ZankouriaLight"]:
        fail(f"esquemas de color inesperados: {names!r}")
    parsed: dict[str, OrderedDict[tuple[str, ...], OrderedDict[str, str]]] = {}
    for path in scheme_paths:
        scheme = path.stem
        data = parse_kde_ini(path)
        parsed[scheme] = data
        general = data.get(("General",), {})
        if general.get("ColorScheme") != scheme or not general.get("Name"):
            fail(f"{path}: [General] ColorScheme/Name inválido")
        if not data.get(("ColorEffects:Disabled",)):
            fail(f"{path}: falta [ColorEffects:Disabled]")
        for group in COLOR_GROUPS:
            section = data.get(group)
            if section is None:
                fail(f"{path}: falta la sección {group!r}")
            section_name = ":".join(group)
            backgrounds: dict[str, tuple[int, int, int]] = {}
            for bg_key in ("BackgroundNormal", "BackgroundAlternate"):
                if bg_key not in section:
                    fail(f"{path}: falta {section_name}/{bg_key}")
                backgrounds[bg_key] = parse_rgb(section[bg_key], f"{path}:{section_name}/{bg_key}")
            for fg_key, label in FOREGROUND_KEYS:
                if fg_key not in section:
                    fail(f"{path}: falta {section_name}/{fg_key}")
                fg = parse_rgb(section[fg_key], f"{path}:{section_name}/{fg_key}")
                for bg_key, bg in backgrounds.items():
                    check_contrast(
                        rows, scheme, section_name, bg_key, bg,
                        f"{label} ({fg_key})", fg, TEXT_MIN, "text",
                    )
            for deco_key, label in DECORATION_KEYS:
                if deco_key not in section:
                    fail(f"{path}: falta {section_name}/{deco_key}")
                deco = parse_rgb(section[deco_key], f"{path}:{section_name}/{deco_key}")
                for bg_key, bg in backgrounds.items():
                    check_contrast(
                        rows, scheme, section_name, bg_key, bg,
                        f"{label} ({deco_key})", deco, NON_TEXT_MIN, "non_text",
                    )
        wm = data.get(("WM",))
        if wm is None:
            fail(f"{path}: falta [WM]")
        for bg_key, fg_key in (
            ("activeBackground", "activeForeground"),
            ("inactiveBackground", "inactiveForeground"),
        ):
            if bg_key not in wm or fg_key not in wm:
                fail(f"{path}: falta [WM] {bg_key}/{fg_key}")
            bg = parse_rgb(wm[bg_key], f"{path}:[WM]/{bg_key}")
            fg = parse_rgb(wm[fg_key], f"{path}:[WM]/{fg_key}")
            check_contrast(
                rows, scheme, "WM", bg_key, bg, fg_key, fg, TEXT_MIN, "text"
            )
    validate_canonical_schemes(parsed)
    validate_skel(root, parsed["ZankouriaDark"])
    return parsed, names


EXPECTED_SCHEME_TOKENS: dict[str, dict[tuple[str, ...], str]] = {
    "ZankouriaDark": {
        ("Colors:Window", "BackgroundNormal"): "#14131B",
        ("Colors:Window", "BackgroundAlternate"): "#201D29",
        ("Colors:Window", "ForegroundNormal"): "#ECEAF2",
        ("Colors:Window", "ForegroundInactive"): "#B9B5C6",
        ("Colors:Window", "ForegroundActive"): "#DCA8C2",
        ("Colors:Window", "ForegroundLink"): "#DCA8C2",
        ("Colors:Window", "ForegroundVisited"): "#B6A6D0",
        ("Colors:Window", "ForegroundNegative"): "#F293A8",
        ("Colors:Window", "ForegroundNeutral"): "#DCA8C2",
        ("Colors:Window", "ForegroundPositive"): "#86D6B8",
        ("Colors:Window", "DecorationFocus"): "#B6A6D0",
        ("Colors:Window", "DecorationHover"): "#DCA8C2",
        ("Colors:View", "BackgroundNormal"): "#201D29",
        ("Colors:View", "BackgroundAlternate"): "#14131B",
        ("Colors:Button", "BackgroundNormal"): "#2C2638",
        ("Colors:Button", "BackgroundAlternate"): "#201D29",
        ("Colors:Selection", "BackgroundNormal"): "#A92D4B",
        ("Colors:Selection", "BackgroundAlternate"): "#493651",
        ("Colors:Selection", "ForegroundNormal"): "#FFFFFF",
        ("Colors:Selection", "ForegroundInactive"): "#ECEAF2",
        ("Colors:Tooltip", "BackgroundNormal"): "#2C2638",
        ("Colors:Complementary", "BackgroundNormal"): "#493651",
        ("Colors:Complementary", "BackgroundAlternate"): "#201D29",
        ("Colors:Header", "BackgroundNormal"): "#201D29",
        ("Colors:Header", "BackgroundAlternate"): "#14131B",
        ("Colors:Header", "Inactive", "BackgroundNormal"): "#14131B",
        ("WM", "activeBackground"): "#201D29",
        ("WM", "activeForeground"): "#ECEAF2",
        ("WM", "activeBlend"): "#A92D4B",
        ("WM", "inactiveBackground"): "#14131B",
        ("WM", "inactiveForeground"): "#B9B5C6",
    },
    "ZankouriaLight": {
        ("Colors:Window", "BackgroundNormal"): "#F4F1F7",
        ("Colors:Window", "BackgroundAlternate"): "#ECE7F1",
        ("Colors:Window", "ForegroundNormal"): "#211D29",
        ("Colors:Window", "ForegroundInactive"): "#62596E",
        ("Colors:Window", "ForegroundActive"): "#A92D4B",
        ("Colors:Window", "ForegroundLink"): "#A92D4B",
        ("Colors:Window", "ForegroundVisited"): "#493651",
        ("Colors:Window", "ForegroundNegative"): "#94213D",
        ("Colors:Window", "ForegroundNeutral"): "#7D2A50",
        ("Colors:Window", "ForegroundPositive"): "#1E6152",
        ("Colors:Window", "DecorationFocus"): "#A92D4B",
        ("Colors:Window", "DecorationHover"): "#C44260",
        ("Colors:View", "BackgroundNormal"): "#FFFFFF",
        ("Colors:View", "BackgroundAlternate"): "#F4F1F7",
        ("Colors:Button", "BackgroundNormal"): "#ECE7F1",
        ("Colors:Button", "BackgroundAlternate"): "#F4F1F7",
        ("Colors:Selection", "BackgroundNormal"): "#A92D4B",
        ("Colors:Selection", "BackgroundAlternate"): "#493651",
        ("Colors:Selection", "ForegroundNormal"): "#FFFFFF",
        ("Colors:Tooltip", "BackgroundNormal"): "#ECE7F1",
        ("Colors:Complementary", "BackgroundNormal"): "#493651",
        ("Colors:Complementary", "BackgroundAlternate"): "#201D29",
        ("Colors:Header", "BackgroundNormal"): "#ECE7F1",
        ("Colors:Header", "BackgroundAlternate"): "#F4F1F7",
        ("Colors:Header", "Inactive", "BackgroundNormal"): "#F4F1F7",
        ("WM", "activeBackground"): "#ECE7F1",
        ("WM", "activeForeground"): "#211D29",
        ("WM", "activeBlend"): "#A92D4B",
        ("WM", "inactiveBackground"): "#F4F1F7",
        ("WM", "inactiveForeground"): "#62596E",
    },
}


def validate_canonical_schemes(
    parsed: dict[str, OrderedDict[tuple[str, ...], OrderedDict[str, str]]]
) -> None:
    for scheme, expected in EXPECTED_SCHEME_TOKENS.items():
        data = parsed[scheme]
        for token_path, expected_value in expected.items():
            group = tuple(token_path[:-1])
            key = token_path[-1]
            section = data.get(group)
            if section is None or key not in section:
                fail(f"{scheme}: falta token {group!r}/{key}")
            actual = rgb_hex(parse_rgb(section[key], f"{scheme}:{group}:{key}"))
            if actual != expected_value:
                fail(
                    f"{scheme}: token canónico incorrecto en {group}/{key}: "
                    f"{actual} != {expected_value}"
                )


def validate_docs_and_palette(root: Path) -> None:
    palette_doc = root / "branding/palette.md"
    design_doc = root / "docs/ZANKOU_DESIGN_SYSTEM.md"
    for path in (palette_doc, design_doc):
        if not path.is_file():
            fail(f"falta documentación de paleta: {path.relative_to(root)}")
        text = path.read_text(encoding="utf-8")
        for name, value in CANONICAL.items():
            if name not in text or value not in text:
                fail(f"{path.relative_to(root)}: falta token canónico {name} {value}")
        allowed = set(CANONICAL.values()) | set(DERIVED.values()) | {"#FFFFFF"}
        assert_no_forbidden_colors(path, allowed)
    for required in (
        "WCAG 2.2",
        "Crimson",
        "#A92D4B",
        "Night Ink",
        "#14131B",
        "Blossom",
        "#DCA8C2",
    ):
        if required not in design_doc.read_text(encoding="utf-8"):
            fail(f"docs/ZANKOU_DESIGN_SYSTEM.md: falta {required!r}")


def active_color_paths(root: Path) -> list[Path]:
    paths = [
        root / KDE_THEME / "ZankouriaDark.colors",
        root / KDE_THEME / "ZankouriaLight.colors",
        root / KDE_THEME / "skel/kdeglobals",
        root / KDE_THEME / "skel/plasmarc",
        root / KDE_THEME / "konsole/Zankouria.colorscheme",
        root / KDE_THEME / "autostart/zankouria-theme.desktop",
        root / KDE_THEME / "desktoptheme/metadata.json",
        root / KDE_THEME / "bin/zankouria-theme-apply",
        root / BRANDING_PKG / "sddm/theme.conf",
        root / BRANDING_PKG / "sddm/metadata.desktop",
        root / BRANDING_PKG / "sddm/10-zankouria-theme.conf",
        root / BRANDING_PKG / "calamares/branding.desc",
        root / BRANDING_PKG / "calamares/stylesheet.qss",
        root / "branding/palette.md",
        root / "docs/ZANKOU_DESIGN_SYSTEM.md",
        root / "branding/generate.py",
        root / "branding/generate_previews.py",
        root / "branding/export.sh",
    ]
    paths.extend(sorted(root.glob("branding/wallpaper-*.svg")))
    paths.extend(sorted((root / KDE_THEME / "look-and-feel").glob("**/*")))
    paths.extend(sorted(root.glob("packages/branding/zankouria-wallpapers/metadata*.json")))
    return [
        p for p in paths
        if p.is_file() and p.suffix.lower() not in (".png", ".jpg", ".jpeg")
    ]


def validate_active_palette(root: Path) -> None:
    allowed_theme = set(CANONICAL.values()) | set(DERIVED.values()) | {"#FFFFFF"}
    for path in active_color_paths(root):
        rel = path.relative_to(root)
        if path.suffix == ".svg":
            assert_no_forbidden_colors(path, ALLOWED_WALLPAPER)
        elif path.name == "Splash.qml":
            assert_no_forbidden_colors(path, ALLOWED_SPLASH)
        elif rel.as_posix().endswith("calamares/branding.desc") or rel.name == "stylesheet.qss":
            assert_no_forbidden_colors(
                path, set(CANONICAL.values()) | {"#FFFFFF"}
            )
        elif path.suffix == ".md":
            assert_no_forbidden_colors(path, allowed_theme)
        elif path == root / "branding/generate.py":
            assert_no_forbidden_colors(path, set(CANONICAL.values()))
        elif path.suffix in (".json", ".desktop", ".conf", ".colorscheme", ".colors") or path.name in (
            "kdeglobals", "plasmarc", "defaults",
        ):
            assert_no_forbidden_colors(path, allowed_theme if path.name != "defaults" else allowed_theme)
        else:
            assert_no_forbidden_colors(path, allowed_theme)
    # wallpapers SVG: XML válido y nombres esperados.
    expected_svgs = {
        "wallpaper-dark-16x9.svg",
        "wallpaper-dark-16x10.svg",
        "wallpaper-dark-21x9.svg",
        "wallpaper-alt-16x9.svg",
        "wallpaper-minimal-16x9.svg",
        "wallpaper-light-16x9.svg",
    }
    found = {p.name for p in root.glob("branding/wallpaper-*.svg")}
    if found != expected_svgs:
        fail(f"wallpapers SVG inesperados: {sorted(found)!r}")
    for name in sorted(expected_svgs):
        path = root / "branding" / name
        try:
            ET.parse(path)
        except ET.ParseError as exc:
            fail(f"wallpaper SVG inválido {name}: {exc}")
    # El script de primer inicio no debe usar root, GNOME ni comandos prohibidos.
    apply_text = (root / KDE_THEME / "bin/zankouria-theme-apply").read_text(encoding="utf-8")
    for forbidden in ("sudo", "pkexec", "gsettings", "dconf", "X-GNOME", "gnome"):
        if re.search(rf"\b{re.escape(forbidden)}\b", apply_text, re.IGNORECASE):
            fail(f"zankouria-theme-apply contiene referencia prohibida: {forbidden}")
    if "/etc/" in apply_text:
        fail("zankouria-theme-apply no debe escribir rutas de sistema /etc/")


def validate_calamares(root: Path) -> None:
    calamares = root / BRANDING_PKG / "calamares"
    required = {
        "branding.desc", "stylesheet.qss", "logo.png", "icon.png",
        "welcome.png", "wallpaper.png",
    }
    present = {p.name for p in calamares.iterdir() if p.is_file()} if calamares.is_dir() else set()
    missing = required - present
    if missing:
        fail(f"faltan assets de Calamares en {BRANDING_PKG / 'calamares'}: {sorted(missing)!r}")
    try:
        desc = yaml.safe_load((calamares / "branding.desc").read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        fail(f"branding.desc YAML inválido: {exc}")
    if not isinstance(desc, dict) or desc.get("componentName") != "zankouria":
        fail("branding.desc debe declarar componentName: zankouria")
    if "slideshow" not in desc:
        fail("branding.desc falta la clave obligatoria slideshow (Calamares 3.4.3)")
    slideshow = desc["slideshow"]
    if isinstance(slideshow, list):
        for item in slideshow:
            if not isinstance(item, str) or not (calamares / item).is_file():
                fail(f"branding.desc slideshow imagen inexistente: {item!r}")
    elif isinstance(slideshow, str):
        if not slideshow.lower().endswith(".qml") or not (calamares / slideshow).is_file():
            fail(f"branding.desc slideshow QML inexistente o inválido: {slideshow!r}")
    else:
        fail("branding.desc slideshow debe ser lista de imágenes o archivo QML")
    strings = desc.get("strings", {})
    if strings.get("productName") != "Zankouria Linux":
        fail("branding.desc productName debe ser Zankouria Linux")
    images = desc.get("images", {})
    for key in ("productLogo", "productIcon", "productWelcome", "productWallpaper"):
        if not images.get(key):
            fail(f"branding.desc falta images.{key}")
        image_path = calamares / str(images[key])
        if not image_path.is_file():
            fail(f"branding.desc imagen inexistente: {images[key]}")
    style = desc.get("style", {})
    style_expected = {
        "SidebarBackground": "#14131B",
        "SidebarText": "#ECEAF2",
        "SidebarTextCurrent": "#FFFFFF",
        "SidebarBackgroundCurrent": "#C44260",
    }
    for key, expected in style_expected.items():
        if normalize_hex(str(style.get(key, ""))) != expected:
            fail(f"branding.desc style.{key} debe ser {expected}")
    def style_rgb(key: str) -> tuple[int, int, int]:
        return hex_to_rgb(str(style[key]))
    eye = contrast_ratio(style_rgb("SidebarText"), style_rgb("SidebarBackground"))
    if eye + 1e-9 < TEXT_MIN:
        fail(f"Calamares sidebar text contrast insuficiente: {eye:.2f}:1")
    eye_current = contrast_ratio(style_rgb("SidebarTextCurrent"), style_rgb("SidebarBackgroundCurrent"))
    if eye_current + 1e-9 < TEXT_MIN:
        fail(f"Calamares sidebar current text contrast insuficiente: {eye_current:.2f}:1")
    state_diff = contrast_ratio(style_rgb("SidebarBackgroundCurrent"), style_rgb("SidebarBackground"))
    if state_diff + 1e-9 < NON_TEXT_MIN:
        fail(f"Calamares sidebar current state contrast insuficiente: {state_diff:.2f}:1")
    assert_no_forbidden_colors(calamares / "branding.desc", set(CANONICAL.values()))
    assert_no_forbidden_colors(calamares / "stylesheet.qss", set(CANONICAL.values()) | {"#FFFFFF"})
    if png_size(calamares / "logo.png", "calamares/logo.png") != (256, 256):
        fail("calamares/logo.png debe ser 256x256")
    if png_size(calamares / "icon.png", "calamares/icon.png") != (256, 256):
        fail("calamares/icon.png debe ser 256x256")
    if png_size(calamares / "wallpaper.png", "calamares/wallpaper.png") != (1920, 1080):
        fail("calamares/wallpaper.png debe ser 1920x1080")
    width, height = png_size(calamares / "welcome.png", "calamares/welcome.png")
    if width < 300 or height < 100:
        fail(f"calamares/welcome.png demasiado pequeño ({width}x{height})")


def validate_skel(
    root: Path, dark: OrderedDict[tuple[str, ...], OrderedDict[str, str]]
) -> None:
    skel_path = root / KDE_THEME / "skel/kdeglobals"
    if not skel_path.is_file():
        fail(f"falta {skel_path.relative_to(root)}")
    skel = parse_kde_ini(skel_path)
    if skel.get(("General",), {}).get("ColorScheme") != "ZankouriaDark":
        fail("skel/kdeglobals debe usar ColorScheme=ZankouriaDark")
    if skel.get(("KDE",), {}).get("widgetStyle") != "Breeze":
        fail("skel/kdeglobals debe usar widgetStyle=Breeze")
    if skel.get(("Icons",), {}).get("Theme") != "breeze-dark":
        fail("skel/kdeglobals debe usar Theme=breeze-dark")
    for group in (*COLOR_GROUPS, ("WM",), ("ColorEffects:Disabled",), ("ColorEffects:Inactive",)):
        if skel.get(group) != dark.get(group):
            fail(f"skel/kdeglobals desactualizado respecto de ZankouriaDark en {group!r}")
    plasmarc = parse_kde_ini(root / KDE_THEME / "skel/plasmarc")
    if plasmarc.get(("Theme",), {}).get("name") != "Zankouria":
        fail("skel/plasmarc debe usar Theme=Zankouria")


def png_size(path: Path, context: str) -> tuple[int, int]:
    if not path.is_file():
        fail(f"falta PNG en {context}: {path}")
    with path.open("rb") as handle:
        header = handle.read(24)
    if len(header) != 24 or header[:8] != PNG_SIGNATURE or header[12:16] != b"IHDR":
        fail(f"PNG inválido en {context}: {path}")
    width, height = struct.unpack(">II", header[16:24])
    if width == 0 or height == 0:
        fail(f"dimensiones PNG inválidas en {context}: {path}")
    return width, height


def validate_wallpapers_metadata(root: Path) -> set[str]:
    pkg = root / WALLPAPER_PKG
    mapping = {
        "metadata.json": "Zankouria",
        "metadata-alt.json": "ZankouriaAlt",
        "metadata-minimal.json": "ZankouriaMinimal",
        "metadata-light.json": "ZankouriaLight",
    }
    ids: set[str] = set()
    for filename, expected_id in mapping.items():
        path = pkg / filename
        if not path.is_file():
            fail(f"falta {path.relative_to(root)}")
        data = json.loads(path.read_text(encoding="utf-8"))
        plugin = data.get("KPlugin")
        if not isinstance(plugin, dict):
            fail(f"{path}: falta KPlugin")
        if plugin.get("Id") != expected_id:
            fail(f"{path}: KPlugin.Id debe ser {expected_id}")
        if plugin.get("License") != EXPECTED_LICENSE:
            fail(f"{path}: License debe ser {EXPECTED_LICENSE}")
        if not plugin.get("Name") or not plugin.get("Description"):
            fail(f"{path}: Name/Description obligatorios")
        authors = plugin.get("Authors")
        if not isinstance(authors, list) or not authors:
            fail(f"{path}: Authors obligatorio")
        ids.add(expected_id)
    return ids


def validate_master_wallpaper_exports(root: Path) -> None:
    exports = root / "branding/exports"
    expected = {
        "wallpaper-dark-1920x1080.png": (1920, 1080),
        "wallpaper-dark-2560x1440.png": (2560, 1440),
        "wallpaper-dark-2560x1600.png": (2560, 1600),
        "wallpaper-dark-3440x1440.png": (3440, 1440),
        "wallpaper-dark-3840x2160.png": (3840, 2160),
        "wallpaper-alt-1920x1080.png": (1920, 1080),
        "wallpaper-alt-3840x2160.png": (3840, 2160),
        "wallpaper-minimal-1920x1080.png": (1920, 1080),
        "wallpaper-minimal-3840x2160.png": (3840, 2160),
        "wallpaper-light-1920x1080.png": (1920, 1080),
        "wallpaper-light-3840x2160.png": (3840, 2160),
    }
    hashes: dict[str, str] = {}
    for name, dimensions in expected.items():
        path = exports / name
        if png_size(path, f"branding/exports/{name}") != dimensions:
            fail(f"dimensiones inesperadas en branding/exports/{name}: se esperaban {dimensions}")
        hashes[name] = sha256_file(path)
    variants = {
        variant: hashes[f"wallpaper-{variant}-1920x1080.png"]
        for variant in ("dark", "alt", "minimal", "light")
    }
    if len(set(variants.values())) != len(variants):
        fail(f"hay variantes de wallpaper duplicadas en branding/exports: {variants!r}")


def validate_konsole(root: Path, rows: list[dict[str, object]]) -> None:
    path = root / KDE_THEME / "konsole/Zankouria.colorscheme"
    if not path.is_file():
        fail(f"falta {path.relative_to(root)}")
    data = parse_kde_ini(path)
    general = data.get(("General",), {})
    if not general.get("Description") or "Wallpaper" not in general:
        fail(f"{path}: [General] incompleto")
    background_keys = ("Background", "BackgroundFaint", "BackgroundIntense")
    backgrounds: dict[str, tuple[int, int, int]] = {}
    for key in background_keys:
        if (key,) not in data or "Color" not in data[(key,)]:
            fail(f"{path}: falta [{key}] Color")
        backgrounds[key] = parse_rgb(data[(key,)]["Color"], f"{path}:[{key}]")
    foregrounds = ["Foreground", "ForegroundFaint", "ForegroundIntense"]
    for color_index in range(8):
        for suffix in ("", "Faint", "Intense"):
            foregrounds.append(f"Color{color_index}{suffix}")
    for key in foregrounds:
        if (key,) not in data or "Color" not in data[(key,)]:
            fail(f"{path}: falta [{key}] Color")
        fg = parse_rgb(data[(key,)]["Color"], f"{path}:[{key}]")
        if key in ("Color0", "Color0Faint"):
            for bg_key, bg in backgrounds.items():
                rows.append(
                    {
                        "scheme": "Konsole",
                        "section": key,
                        "background": f"{bg_key} {rgb_hex(bg)}",
                        "element": f"excepción negro ANSI {rgb_hex(fg)}",
                        "ratio": contrast_ratio(fg, bg),
                        "threshold": 0.0,
                        "kind": "exception",
                    }
                )
            continue
        for bg_key, bg in backgrounds.items():
            check_contrast(
                rows, "Konsole", f"Konsole {key}", bg_key, bg, key, fg, TEXT_MIN, "text"
            )
    if rgb_hex(backgrounds["Background"]) != "#14131B":
        fail("Konsole Background debe ser Night Ink #14131B")
    if rgb_hex(backgrounds["BackgroundFaint"]) != "#201D29":
        fail("Konsole BackgroundFaint debe ser Obsidian Plum #201D29")
    if rgb_hex(parse_rgb(data[("Foreground",)]["Color"], f"{path}:[Foreground]")) != "#ECEAF2":
        fail("Konsole Foreground debe ser Pearl #ECEAF2")
    if rgb_hex(parse_rgb(data[("Color3",)]["Color"], f"{path}:[Color3]")) != "#DCA8C2":
        fail("Konsole Color3 debe ser Blossom #DCA8C2 (sin amarillo)")


def validate_look_and_feel(root: Path, scheme_names: list[str], wallpaper_ids: set[str]) -> None:
    lnf_root = root / KDE_THEME / "look-and-feel"
    if not lnf_root.is_dir():
        fail(f"falta {lnf_root.relative_to(root)}")
    directories = sorted(path.name for path in lnf_root.iterdir() if path.is_dir())
    expected = ["org.zankouria.desktop", "org.zankouria.light.desktop"]
    if directories != expected:
        fail(f"temas globales inesperados: {directories!r}")
    expected_variants = {
        "org.zankouria.desktop": (
            "ZankouriaDark", "breeze-dark", "Zankouria", "Zankouria",
        ),
        "org.zankouria.light.desktop": (
            "ZankouriaLight", "breeze", "ZankouriaLight", "ZankouriaLight",
        ),
    }
    for lnf_id in expected:
        base = lnf_root / lnf_id
        metadata = json.loads((base / "metadata.json").read_text(encoding="utf-8"))
        if metadata.get("KPackageStructure") != "Plasma/LookAndFeel":
            fail(f"{lnf_id}: KPackageStructure incorrecto")
        plugin = metadata.get("KPlugin", {})
        if plugin.get("Id") != lnf_id:
            fail(f"{lnf_id}: KPlugin.Id incorrecto")
        if plugin.get("License") != EXPECTED_LICENSE:
            fail(f"{lnf_id}: License incorrecta")
        if not plugin.get("Name") or not plugin.get("Description"):
            fail(f"{lnf_id}: Name/Description obligatorios")

        defaults_path = base / "contents/defaults"
        defaults_text = defaults_path.read_text(encoding="utf-8")
        if "org.kde.breeze.desktop" in defaults_text:
            fail(f"{lnf_id}: defaults conserva referencias heredadas a Breeze")
        defaults = parse_kde_ini(defaults_path)
        required = {
            ("kdeglobals", "KDE"): ("widgetStyle",),
            ("kdeglobals", "General"): ("ColorScheme",),
            ("kdeglobals", "Icons"): ("Theme",),
            ("plasmarc", "Theme"): ("name",),
            ("Wallpaper",): ("Image",),
            ("kcminputrc", "Mouse"): ("cursorTheme",),
            ("kwinrc", "org.kde.kdecoration2"): ("library", "theme"),
            ("ksplashrc", "KSplash"): ("Theme",),
        }
        for group, keys in required.items():
            if group not in defaults:
                fail(f"{lnf_id}: defaults sin sección {group!r}")
            for key in keys:
                if not defaults[group].get(key):
                    fail(f"{lnf_id}: defaults sin {group!r}/{key}")
        expected_scheme, expected_icons, expected_wallpaper, expected_splash_wallpaper = (
            expected_variants[lnf_id]
        )
        if defaults[("kdeglobals", "KDE")]["widgetStyle"] != "Breeze":
            fail(f"{lnf_id}: widgetStyle debe ser Breeze")
        if defaults[("kdeglobals", "General")]["ColorScheme"] != expected_scheme:
            fail(f"{lnf_id}: ColorScheme debe ser {expected_scheme}")
        if defaults[("kdeglobals", "General")]["ColorScheme"] not in scheme_names:
            fail(f"{lnf_id}: ColorScheme inexistente")
        if defaults[("kdeglobals", "Icons")]["Theme"] != expected_icons:
            fail(f"{lnf_id}: Icons Theme debe ser {expected_icons}")
        if defaults[("plasmarc", "Theme")]["name"] != "Zankouria":
            fail(f"{lnf_id}: plasmarc debe usar Zankouria")
        if defaults[("Wallpaper",)]["Image"] != expected_wallpaper:
            fail(f"{lnf_id}: Wallpaper Image debe ser {expected_wallpaper}")
        if defaults[("Wallpaper",)]["Image"] not in wallpaper_ids:
            fail(f"{lnf_id}: Wallpaper inexistente")
        if defaults[("kcminputrc", "Mouse")]["cursorTheme"] != "breeze_cursors":
            fail(f"{lnf_id}: cursorTheme debe ser breeze_cursors")
        if defaults[("kwinrc", "org.kde.kdecoration2")]["library"] != "org.kde.breeze":
            fail(f"{lnf_id}: decoración debe usar org.kde.breeze")
        if defaults[("ksplashrc", "KSplash")]["Theme"] != lnf_id:
            fail(f"{lnf_id}: KSplash debe usar el splash propio {lnf_id}")
        if defaults[("ksplashrc", "KSplash")]["Theme"] == "org.kde.breeze.desktop":
            fail(f"{lnf_id}: KSplash no debe ser Breeze")

        layout = base / "contents/layouts/org.kde.plasma.desktop-layout.js"
        if not layout.is_file():
            fail(f"{lnf_id}: falta layout de Plasma")
        layout_text = layout.read_text(encoding="utf-8")
        if 'writeConfig("icon", "zankouria")' not in layout_text:
            fail(f"{lnf_id}: layout debe usar el icono propio zankouria en Kickoff")
        if "org.kde.image" not in layout_text:
            fail(f"{lnf_id}: layout debe configurar el plugin org.kde.image")
        allowed_widgets = {
            "org.kde.plasma.kickoff",
            "org.kde.plasma.pager",
            "org.kde.plasma.icontasks",
            "org.kde.plasma.marginsseparator",
            "org.kde.plasma.kimpanel",
            "org.kde.plasma.systemtray",
            "org.kde.plasma.digitalclock",
            "org.kde.plasma.showdesktop",
        }
        widgets = re.findall(r'addWidget\("([^"]+)"\)', layout_text)
        if not widgets or set(widgets) - allowed_widgets:
            fail(f"{lnf_id}: layout usa widgets no estándar: {sorted(set(widgets) - allowed_widgets)!r}")

        preview = base / "contents/previews/preview.png"
        width, height = png_size(preview, f"{lnf_id}:preview")
        if width < 300 or height < 169 or abs(width / height - 16 / 9) > 0.05:
            fail(f"{lnf_id}: preview fuera de formato 16:9 razonable ({width}x{height})")

        splash = base / "contents/splash/Splash.qml"
        if not splash.is_file():
            fail(f"{lnf_id}: falta Splash.qml")
        splash_text = splash.read_text(encoding="utf-8")
        if "import QtQuick" not in splash_text:
            fail(f"{lnf_id}: Splash.qml debe importar QtQuick")
        if "org.kde.breeze" in splash_text:
            fail(f"{lnf_id}: Splash.qml conserva referencias a Breeze")
        if "Accessible." not in splash_text or "property int stage" not in splash_text:
            fail(f"{lnf_id}: Splash.qml sin accesibilidad o propiedad stage")
        expected_path = f"/usr/share/wallpapers/{expected_splash_wallpaper}/contents/images/1920x1080.png"
        if expected_path not in splash_text:
            fail(f"{lnf_id}: Splash.qml no usa {expected_path}")

    metadata = json.loads(
        (root / KDE_THEME / "desktoptheme/metadata.json").read_text(encoding="utf-8")
    )
    plugin = metadata.get("KPlugin", {})
    if plugin.get("Id") != "Zankouria" or plugin.get("License") != EXPECTED_LICENSE:
        fail("desktoptheme/metadata.json con Id/License incorrectos")
    if metadata.get("X-Plasma-API") != "5.0" and metadata.get("KPackageStructure") != "Plasma/Theme":
        fail("desktoptheme/metadata.json debe declarar X-Plasma-API 5.0 o KPackageStructure Plasma/Theme")

    autostart_path = root / KDE_THEME / "autostart/zankouria-theme.desktop"
    autostart_text = autostart_path.read_text(encoding="utf-8")
    if "X-GNOME" in autostart_text:
        fail("autostart conserva configuración heredada de GNOME")
    entry = parse_kde_ini(autostart_path).get(("Desktop Entry",), {})
    if entry.get("Type") != "Application":
        fail("autostart Type debe ser Application")
    if entry.get("Exec") != "/usr/bin/zankouria-theme-apply":
        fail("autostart Exec incorrecto")
    if entry.get("OnlyShowIn") != "KDE;":
        fail("autostart OnlyShowIn debe ser KDE;")
    if entry.get("NoDisplay") != "true":
        fail("autostart NoDisplay debe ser true")


def validate_sddm(root: Path) -> tuple[dict[str, str], dict[str, str]]:
    pkg = root / BRANDING_PKG / "sddm"
    theme_path = pkg / "theme.conf"
    if not theme_path.is_file():
        fail(f"falta {theme_path.relative_to(root)}")
    conf = parse_kde_ini(theme_path)
    general = conf.get(("General",), {})
    allowed = {
        "showlogo", "logo", "showClock", "type", "color", "fontSize",
        "background", "needsFullUserModel",
    }
    unknown = set(general) - allowed
    if unknown:
        fail(f"SDDM theme.conf contiene claves no soportadas: {sorted(unknown)!r}")
    missing = allowed - set(general)
    if missing:
        fail(f"SDDM theme.conf incompleto, faltan: {sorted(missing)!r}")
    if general["type"] != "image":
        fail("SDDM theme.conf type debe ser image")
    if normalize_hex(general["color"]) != "#14131B":
        fail("SDDM theme.conf color debe ser Night Ink #14131B")
    if general["showlogo"] not in ("shown", "hidden"):
        fail("SDDM theme.conf showlogo inválido")
    if general["showClock"] not in ("true", "false"):
        fail("SDDM theme.conf showClock inválido")
    if general["needsFullUserModel"] not in ("true", "false"):
        fail("SDDM theme.conf needsFullUserModel inválido")
    color = general["color"]
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", color):
        fail(f"SDDM theme.conf color inválido: {color!r}")
    if not general["logo"].startswith("/usr/share/zankouria/branding/"):
        fail("SDDM logo debe apuntar al branding empaquetado")
    if not general["background"].startswith("/usr/share/wallpapers/Zankouria/contents/images/"):
        fail("SDDM background debe apuntar al paquete de wallpapers")
    if not general["fontSize"].isdigit() or int(general["fontSize"]) < 9:
        fail("SDDM fontSize debe ser legible (>=9)")

    metadata_path = pkg / "metadata.desktop"
    if not metadata_path.is_file():
        fail(f"falta {metadata_path.relative_to(root)}")
    metadata = parse_kde_ini(metadata_path).get(("SddmGreeterTheme",), {})
    if metadata.get("Name") != "Zankouria":
        fail("SDDM metadata.desktop Name debe ser Zankouria")
    if metadata.get("License") != EXPECTED_LICENSE:
        fail("SDDM metadata.desktop License incorrecta")
    if metadata.get("Theme-Id") != "zankouria":
        fail("SDDM metadata.desktop Theme-Id debe ser zankouria")
    if metadata.get("MainScript") != "Main.qml" or metadata.get("ConfigFile") != "theme.conf":
        fail("SDDM metadata.desktop MainScript/ConfigFile incorrectos")
    if metadata.get("QtVersion") != "6" or not metadata.get("Theme-API"):
        fail("SDDM metadata.desktop debe declarar Qt 6 y Theme-API")
    if metadata.get("Screenshot") != "preview.png":
        fail("SDDM metadata.desktop Screenshot debe ser preview.png")
    width, height = png_size(pkg / "preview.png", "sddm/preview.png")
    if width < 640 or height < 360 or abs(width / height - 16 / 9) > 0.05:
        fail(f"preview SDDM fuera de formato 16:9 razonable ({width}x{height})")

    selection = parse_kde_ini(pkg / "10-zankouria-theme.conf").get(("Theme",), {})
    if selection.get("Current") != "zankouria":
        fail("10-zankouria-theme.conf debe seleccionar Current=zankouria")
    return general, metadata


def parse_srcinfo(text: str) -> dict[str, list[str]]:
    fields: dict[str, list[str]] = {}
    for line in text.splitlines():
        if " = " not in line:
            continue
        key, value = line.strip().split(" = ", 1)
        fields.setdefault(key, []).append(value)
    return fields


def validate_package_metadata(root: Path) -> dict[str, dict[str, list[str]]]:
    metadata: dict[str, dict[str, list[str]]] = {}
    for name, rel_dir in PACKAGES.items():
        srcinfo = root / rel_dir / ".SRCINFO"
        if not srcinfo.is_file():
            fail(f"falta {srcinfo.relative_to(root)}")
        fields = parse_srcinfo(srcinfo.read_text(encoding="utf-8"))
        metadata[name] = fields
    branding_depends = metadata["zankouria-branding"].get("depends", [])
    if "zankouria-wallpapers" not in branding_depends:
        fail("zankouria-branding debe depender de zankouria-wallpapers (fondo de SDDM)")
    theme_depends = metadata["zankouria-kde-theme"].get("depends", [])
    for dependency in ("zankouria-wallpapers", "kconfig", "zankouria-branding"):
        if dependency not in theme_depends:
            fail(f"zankouria-kde-theme debe depender de {dependency}")
    optdepends = metadata["zankouria-kde-theme"].get("optdepends", [])
    if not any(item.startswith("konsole:") for item in optdepends):
        fail("zankouria-kde-theme debe declarar optdepends konsole")
    backups = metadata["zankouria-branding"].get("backup", [])
    if backups != ["etc/sddm.conf.d/10-zankouria-theme.conf"]:
        fail(f"backup inesperado en zankouria-branding: {backups!r}")
    return metadata


def collect_tree(base: Path) -> dict[str, dict[str, object]]:
    entries: dict[str, dict[str, object]] = {}
    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        current = Path(dirpath)
        for name in list(dirnames):
            path = current / name
            rel = path.relative_to(base).as_posix()
            if path.is_symlink():
                entries[rel] = {"type": "symlink", "target": os.readlink(path)}
                dirnames.remove(name)
            else:
                entries[rel] = {"type": "dir"}
        for name in filenames:
            path = current / name
            rel = path.relative_to(base).as_posix()
            if path.is_symlink():
                entries[rel] = {"type": "symlink", "target": os.readlink(path)}
            else:
                entries[rel] = {
                    "type": "file",
                    "mode": path.stat().st_mode & 0o777,
                    "path": path,
                }
    return entries


def stage_package(root: Path, name: str, rel_dir: Path, tmp: Path) -> dict[str, dict[str, object]]:
    pkgdir = root / rel_dir
    if not (pkgdir / "PKGBUILD").is_file():
        fail(f"falta PKGBUILD en {rel_dir}")
    srcdir = tmp / name / "src"
    staged = tmp / name / "pkg"
    srcdir.mkdir(parents=True)
    staged.mkdir(parents=True)
    script = r'''
set -euo pipefail
source "$1"
srcdir="$2"
pkgdir="$3"
startdir="$4"
archive="$4/${source[0]}"
tar -xzf "$archive" -C "$srcdir"
package
'''
    env = os.environ.copy()
    env["HOME"] = str(tmp / name / "home")
    (tmp / name / "home").mkdir()
    proc = subprocess.run(
        ["bash", "-c", script, "stage", str(pkgdir / "PKGBUILD"), str(srcdir), str(staged), str(pkgdir)],
        cwd=pkgdir,
        capture_output=True,
        text=True,
        env=env,
    )
    if proc.returncode != 0:
        fail(f"package() falló en {rel_dir}: {proc.stderr.strip() or proc.stdout.strip()}")
    entries = collect_tree(staged)
    for rel, entry in entries.items():
        if entry["type"] == "dir":
            continue
        if rel.startswith("."):
            fail(f"{name}: ruta instalada inválida: {rel}")
        if not (rel.startswith("usr/") or rel.startswith("etc/")):
            fail(f"{name}: archivo instalado fuera de /usr o /etc: {rel}")
        if entry["type"] == "symlink":
            target = str(entry["target"])
            if target.startswith("/"):
                fail(f"{name}: enlace simbólico absoluto no permitido: {rel} -> {target}")
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(rel), target))
            if resolved.startswith("..") or resolved.startswith("/"):
                fail(f"{name}: enlace simbólico escapa de la raíz instalada: {rel} -> {target}")
        elif entry["type"] == "file":
            mode = int(entry["mode"])
            if mode & 0o002:
                fail(f"{name}: archivo escribible por todos: {rel}")
    shutil.rmtree(srcdir)
    return entries


def validate_staging(
    root: Path,
    sddm_general: dict[str, str],
    lnf_ids: list[str],
) -> dict[str, dict[str, dict[str, object]]]:
    tmp = Path(tempfile.mkdtemp(prefix="zankouria-theme-stage-"))
    try:
        staged: dict[str, dict[str, dict[str, object]]] = {}
        for name, rel_dir in PACKAGES.items():
            staged[name] = stage_package(root, name, rel_dir, tmp)
        combined: dict[str, tuple[str, dict[str, object]]] = {}
        for name, entries in staged.items():
            for rel, entry in entries.items():
                if entry["type"] == "dir":
                    continue
                if rel in combined:
                    fail(f"archivo instalado por más de un paquete: {rel} ({combined[rel][0]} y {name})")
                combined[rel] = (name, entry)

        def require_file(rel: str, context: str) -> dict[str, object]:
            if rel not in combined or combined[rel][1]["type"] != "file":
                fail(f"{context}: falta archivo instalado /{rel}")
            return combined[rel][1]

        branding = staged["zankouria-branding"]
        sddm_theme = "usr/share/sddm/themes/zankouria"
        expected_sddm_links = {
            f"{sddm_theme}/{name}": f"../breeze/{name}"
            for name in (
                "Main.qml", "Background.qml", "KeyboardButton.qml", "Login.qml",
                "SessionButton.qml", "VirtualKeyboard.qml", "QtVirtualKeyboard.qml",
            )
        }
        expected_sddm_links[f"{sddm_theme}/faces"] = "../breeze/faces"
        actual_sddm_links = {
            rel: entry["target"]
            for rel, entry in branding.items()
            if entry["type"] == "symlink" and rel.startswith(f"{sddm_theme}/")
        }
        if actual_sddm_links != expected_sddm_links:
            fail(f"enlaces SDDM inesperados: {actual_sddm_links!r}")
        for rel in (f"{sddm_theme}/theme.conf", f"{sddm_theme}/metadata.desktop", f"{sddm_theme}/preview.png"):
            if rel not in branding or branding[rel]["type"] != "file":
                fail(f"SDDM debe instalar {rel} como archivo propio (no enlace a Breeze)")
        require_file(sddm_general["logo"].lstrip("/"), "SDDM logo")
        require_file(sddm_general["background"].lstrip("/"), "SDDM background")
        calamares_prefix = "usr/share/calamares/branding/zankouria/"
        for filename in (
            "branding.desc", "stylesheet.qss", "logo.png", "icon.png",
            "welcome.png", "wallpaper.png",
        ):
            entry = require_file(calamares_prefix + filename, "Calamares branding")
            master = root / BRANDING_PKG / "calamares" / filename
            if entry["path"].read_bytes() != master.read_bytes():
                fail(f"asset Calamares instalado difiere de {master.relative_to(root)}")
        sddm_conf = "etc/sddm.conf.d/10-zankouria-theme.conf"
        require_file(sddm_conf, "backup SDDM")
        for backup in ("etc/sddm.conf.d/10-zankouria-theme.conf",):
            if backup not in branding or branding[backup]["type"] != "file":
                fail(f"backup declarado no instalado: {backup}")

        theme = staged["zankouria-kde-theme"]
        style_prefix = "usr/share/plasma/desktoptheme/Zankouria/"
        actual_style_links = {
            rel[len(style_prefix):]: entry["target"]
            for rel, entry in theme.items()
            if entry["type"] == "symlink" and rel.startswith(style_prefix)
        }
        expected_style_links = {
            name: f"../default/{name}"
            for name in ("dialogs", "icons", "opaque", "plasmarc", "solid", "translucent", "widgets")
        }
        if actual_style_links != expected_style_links:
            fail(f"enlaces de desktoptheme inesperados: {actual_style_links!r}")
        executor = theme.get("usr/bin/zankouria-theme-apply")
        if not executor or executor["type"] != "file" or not (int(executor["mode"]) & 0o111):
            fail("zankouria-theme-apply debe instalarse ejecutable")
        require_file("etc/xdg/autostart/zankouria-theme.desktop", "autostart")
        require_file("etc/skel/.config/kdeglobals", "skel kdeglobals")
        require_file("etc/skel/.config/plasmarc", "skel plasmarc")
        require_file("usr/share/konsole/Zankouria.colorscheme", "Konsole")
        require_file("usr/share/icons/hicolor/32x32/apps/zankouria.png", "icono de menú")
        symbol_data = (root / "branding/symbol.svg").read_bytes()
        for lnf_id in lnf_ids:
            laf_prefix = f"usr/share/plasma/look-and-feel/{lnf_id}/"
            require_file(f"{laf_prefix}metadata.json", lnf_id)
            require_file(f"{laf_prefix}contents/defaults", lnf_id)
            require_file(f"{laf_prefix}contents/splash/Splash.qml", lnf_id)
            require_file(f"{laf_prefix}contents/previews/preview.png", lnf_id)
            require_file(f"{laf_prefix}contents/layouts/org.kde.plasma.desktop-layout.js", lnf_id)
            symbol = require_file(f"{laf_prefix}contents/splash/images/symbol.svg", lnf_id)
            if symbol["path"].read_bytes() != symbol_data:
                fail(f"{lnf_id}: symbol.svg instalado difiere de branding/symbol.svg")
            defaults = parse_kde_ini(symbol["path"].parent.parent.parent / "defaults")
            scheme = defaults[("kdeglobals", "General")]["ColorScheme"]
            require_file(f"usr/share/color-schemes/{scheme}.colors", f"{lnf_id} ColorScheme")
            wallpaper_id = defaults[("Wallpaper",)]["Image"]
            require_file(f"usr/share/wallpapers/{wallpaper_id}/metadata.json", f"{lnf_id} Wallpaper")

        wallpapers = staged["zankouria-wallpapers"]
        wallpaper_prefix = "usr/share/wallpapers/"
        wallpaper_sets: dict[str, set[str]] = {}
        for lnf_id in lnf_ids:
            defaults = parse_kde_ini(
                theme[f"usr/share/plasma/look-and-feel/{lnf_id}/contents/defaults"]["path"]
            )
            wallpaper_id = defaults[("Wallpaper",)]["Image"]
            wallpaper_dir = f"{wallpaper_prefix}{wallpaper_id}"
            if not any(rel.startswith(wallpaper_dir + "/") for rel in wallpapers):
                fail(f"wallpaper {wallpaper_id} no instalado por zankouria-wallpapers")
        for rel, entry in wallpapers.items():
            if entry["type"] != "file" or not rel.startswith(wallpaper_prefix):
                continue
            parts = rel.split("/")
            if parts[:3] != ["usr", "share", "wallpapers"] or parts[4] != "contents":
                continue
            wallpaper_id = parts[3]
            wallpaper_sets.setdefault(wallpaper_id, set())
            if len(parts) == 6 and parts[5] == "screenshot.png":
                width, height = png_size(entry["path"], rel)
                if width < 1920 or height < 1080:
                    fail(f"{rel}: screenshot demasiado pequeño ({width}x{height})")
            elif len(parts) == 7 and parts[5] == "images":
                width, height = png_size(entry["path"], rel)
                match = re.fullmatch(r"(\d+)x(\d+)\.png", parts[6])
                if not match:
                    fail(f"nombre de imagen de wallpaper inesperado: {rel}")
                if (int(match.group(1)), int(match.group(2))) != (width, height):
                    fail(f"dimensión de {rel} no coincide con el nombre ({width}x{height})")
                wallpaper_sets[wallpaper_id].add(parts[6])
        expected_wallpaper_ids = {"Zankouria", "ZankouriaAlt", "ZankouriaMinimal", "ZankouriaLight"}
        if set(wallpaper_sets) != expected_wallpaper_ids:
            fail(f"paquetes de wallpaper instalados inesperados: {sorted(wallpaper_sets)!r}")
        for wallpaper_id, images in wallpaper_sets.items():
            if not {"1920x1080.png", "3840x2160.png"}.issubset(images):
                fail(f"{wallpaper_id}: faltan resoluciones 1920x1080/3840x2160")
            metadata_path = wallpapers[f"{wallpaper_prefix}{wallpaper_id}/metadata.json"]
            if metadata_path["type"] != "file":
                fail(f"{wallpaper_id}: metadata.json no instalado")
            metadata = json.loads(metadata_path["path"].read_text(encoding="utf-8"))
            plugin = metadata.get("KPlugin", {})
            if plugin.get("Id") != wallpaper_id or plugin.get("License") != EXPECTED_LICENSE:
                fail(f"{wallpaper_id}: metadata instalada con Id/License incorrectos")
        for resolution in ("2560x1440.png", "2560x1600.png", "3440x1440.png"):
            if resolution not in wallpaper_sets["Zankouria"]:
                fail(f"Zankouria: falta resolución {resolution}")
        variant_hashes = {}
        for wallpaper_id in expected_wallpaper_ids:
            rel = f"{wallpaper_prefix}{wallpaper_id}/contents/images/1920x1080.png"
            variant_hashes[wallpaper_id] = sha256_file(wallpapers[rel]["path"])
        if len(set(variant_hashes.values())) != len(variant_hashes):
            fail("hay imágenes de wallpaper instaladas duplicadas entre variantes")
        return staged
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def generate_report(path: Path, rows: list[dict[str, object]]) -> None:
    schemes: OrderedDict[str, list[dict[str, object]]] = OrderedDict()
    for row in rows:
        schemes.setdefault(str(row["scheme"]), []).append(row)
    lines = [
        "# Informe de contraste WCAG 2.2 — Zankouria",
        "",
        "Generado por `tests/ci/validate_theme.py --report` a partir de los esquemas",
        "`ZankouriaDark.colors`, `ZankouriaLight.colors`, `skel/kdeglobals` y",
        "`Zankouria.colorscheme`. Fórmula: luminancia relativa sRGB de WCAG 2.2.",
        f"Umbral de texto: {TEXT_MIN}:1; componentes no textuales: {NON_TEXT_MIN}:1.",
        "",
        "## Resumen",
        "",
        "| Esquema | Pares texto | Mínimo texto | Pares no textuales | Mínimo no textual |",
        "|---|---:|---:|---:|---:|",
    ]
    for scheme, scheme_rows in schemes.items():
        texts = [r for r in scheme_rows if r["kind"] == "text"]
        non_text = [r for r in scheme_rows if r["kind"] == "non_text"]
        min_text = f"{min(float(r['ratio']) for r in texts):.2f}:1" if texts else "—"
        min_non_text = f"{min(float(r['ratio']) for r in non_text):.2f}:1" if non_text else "—"
        lines.append(
            f"| {scheme} | {len(texts)} | {min_text} | {len(non_text)} | {min_non_text} |"
        )
    lines += [
        "",
        "## Detalle",
        "",
        "| Esquema | Sección | Fondo | Elemento | Ratio | Umbral | Estado |",
        "|---|---|---|---|---:|---:|---|",
    ]
    for row in rows:
        ok = "PASS" if float(row["ratio"]) + 1e-9 >= float(row["threshold"]) else "FAIL"
        if row["kind"] == "exception":
            ok = "EXCEPCIÓN"
        lines.append(
            "| {scheme} | {section} | {background} | {element} | {ratio:.2f}:1 | {threshold:.1f}:1 | {ok} |".format(
                scheme=row["scheme"],
                section=row["section"],
                background=row["background"],
                element=row["element"],
                ratio=float(row["ratio"]),
                threshold=float(row["threshold"]),
                ok=ok,
            )
        )
    lines += [
        "",
        "## Excepciones documentadas",
        "",
        "- `Color0` y `Color0Faint` de Konsole son el negro ANSI (fondo/relleno), no texto.",
        "- Los colores sintetizados por `[ColorEffects:Disabled]` de KDE quedan exentos como",
        "  estado deshabilitado; la paleta prohíbe usarlos para información necesaria.",
        "- `Crimson/Night Ink` (2.78:1) no se usa como primer plano de texto oscuro;",
        "  Crimson queda para rellenos con texto blanco/Pearl (6.64:1 / 5.57:1).",
        "- `Scarlet` no se usa como texto normal en Light ni como foco sobre Raised Plum;",
        "  se reserva a rellenos activos con texto blanco y hover decorativo (>=3:1).",
        "- `Blossom` no se usa como texto sobre fondos claros; en Dark es texto activo/enlace.",
        "- Ningún token amarillo/dorado existe en el Sistema Visual Zankou.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def run(root: Path, report: Path | None = None) -> None:
    if not (root / "branding/LICENSE").is_file():
        fail("falta branding/LICENSE")
    rows: list[dict[str, object]] = []
    _, scheme_names = validate_color_schemes(root, rows)
    print(f"OK: contraste de color schemes ({len(rows)} pares)")
    validate_konsole(root, rows)
    print("OK: esquema de Konsole")
    validate_docs_and_palette(root)
    validate_active_palette(root)
    print("OK: paleta canónica Zankou sin amarillo/dorado")
    validate_calamares(root)
    print("OK: assets de Calamares")
    wallpaper_ids = validate_wallpapers_metadata(root)
    validate_master_wallpaper_exports(root)
    print("OK: metadatos y exports de wallpapers")
    validate_look_and_feel(root, scheme_names, wallpaper_ids)
    print("OK: temas globales Dark/Light, splash, layout y previews")
    sddm_general, _ = validate_sddm(root)
    print("OK: SDDM theme.conf, metadata.desktop y preview")
    validate_package_metadata(root)
    staged = validate_staging(root, sddm_general, sorted(d.name for d in (root / KDE_THEME / "look-and-feel").iterdir() if d.is_dir()))
    for name, entries in staged.items():
        files = sum(1 for entry in entries.values() if entry["type"] == "file")
        links = sum(1 for entry in entries.values() if entry["type"] == "symlink")
        print(f"OK: staging {name} ({files} archivos, {links} enlaces)")
    if report is not None:
        generate_report(report, rows)
        print(f"OK: informe de contraste en {report}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default=str(ROOT))
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args()
    try:
        run(Path(args.root).resolve(), args.report)
    except ThemeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
