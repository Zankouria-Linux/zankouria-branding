#!/usr/bin/env python3
"""Genera tarballs reproducibles, sha256sums y .SRCINFO de los paquetes de branding.

Uso:
  python3 scripts/build_tarballs.py           # regenera tarballs, checksums y .SRCINFO
  python3 scripts/build_tarballs.py --check   # verifica reproducibilidad sin escribir
"""

from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXED_MTIME = "1767225600"

# Patrones relativos a la raíz del repositorio para activos maestros de branding/.
ROOT_PATTERNS: dict[str, tuple[str, ...]] = {
    "zankouria-branding": (
        "branding/LICENSE",
        "branding/app-icon.svg",
        "branding/boot.svg",
        "branding/installer.svg",
        "branding/logo-horizontal.svg",
        "branding/logo-vertical.svg",
        "branding/palette.md",
        "branding/symbol.svg",
        "branding/exports/zankouria-icon-*.png",
    ),
    "zankouria-kde-theme": (
        "branding/LICENSE",
        "branding/symbol.svg",
    ),
    "zankouria-wallpapers": (
        "branding/LICENSE",
        "branding/exports/wallpaper-*.png",
    ),
}

# Patrones relativos al directorio de cada paquete (archivos propios).
OWN_PATTERNS: dict[str, tuple[str, ...]] = {
    "zankouria-branding": (
        "sddm/*",
        "calamares/*",
    ),
    "zankouria-kde-theme": (
        "ZankouriaDark.colors",
        "ZankouriaLight.colors",
        "autostart/*",
        "bin/*",
        "desktoptheme/*",
        "konsole/*",
        "look-and-feel/**/*",
        "skel/*",
    ),
    "zankouria-wallpapers": (
        "metadata.json",
        "metadata-alt.json",
        "metadata-light.json",
        "metadata-minimal.json",
    ),
}

PKG_DIRS = {
    name: ROOT / "packages/branding" / name for name in ROOT_PATTERNS
}


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def package_version(pkgdir: Path) -> str:
    text = (pkgdir / "PKGBUILD").read_text(encoding="utf-8")
    match = re.search(r"^pkgver=([^\s]+)\s*$", text, re.MULTILINE)
    if not match:
        fail(f"pkgver ausente en {pkgdir / 'PKGBUILD'}")
    return match.group(1)


def collect_files(name: str) -> list[tuple[Path, Path]]:
    pkgdir = PKG_DIRS[name]
    entries: dict[Path, Path] = {}
    for pattern in ROOT_PATTERNS[name]:
        matches = sorted(p for p in ROOT.glob(pattern) if p.is_file())
        if not matches:
            fail(f"{name}: sin archivos para patrón raíz {pattern!r}")
        for path in matches:
            entries[path.relative_to(ROOT)] = path
    for pattern in OWN_PATTERNS[name]:
        matches = sorted(
            p
            for p in pkgdir.glob(pattern)
            if p.is_file() and not any(part.startswith(".") for part in p.relative_to(pkgdir).parts)
        )
        if not matches:
            fail(f"{name}: sin archivos para patrón propio {pattern!r}")
        for path in matches:
            entries[path.relative_to(pkgdir)] = path
    return [(src, rel) for rel, src in sorted(entries.items())]


