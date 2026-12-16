# zankouria-branding

Identidad visual de Zankouria Linux: SVG, exportaciones PNG, paleta,
wallpapers y los PKGBUILDs que empaquetan esos recursos.

## Contenido

- `branding/`: fuentes SVG, exportaciones PNG, paleta y licencia.
- `packages/branding/zankouria-branding/`: logos, iconos y tema SDDM.
- `packages/branding/zankouria-kde-theme/`: esquemas de color y global theme.
- `packages/branding/zankouria-wallpapers/`: fondos de escritorio.

## Fuentes de los paquetes

Cada PKGBUILD es autocontenido y declara un único tarball reproducible
`<pkgname>-0.1.0.tar.gz` en su propio directorio. El tarball incluye los activos
de `branding/` y los archivos propios que instala el paquete; un chroot limpio
solo necesita el directorio del PKGBUILD y no lee `../../../branding/`.

Los tarballs se generan con `tar --sort=name --mtime='@1767225600' --owner=0
--group=0 --numeric-owner --format=gnu` y `gzip -n -9`. Al cambiar un recurso o
archivo del paquete hay que regenerar su tarball, actualizar `sha256sums` en el
PKGBUILD y ejecutar `makepkg --printsrcinfo > .SRCINFO`. Los activos maestros se
siguen editando en `branding/`.

## Regenerar exportaciones

```bash
bash branding/export.sh
```

## Validación local

```bash
make validate
python3 -m unittest discover -s tests/ci -v
```

`make validate` comprueba que cada PKGBUILD genera su `.SRCINFO` exacto, que
las fuentes locales existen y cumplen `sha256sums`, que la licencia declarada
coincide con `branding/LICENSE`, que los tarballs son válidos y su contenido
coincide con los archivos maestros del repositorio, y que existen los activos
requeridos. No construye paquetes ni sustituye a un build en chroot limpio.

El CI hosted (`ci.yml`) es solo validación no-release. El workflow
`clean-chroot-build.yml` está deshabilitado como stub fail-closed: no construye,
no usa runners autoalojados, no lee snapshots locales ni publica artefactos.

## Licencias

Los recursos están bajo CC BY-SA 4.0 salvo indicación contraria en
`branding/LICENSE`. El inventario del proyecto vive en
<https://github.com/Zankouria-Linux/zankouria-linux/blob/main/docs/BRAND_ASSET_LICENSES.md>.
