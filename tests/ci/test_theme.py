#!/usr/bin/env python3
"""Pruebas positivas y negativas de contraste, temas KDE/SDDM/Konsole, paleta y empaquetado."""

import hashlib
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

APPROVED_LOGO_HASHES = {
    "branding/logo-horizontal.svg": "6055ddf46f837e04f6fd23085d1f9c1678ec862cbe80df7bd47cf6028d860f53",
    "branding/logo-vertical.svg": "f0640b8e85ad9795c11c84efad2442844549f5e464ad3ae01d1debd45414b50f",
    "branding/logo-mono-light.svg": "f75ed230dda0f34be93c27c4fdbf74ecf0c7216d0fa76cc860f07025cef4a815",
    "branding/logo-mono-dark.svg": "bbe98c8e2724119e807982054b3a05e63d626bf698d7572dc9458651b534ab78",
    "branding/logo-crimson.svg": "32f6ce832065704723eb62b9c8779ccc269465f9a5fe9d112de8726a22a80980",
    "branding/symbol.svg": "eb0a64443e971e92bce33f13b8f51792b371c3d96ec75ed98e7d6801f642ae20",
    "branding/app-icon.svg": "826ed2eccb6095614fad525d896fab302d6a269fbca51bc96b5844989e13f19f",
    "branding/installer.svg": "526b1e987b7c6bbe53cd5fa0da60d20b0fbf2799ba1e4829d0ad96e337101b2a",
    "branding/boot.svg": "85546eacbeb83bf3945563b84b5d595fcd62e7291cfe7d28d3dccf7f76df4a52",
    "branding/exports/zankouria-icon-1024.png": "1ab65f7c02185e45ff340c4ac42760d2aec1bfc5e13a35f3b4b0b4a7914d471d",
    "branding/exports/zankouria-icon-128.png": "86f550f49563f603e27e6f6b27ee2372d8b070ed1e10972f21ffc25c71b8b04d",
    "branding/exports/zankouria-icon-16.png": "ba56c8c2217550957cc4055d38dc9d072779b0454785b9fab210e7aaad77c9b7",
    "branding/exports/zankouria-icon-256.png": "0a96aa1c522152235871dd5311f96b2a9b7c49b35c919d59c3bdf4a64c7eecbf",
    "branding/exports/zankouria-icon-32.png": "e556325a70cecd59d30a4144c953a4faf62ed9d35acf5cf4456348c9dbe00a38",
    "branding/exports/zankouria-icon-48.png": "e26afd6cfa755d2dd5d267bc337a330a4d9dba51a31fa969f8fe794d22a4b553",
    "branding/exports/zankouria-icon-512.png": "c6a81dda633c5f5afc5d2228c548f500b86b7dce322252b19b90fd878602c89a",
    "branding/exports/zankouria-icon-64.png": "3b8fe27e9ccbd9ecaca4c12f9ba1b334ce2e17988cdc7690b8906d234d5d8504",
    "branding/exports/symbol-1024.png": "8ac530be5e101faae72efb9d472049deffa1a67fbdb5f47eebb6a9ba794053cd",
    "branding/exports/symbol-128.png": "f831ce30e15b5b7e28388ad18243d3d6de3e99fd61bc520ec5678fd43723a35c",
    "branding/exports/symbol-16.png": "b6748fc03a17e39d6cfcca10eb19d24de0ae1ccc2dbb5045c11f76e3fff04bcd",
    "branding/exports/symbol-256.png": "6e7ad60eeb0205f6440254ed7ab0051673128e20e71305f8855a2910b98bab8d",
    "branding/exports/symbol-32.png": "f7894a926ede4c467d63d0379fe417d59478935f680ddd6623774abfa01f0530",
    "branding/exports/symbol-48.png": "a47485940b01defae35e2032b2ffd653a9d23b67716c6c3097839d99738f6be6",
    "branding/exports/symbol-512.png": "6c68e48d1de98a1a456969e8bba84fa77a67770ddd5fb58d1c02e3204065d74f",
    "branding/exports/symbol-64.png": "f76e90c257f9b8334bddb5a2cb1e1fe3d065fcbdae8020b3ccc48e6ada1276e9",
    "branding/exports/logo-crimson-1024.png": "af75f924008083321ad85c7476ba5d874f9c734a922bc02d71f50c80938dc30f",
    "branding/exports/logo-horizontal-1024.png": "99967e6f4da7dbf8af22c14c06cc22f41796d49216982d878b51ac43c3d4efd3",
    "branding/exports/logo-horizontal-256.png": "97887f18c422a50cc52f787e11da0e6883ff1f2859c4e44619af105801742fe8",
    "branding/exports/logo-horizontal-512.png": "58aa826bc7f1757e38448649dd2143a0a99cc15b49a3f63c2023877dd5b897ac",
    "branding/exports/logo-mono-dark-1024.png": "018c53e7e62bea12a70be27d2b8ed86d54ac45e40893a4f619efeb216e1e7c7d",
    "branding/exports/logo-mono-light-1024.png": "5bcfc3aedeea1943fa2719bb396eb50545ea8d17ac5e8386f23ea1c3ab6c705d",
    "branding/exports/logo-vertical-1024.png": "1ccd0765bad5e67d473adbb4af8017528912661e7541a37b803f7d461e9b3889",
    "branding/exports/installer-1200.png": "1add77eca2dbc6f66e392b09ea99d3c04d69dfc36f54df8918a018bda18cfe16",
    "branding/exports/boot-1024.png": "ef0fcac679c6f1c4b3cb31c2b3b1d233d8c921b912939bfb4ea42afeced5169a",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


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
            "OK: paleta canónica Zankou sin amarillo/dorado",
            "OK: assets de Calamares",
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
            "Crimson/Night Ink",
        ):
            self.assertIn(token, text)
        self.assertNotIn("Gold / Obsidian", text)

    def test_low_contrast_dark_active_rejected(self):
        self.replace(
            "packages/branding/zankouria-kde-theme/ZankouriaDark.colors",
            "ForegroundActive=220,168,194",
            "ForegroundActive=196,66,96",
            all_occurrences=True,
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("contraste insuficiente", proc.stderr)
        self.assertIn("ForegroundActive", proc.stderr)

    def test_low_contrast_light_visited_rejected(self):
        self.replace(
            "packages/branding/zankouria-kde-theme/ZankouriaLight.colors",
            "ForegroundVisited=73,54,81",
            "ForegroundVisited=182,166,208",
            all_occurrences=True,
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("contraste insuficiente", proc.stderr)
        self.assertIn("ForegroundVisited", proc.stderr)

    def test_low_contrast_selection_rejected(self):
        self.replace(
            "packages/branding/zankouria-kde-theme/ZankouriaDark.colors",
            "[Colors:Selection]\nBackgroundNormal=169,45,75\nBackgroundAlternate=73,54,81\n",
            "[Colors:Selection]\nBackgroundNormal=220,168,194\nBackgroundAlternate=73,54,81\n",
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Colors:Selection", proc.stderr)
        self.assertIn("contraste insuficiente", proc.stderr)

    def test_low_contrast_focus_rejected(self):
        self.replace(
            "packages/branding/zankouria-kde-theme/ZankouriaDark.colors",
            "DecorationFocus=182,166,208",
            "DecorationFocus=117,96,143",
            all_occurrences=True,
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("foco", proc.stderr)
        self.assertIn("contraste insuficiente", proc.stderr)

    def test_stale_skel_kdeglobals_rejected(self):
        self.replace(
            "packages/branding/zankouria-kde-theme/skel/kdeglobals",
            "ForegroundNormal=236,234,242",
            "ForegroundNormal=252,252,252",
            all_occurrences=True,
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("skel/kdeglobals desactualizado", proc.stderr)

    def test_canonical_scheme_token_drift_rejected(self):
        self.replace(
            "packages/branding/zankouria-kde-theme/ZankouriaDark.colors",
            "BackgroundNormal=20,19,27",
            "BackgroundNormal=21,19,27",
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("token canónico incorrecto", proc.stderr)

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

    def test_forbidden_gold_in_splash_rejected(self):
        self.replace(
            "packages/branding/zankouria-kde-theme/look-and-feel/org.zankouria.desktop/contents/splash/Splash.qml",
            "#14131B",
            "#B49A68",
            all_occurrences=True,
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("color prohibido", proc.stderr)

    def test_gold_like_warning_in_calamares_rejected(self):
        self.replace(
            "packages/branding/zankouria-branding/calamares/stylesheet.qss",
            "#B6A6D0",
            "#F2C14E",
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("color prohibido", proc.stderr)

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
            "[Color1Faint]\nColor=217,117,140",
            "[Color1Faint]\nColor=44,38,56",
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

    def test_missing_calamares_asset_rejected(self):
        (
            self.root
            / "packages/branding/zankouria-branding/calamares/wallpaper.png"
        ).unlink()
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("Calamares", proc.stderr)

    def test_calamares_invalid_component_rejected(self):
        self.replace(
            "packages/branding/zankouria-branding/calamares/branding.desc",
            "componentName: zankouria",
            "componentName: otra",
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("componentName: zankouria", proc.stderr)

    def test_calamares_missing_slideshow_rejected(self):
        self.replace(
            "packages/branding/zankouria-branding/calamares/branding.desc",
            "slideshow: []\n",
            "",
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("clave obligatoria slideshow", proc.stderr)

    def test_docs_missing_canonical_token_rejected(self):
        self.replace(
            "branding/palette.md",
            "#14131B",
            "#14131C",
            all_occurrences=True,
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("falta token canónico", proc.stderr)

    def test_wallpaper_generator_reproducible_and_preserves_logos(self):
        before_wallpapers = {
            path.name: sha256(path)
            for path in sorted((self.root / "branding").glob("wallpaper-*.svg"))
        }
        before_logos = {
            rel: sha256(self.root / rel) for rel in APPROVED_LOGO_HASHES
        }
        proc = subprocess.run(
            [sys.executable, str(self.root / "branding/generate.py")],
            cwd=self.root,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        after_wallpapers = {
            path.name: sha256(path)
            for path in sorted((self.root / "branding").glob("wallpaper-*.svg"))
        }
        self.assertEqual(before_wallpapers, after_wallpapers)
        after_logos = {
            rel: sha256(self.root / rel) for rel in APPROVED_LOGO_HASHES
        }
        self.assertEqual(before_logos, after_logos)

    def test_approved_logos_unchanged(self):
        for rel, expected in APPROVED_LOGO_HASHES.items():
            self.assertEqual(sha256(ROOT / rel), expected, rel)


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
    printf 'Image=file://%s\\n' "$1" > "$HOME/.config/plasma-org.kde.plasma.desktop-appletsrc"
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
            "--file ksplashrc --group KSplash --key Theme org.zankouria.desktop",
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

    def test_light_scheme_uses_light_assets(self):
        config = self.home / ".config"
        config.mkdir()
        (config / "kdeglobals").write_text("[General]\nColorScheme=ZankouriaLight\n", encoding="utf-8")
        proc = self.run_script(True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        calls = self.log.read_text(encoding="utf-8")
        self.assertIn("plasma-apply-colorscheme ZankouriaLight", calls)
        self.assertIn(
            "plasma-apply-wallpaperimage /usr/share/wallpapers/ZankouriaLight/contents/images/3840x2160.png",
            calls,
        )
        self.assertIn("--key Theme org.zankouria.light.desktop", calls)
        self.assertTrue((self.home / ".config/zankouria-theme.applied").is_file())

    def test_custom_preferences_are_not_overwritten(self):
        config = self.home / ".config"
        config.mkdir()
        (config / "kdeglobals").write_text("[General]\nColorScheme=BreezeDark\n", encoding="utf-8")
        (config / "plasmarc").write_text("[Theme]\nname=Breeze\n", encoding="utf-8")
        proc = self.run_script(True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        calls = self.log.read_text(encoding="utf-8")
        self.assertNotIn("plasma-apply-colorscheme", calls)
        self.assertNotIn("plasma-apply-desktoptheme", calls)
        log = (config / "zankouria-theme.log").read_text(encoding="utf-8")
        self.assertIn("respetando ColorScheme existente: BreezeDark", log)
        self.assertIn("respetando Plasma style existente: Breeze", log)
        self.assertTrue((config / "zankouria-theme.applied").is_file())

    def test_no_root_or_gnome_commands(self):
        text = THEME_APPLY.read_text(encoding="utf-8")
        for forbidden in ("sudo", "pkexec", "gsettings", "dconf", "X-GNOME", "gnome", "/etc/"):
            self.assertNotIn(forbidden, text.lower())
        self.assertTrue(text.startswith("#!/bin/sh\n"))


if __name__ == "__main__":
    unittest.main()
