#!/usr/bin/env python3
"""Pruebas positivas y negativas de contraste, temas KDE/SDDM/Konsole y empaquetado."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VALIDATOR = ROOT / "tests/ci/validate_theme.py"
THEME_APPLY = ROOT / "packages/branding/zankouria-kde-theme/bin/zankouria-theme-apply"


class ThemeValidatorTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="zankouria-theme-test-")
        self.root = Path(self.tmp.name) / "repo"
        shutil.copytree(
            ROOT,
            self.root,
            ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"),
        )

    def tearDown(self):
        self.tmp.cleanup()

    def validate(self, *extra):
        return subprocess.run(
            [
                sys.executable,
                str(self.root / "tests/ci/validate_theme.py"),
                str(self.root),
                *extra,
            ],
            capture_output=True,
            text=True,
        )

    def replace(self, rel, old, new, all_occurrences=False):
        path = self.root / rel
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text, rel)
        if all_occurrences:
            path.write_text(text.replace(old, new), encoding="utf-8")
        else:
            path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def test_current_repo_passes_all_checks(self):
        proc = self.validate()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        for token in (
            "OK: contraste de color schemes",
            "OK: esquema de Konsole",
            "OK: temas globales Dark/Light",
            "OK: SDDM theme.conf",
            "OK: staging zankouria-branding",
            "OK: staging zankouria-kde-theme",
            "OK: staging zankouria-wallpapers",
        ):
            self.assertIn(token, proc.stdout)

    def test_contrast_report_is_generated(self):
        report = Path(self.tmp.name) / "contrast-report.md"
        proc = self.validate("--report", str(report))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        text = report.read_text(encoding="utf-8")
        for token in (
            "# Informe de contraste WCAG 2.2",
            "ZankouriaDark",
            "ZankouriaLight",
            "Konsole",
            "EXCEPCIÓN",
            "## Detalle",
        ):
            self.assertIn(token, text)

    def test_low_contrast_dark_active_rejected(self):
        self.replace(
            "packages/branding/zankouria-kde-theme/ZankouriaDark.colors",
            "ForegroundActive=217,154,174",
            "ForegroundActive=198,75,101",
            all_occurrences=True,
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("contraste insuficiente", proc.stderr)
        self.assertIn("ForegroundActive", proc.stderr)

    def test_low_contrast_light_visited_rejected(self):
        self.replace(
            "packages/branding/zankouria-kde-theme/ZankouriaLight.colors",
            "ForegroundVisited=107,76,134",
            "ForegroundVisited=133,106,159",
            all_occurrences=True,
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("contraste insuficiente", proc.stderr)
        self.assertIn("ForegroundVisited", proc.stderr)

    def test_low_contrast_selection_rejected(self):
        self.replace(
            "packages/branding/zankouria-kde-theme/ZankouriaDark.colors",
            "[Colors:Selection]\nBackgroundNormal=168,50,76\nBackgroundAlternate=142,42,66\n",
            "[Colors:Selection]\nBackgroundNormal=183,125,149\nBackgroundAlternate=142,42,66\n",
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Colors:Selection", proc.stderr)
        self.assertIn("contraste insuficiente", proc.stderr)

    def test_low_contrast_focus_rejected(self):
        self.replace(
            "packages/branding/zankouria-kde-theme/ZankouriaDark.colors",
            "DecorationFocus=196,179,219",
            "DecorationFocus=133,106,159",
            all_occurrences=True,
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("foco", proc.stderr)
        self.assertIn("contraste insuficiente", proc.stderr)

    def test_stale_skel_kdeglobals_rejected(self):
        self.replace(
            "packages/branding/zankouria-kde-theme/skel/kdeglobals",
            "ForegroundNormal=213,215,224",
            "ForegroundNormal=252,252,252",
            all_occurrences=True,
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("skel/kdeglobals desactualizado", proc.stderr)

    def test_breeze_splash_reference_rejected(self):
        self.replace(
            "packages/branding/zankouria-kde-theme/look-and-feel/org.zankouria.desktop/contents/defaults",
            "Theme=org.zankouria.desktop",
            "Theme=org.kde.breeze.desktop",
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Breeze", proc.stderr)

    def test_missing_splash_rejected(self):
        (
            self.root
            / "packages/branding/zankouria-kde-theme/look-and-feel/org.zankouria.desktop/contents/splash/Splash.qml"
        ).unlink()
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Splash.qml", proc.stderr)

    def test_sddm_unsupported_key_rejected(self):
        path = self.root / "packages/branding/zankouria-branding/sddm/theme.conf"
        path.write_text(path.read_text(encoding="utf-8") + "claveInventada=true\n", encoding="utf-8")
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("no soportadas", proc.stderr)

    def test_sddm_missing_background_rejected(self):
        self.replace(
            "packages/branding/zankouria-branding/sddm/theme.conf",
            "background=/usr/share/wallpapers/Zankouria/contents/images/3840x2160.png",
            "background=/usr/share/wallpapers/Zankouria/contents/images/7680x4320.png",
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("SDDM background", proc.stderr)
        self.assertIn("7680x4320.png", proc.stderr)

    def test_konsole_low_contrast_rejected(self):
        self.replace(
            "packages/branding/zankouria-kde-theme/konsole/Zankouria.colorscheme",
            "[Color1Faint]\nColor=224,96,96",
            "[Color1Faint]\nColor=48,43,56",
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Konsole", proc.stderr)
        self.assertIn("contraste insuficiente", proc.stderr)

    def test_duplicate_wallpaper_variant_rejected(self):
        exports = self.root / "branding/exports"
        shutil.copyfile(
            exports / "wallpaper-dark-1920x1080.png",
            exports / "wallpaper-alt-1920x1080.png",
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("variantes de wallpaper duplicadas", proc.stderr)

    def test_missing_wallpaper_dependency_rejected(self):
        srcinfo = self.root / "packages/branding/zankouria-branding/.SRCINFO"
        lines = [
            line
            for line in srcinfo.read_text(encoding="utf-8").splitlines(True)
            if line.strip() != "depends = zankouria-wallpapers"
        ]
        srcinfo.write_text("".join(lines), encoding="utf-8")
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("debe depender de zankouria-wallpapers", proc.stderr)

    def test_gnome_autostart_remnant_rejected(self):
        path = self.root / "packages/branding/zankouria-kde-theme/autostart/zankouria-theme.desktop"
        path.write_text(
            path.read_text(encoding="utf-8") + "X-GNOME-Autostart-enabled=true\n",
            encoding="utf-8",
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("GNOME", proc.stderr)

    def test_bad_wallpaper_metadata_id_rejected(self):
        self.replace(
            "packages/branding/zankouria-wallpapers/metadata-alt.json",
            '"Id": "ZankouriaAlt"',
            '"Id": "Zankouria"',
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("KPlugin.Id debe ser ZankouriaAlt", proc.stderr)

    def test_menu_launcher_icon_not_branded_rejected(self):
        self.replace(
            "packages/branding/zankouria-kde-theme/look-and-feel/org.zankouria.desktop/contents/layouts/org.kde.plasma.desktop-layout.js",
            'kickoff.writeConfig("icon", "zankouria")',
            'kickoff.writeConfig("icon", "start-here-kde")',
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("icono propio zankouria", proc.stderr)


class ThemeApplyScriptTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="zankouria-theme-apply-")
        self.home = Path(self.tmp.name) / "home"
        self.home.mkdir()
        self.fakebin = Path(self.tmp.name) / "bin"
        self.fakebin.mkdir()
        self.log = Path(self.tmp.name) / "calls.log"
        stub = """#!/bin/sh
