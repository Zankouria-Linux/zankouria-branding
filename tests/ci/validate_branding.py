#!/usr/bin/env python3
"""Valida PKGBUILDs, .SRCINFO, fuentes, checksums, licencias y tarballs de branding."""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def parse_srcinfo(text: str) -> dict[str, list[str]]:
    fields: dict[str, list[str]] = {}
    for line in text.splitlines():
        if " = " not in line:
            continue
        key, value = line.strip().split(" = ", 1)
        fields.setdefault(key, []).append(value)
    return fields


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_package(
    pkgdir: Path, root: Path, expected_license: str, master_license: bytes
) -> None:
    rel_dir = pkgdir.relative_to(root)
    srcinfo_path = pkgdir / ".SRCINFO"
    if not srcinfo_path.is_file():
        fail(f"falta {rel_dir / '.SRCINFO'}")
    proc = subprocess.run(
        ["makepkg", "--printsrcinfo"],
        cwd=pkgdir,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if proc.returncode != 0:
        fail(
            f"makepkg --printsrcinfo fallo en {rel_dir}: {proc.stderr.strip()}"
        )
    if srcinfo_path.read_text(encoding="utf-8") != proc.stdout:
        fail(f".SRCINFO desactualizado respecto de PKGBUILD en {rel_dir}")
    fields = parse_srcinfo(proc.stdout)

    licenses = fields.get("license", [])
    if not licenses:
        fail(f"PKGBUILD sin campo license en {rel_dir}")
    if expected_license not in licenses:
        fail(
            f"license de {rel_dir} no declara {expected_license}: "
            f"{licenses!r}"
        )

    sources = fields.get("source", [])
    sums = fields.get("sha256sums", [])
    if not sources or len(sources) != len(sums):
        fail(f"source/sha256sums ausentes o desalineados en {rel_dir}")
    pkgname = fields.get("pkgname", [""])[0]
    pkgver = fields.get("pkgver", [""])[0]
    if not pkgname or not pkgver:
        fail(f"pkgname/pkgver ausentes en {rel_dir}")
    top = f"{pkgname}-{pkgver}"

    for source, expected_sum in zip(sources, sums):
        if "://" in source or "::" in source or "/" in source:
            fail(f"fuente no local o con ruta no permitida en {rel_dir}: {source!r}")
        if source in ("", ".", ".."):
            fail(f"nombre de fuente invalido en {rel_dir}: {source!r}")
        if not re.fullmatch(r"[0-9a-f]{64}", expected_sum):
            fail(f"sha256sums invalido para {source} en {rel_dir}")
        source_path = pkgdir / source
        if not source_path.is_file():
            fail(f"falta fuente {rel_dir / source}")
        if sha256(source_path) != expected_sum:
            fail(f"checksum no coincide para {rel_dir / source}")

        try:
            with tarfile.open(source_path, "r:gz") as archive:
                members = archive.getmembers()
                if not members:
                    fail(f"tarball vacio: {rel_dir / source}")
                seen: set[str] = set()
                license_found = False
                for member in members:
                    name = member.name.rstrip("/")
                    path = Path(name)
                    if (
                        not name
                        or path.is_absolute()
                        or ".." in path.parts
                        or name in seen
                    ):
                        fail(f"entrada de tarball invalida en {source}: {member.name!r}")
                    seen.add(name)
                    if (
                        member.issym()
                        or member.islnk()
                        or member.isdev()
                        or member.isfifo()
                    ):
                        fail(f"tipo de entrada no permitido en {source}: {member.name!r}")
                    if member.mtime != 1767225600:
                        fail(f"mtime no reproducible en {source}: {member.name!r} ({member.mtime})")
                    if member.uid != 0 or member.gid != 0 or member.uname or member.gname:
                        fail(f"propietario no normalizado en {source}: {member.name!r}")
                    if member.isdir():
                        continue
                    if not member.isfile():
                        fail(f"tipo de entrada no permitido en {source}: {member.name!r}")
                    if path.parts[0] != top:
                        fail(
                            f"raiz inesperada en {source}: {member.name!r} "
                            f"(se esperaba {top}/)"
                        )
                    rel = Path(*path.parts[1:])
                    data = archive.extractfile(member).read()
                    if rel == Path("branding/LICENSE"):
                        license_found = True
                        if data != master_license:
                            fail(f"branding/LICENSE del tarball difiere en {rel_dir}")
                    master = (root / rel) if rel.parts[0] == "branding" else (pkgdir / rel)
                    if not master.is_file():
                        fail(
                            f"archivo del tarball sin original en el repo: "
                            f"{source}:{rel}"
                        )
                    if master.read_bytes() != data:
                        fail(
                            f"contenido del tarball difiere del original: "
                            f"{source}:{rel}"
                        )
                if not license_found:
                    fail(f"tarball sin branding/LICENSE: {rel_dir / source}")
        except (tarfile.TarError, OSError, EOFError) as exc:
            fail(f"tarball invalido {rel_dir / source}: {exc}")

    print(f"OK: {rel_dir / 'PKGBUILD'}")


def main() -> int:
    root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT
    license_path = root / "branding/LICENSE"
    if not license_path.is_file():
        fail(f"falta {license_path}")
    master_license = license_path.read_bytes()
    match = re.search(
        r"SPDX-License-Identifier:\s*([A-Za-z0-9.+-]+)",
        master_license.decode("utf-8"),
    )
    if not match:
        fail("branding/LICENSE sin SPDX-License-Identifier")
    expected_license = match.group(1)

    pkgbuilds = sorted((root / "packages/branding").glob("*/PKGBUILD"))
    if not pkgbuilds:
        fail("no se encontraron PKGBUILDs en packages/branding/*/")
    for pkgbuild in pkgbuilds:
        validate_package(pkgbuild.parent, root, expected_license, master_license)

    builder = root / "scripts/build_tarballs.py"
    if not builder.is_file():
        fail("falta scripts/build_tarballs.py")
    proc = subprocess.run(
        [sys.executable, str(builder), "--check"],
        cwd=root,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if proc.returncode != 0:
        fail(
            "tarballs no reproducibles o .SRCINFO/checksums desactualizados: "
            f"{(proc.stderr or proc.stdout).strip()}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