def build_tarball(name: str, tmp: Path) -> Path:
    pkgdir = PKG_DIRS[name]
    version = package_version(pkgdir)
    top = f"{name}-{version}"
    stage = tmp / name / "stage"
    topdir = stage / top
    if topdir.exists():
        shutil.rmtree(topdir)
    topdir.mkdir(parents=True, mode=0o755)
    for src, rel in collect_files(name):
        dst = topdir / rel
        dst.parent.mkdir(parents=True, exist_ok=True, mode=0o755)
        for parent in [dst.parent, *dst.parents]:
            if parent == stage:
                break
            parent.chmod(0o755)
        shutil.copyfile(src, dst)
        mode = 0o755 if (src.stat().st_mode & 0o111) else 0o644
        dst.chmod(mode)
    tar_path = tmp / name / f"{top}.tar"
    out_path = tmp / name / f"{top}.tar.gz"
    subprocess.run(
        [
            "tar", "--sort=name", f"--mtime=@{FIXED_MTIME}",
            "--owner=0", "--group=0", "--numeric-owner",
            "--format=gnu", "-cf", str(tar_path), "-C", str(stage), top,
        ],
        check=True,
        capture_output=True,
    )
    with out_path.open("wb") as handle:
        subprocess.run(["gzip", "-n", "-9", "-c", str(tar_path)], check=True, stdout=handle)
    return out_path


def expected_srcinfo(pkgdir: Path) -> str:
    proc = subprocess.run(
        ["makepkg", "--printsrcinfo"],
        cwd=pkgdir,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if proc.returncode != 0:
        fail(f"makepkg --printsrcinfo falló en {pkgdir}: {proc.stderr.strip()}")
    return proc.stdout


def update_pkgbuild_sum(pkgbuild: Path, digest: str) -> None:
    text = pkgbuild.read_text(encoding="utf-8")
    updated, count = re.subn(
        r"^sha256sums=\('([0-9a-f]{64})'\)[ \t]*$",
        f"sha256sums=('{digest}')",
        text,
        count=1,
        flags=re.MULTILINE,
    )
    if count != 1:
        fail(f"no se pudo actualizar sha256sums en {pkgbuild}")
    pkgbuild.write_text(updated, encoding="utf-8")


def validate_tarball_metadata(tarball: Path, top: str) -> None:
    with tarfile.open(tarball, "r:gz") as archive:
        members = archive.getmembers()
    names = [m.name.rstrip("/") for m in members]
    if names != sorted(names):
        fail(f"{tarball}: miembros no ordenados")
    for member in members:
        if member.mtime != int(FIXED_MTIME):
            fail(f"{tarball}: mtime no fijo en {member.name}")
        if member.uid != 0 or member.gid != 0 or member.uname or member.gname:
            fail(f"{tarball}: propietario no normalizado en {member.name}")
        if member.name.rstrip("/").split("/")[0] != top:
            fail(f"{tarball}: raíz inesperada en {member.name}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    tmp = Path(tempfile.mkdtemp(prefix="zankouria-build-tarballs-"))
    try:
        for name in ROOT_PATTERNS:
            pkgdir = PKG_DIRS[name]
            version = package_version(pkgdir)
            top = f"{name}-{version}"
            built = build_tarball(name, tmp)
            digest = sha256(built)
            validate_tarball_metadata(built, top)
            target = pkgdir / built.name
            if args.check:
                if not target.is_file():
                    fail(f"falta tarball {target}")
                if sha256(target) != digest:
                    fail(f"tarball no reproducible o desactualizado: {target}")
                pkgbuild = (pkgdir / "PKGBUILD").read_text(encoding="utf-8")
                if f"sha256sums=('{digest}')" not in pkgbuild:
                    fail(f"sha256sums desactualizado en {pkgdir / 'PKGBUILD'}")
                srcinfo_path = pkgdir / ".SRCINFO"
                if not srcinfo_path.is_file() or srcinfo_path.read_text(encoding="utf-8") != expected_srcinfo(pkgdir):
                    fail(f".SRCINFO desactualizado en {pkgdir}")
                print(f"OK: reproducible {target.relative_to(ROOT)} ({digest[:12]}…)")
            else:
                shutil.copyfile(built, target)
                update_pkgbuild_sum(pkgdir / "PKGBUILD", digest)
                (pkgdir / ".SRCINFO").write_text(expected_srcinfo(pkgdir), encoding="utf-8")
                print(f"OK: {target.relative_to(ROOT)} sha256={digest}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
