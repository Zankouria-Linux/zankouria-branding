#!/usr/bin/env python3
"""Pruebas positivas y negativas del validador de paquetes de branding."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VALIDATOR = ROOT / "tests/ci/validate_branding.py"


class BrandingValidationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="zankouria-validate-")
        self.root = Path(self.tmp.name) / "repo"
        shutil.copytree(
            ROOT,
            self.root,
            ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"),
        )

    def tearDown(self):
        self.tmp.cleanup()

    def validate(self):
        return subprocess.run(
            [sys.executable, str(self.root / "tests/ci/validate_branding.py"), str(self.root)],
            capture_output=True,
            text=True,
        )

    def test_current_repo_passes(self):
        proc = self.validate()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.count("OK: "), 3)

    def test_stale_srcinfo_rejected(self):
        pkgbuild = self.root / "packages/branding/zankouria-branding/PKGBUILD"
        text = pkgbuild.read_text(encoding="utf-8")
        pkgbuild.write_text(
            text.replace(
                'pkgdesc="Zankouria Linux logos, icons and login branding"',
                'pkgdesc="Zankouria Linux logos, icons and login branding (drift)"',
            ),
            encoding="utf-8",
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn(".SRCINFO desactualizado", proc.stderr)

    def test_missing_srcinfo_rejected(self):
        (self.root / "packages/branding/zankouria-branding/.SRCINFO").unlink()
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("falta", proc.stderr)
        self.assertIn(".SRCINFO", proc.stderr)

    def test_checksum_mismatch_rejected(self):
        tarball = self.root / "packages/branding/zankouria-branding/zankouria-branding-0.1.0.tar.gz"
        with tarball.open("ab") as handle:
            handle.write(b"corrupt")
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("checksum no coincide", proc.stderr)

    def test_missing_source_rejected(self):
        tarball = self.root / "packages/branding/zankouria-wallpapers/zankouria-wallpapers-0.1.0.tar.gz"
        tarball.unlink()
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("falta fuente", proc.stderr)

    def test_license_missing_rejected(self):
        base = self.root / "packages/branding/zankouria-branding"
        pkgbuild = base / "PKGBUILD"
        pkgbuild.write_text(
            "".join(
                line
                for line in pkgbuild.read_text(encoding="utf-8").splitlines(True)
                if not line.startswith("license=")
            ),
            encoding="utf-8",
        )
        srcinfo = base / ".SRCINFO"
        srcinfo.write_text(
            "".join(
                line
                for line in srcinfo.read_text(encoding="utf-8").splitlines(True)
                if not line.strip().startswith("license = ")
            ),
            encoding="utf-8",
        )
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("sin campo license", proc.stderr)

    def test_master_asset_drift_rejected(self):
        asset = self.root / "branding/boot.svg"
        asset.write_text(asset.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        proc = self.validate()
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("contenido del tarball difiere del original", proc.stderr)

    def test_reproducible_builder_check_passes(self):
        proc = subprocess.run(
            [sys.executable, str(self.root / "scripts/build_tarballs.py"), "--check"],
            cwd=self.root,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.count("OK: reproducible"), 3)

    def test_reproducible_builder_detects_stale_package_file(self):
        target = self.root / "packages/branding/zankouria-branding/calamares/stylesheet.qss"
        target.write_text(target.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, str(self.root / "scripts/build_tarballs.py"), "--check"],
            cwd=self.root,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("no reproducible o desactualizado", proc.stderr + proc.stdout)
        validated = self.validate()
        self.assertNotEqual(validated.returncode, 0)

    def test_tarball_includes_calamares_branding_assets(self):
        import tarfile

        tarball = (
            self.root
            / "packages/branding/zankouria-branding/zankouria-branding-0.1.0.tar.gz"
        )
        with tarfile.open(tarball, "r:gz") as archive:
            names = {member.name for member in archive.getmembers()}
        for filename in (
            "branding.desc", "stylesheet.qss", "logo.png", "icon.png",
            "welcome.png", "wallpaper.png",
        ):
            self.assertIn(
                f"zankouria-branding-0.1.0/calamares/{filename}",
                names,
            )


if __name__ == "__main__":
    unittest.main()