name=$(basename "$0")
printf '%s\\n' "$name $*" >> "$FAKE_LOG"
if [ "$name" = "plasma-apply-wallpaperimage" ] && [ "${FAKE_WALLPAPER_OK:-0}" = "1" ]; then
    mkdir -p "$HOME/.config"
    printf '%s\\n' 'Image=file:///usr/share/wallpapers/Zankouria/contents/images/3840x2160.png' > "$HOME/.config/plasma-org.kde.plasma.desktop-appletsrc"
fi
exit 0
"""
        for name in (
            "gdbus",
            "sleep",
            "plasma-apply-colorscheme",
            "plasma-apply-desktoptheme",
            "plasma-apply-wallpaperimage",
            "kwriteconfig6",
        ):
            path = self.fakebin / name
            path.write_text(stub, encoding="utf-8")
            path.chmod(0o755)

    def tearDown(self):
        self.tmp.cleanup()

    def run_script(self, wallpaper_ok):
        env = {
            "HOME": str(self.home),
            "PATH": f"{self.fakebin}:/usr/bin:/bin",
            "FAKE_LOG": str(self.log),
            "FAKE_WALLPAPER_OK": "1" if wallpaper_ok else "0",
        }
        return subprocess.run(
            ["sh", str(THEME_APPLY)],
            capture_output=True,
            text=True,
            env=env,
        )

    def test_first_run_applies_theme_lockscreen_and_marks(self):
        proc = self.run_script(True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue((self.home / ".config/zankouria-theme.applied").is_file())
        self.assertTrue((self.home / ".config/zankouria-theme.log").is_file())
        calls = self.log.read_text(encoding="utf-8")
        for token in (
            "plasma-apply-colorscheme ZankouriaDark",
            "plasma-apply-desktoptheme Zankouria",
            "plasma-apply-wallpaperimage /usr/share/wallpapers/Zankouria/contents/images/3840x2160.png",
            "--file kscreenlockerrc --group Greeter --key WallpaperPlugin org.kde.image",
            "--file kscreenlockerrc --group Greeter --group Wallpaper --group org.kde.image --group General --key Image /usr/share/wallpapers/Zankouria/contents/images/3840x2160.png",
        ):
            self.assertIn(token, calls)
        count_before = len(calls.splitlines())
        second = self.run_script(True)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(len(self.log.read_text(encoding="utf-8").splitlines()), count_before)

    def test_retries_when_wallpaper_not_confirmed(self):
        proc = self.run_script(False)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse((self.home / ".config/zankouria-theme.applied").exists())
        calls = self.log.read_text(encoding="utf-8")
        self.assertIn("kwriteconfig6 --file kscreenlockerrc", calls)
        self.assertIn("plasma-apply-wallpaperimage", calls)


if __name__ == "__main__":
    unittest.main()
