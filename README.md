# zankouria-branding

Identidad visual de Zankouria Linux: SVG, exportaciones PNG, paleta,
wallpapers y los PKGBUILDs que empaquetan esos recursos.

## Contenido

- `branding/`: fuentes SVG, exportaciones PNG, paleta, generador de previews y licencia.
- `packages/branding/zankouria-branding/`: logos, iconos, tema SDDM y configuración
  de selección de SDDM.
- `packages/branding/zankouria-kde-theme/`: esquemas de color Dark/Light, temas
  globales de Plasma, splash propio, esquema opcional de Konsole, script de primer
  inicio y configuración para usuarios nuevos.
- `packages/branding/zankouria-wallpapers/`: cuatro paquetes de fondo (`Zankouria`,
  `ZankouriaAlt`, `ZankouriaMinimal`, `ZankouriaLight`) con resoluciones 16:9,
  16:10 y 21:9 según corresponda.

## Experiencia KDE Plasma

- **Temas globales**: `org.zankouria.desktop` (Dark) y `org.zankouria.light.desktop`
  (Light) usan Breeze como base y aplican `ZankouriaDark`/`ZankouriaLight`, el
  estilo Plasma `Zankouria`, iconos y cursores Breeze, wallpaper y splash propios.
  El layout reproduce la plantilla estándar `defaultPanel` de Plasma 6 y fija
  el icono de Kickoff al icono propio `zankouria`.
- **Splash**: `contents/splash/Splash.qml` de cada tema global muestra el símbolo
  propio sobre el fondo correspondiente, con textos accesibles.
- **SDDM**: `theme.conf` reutiliza los componentes QML de Breeze mediante enlaces
  y aporta `metadata.desktop`, `preview.png`, logo y fondo del paquete de wallpapers.
- **Primer inicio**: `zankouria-theme-apply` aplica color, estilo y wallpaper, y
  configura el fondo de bloqueo con las claves soportadas de `kscreenlockerrc`.
- **Konsole (opcional)**: `Zankouria.colorscheme` se instala en `/usr/share/konsole`
  cuando el paquete opcional Konsole está disponible; se selecciona manualmente.
- **Iconos y cursores**: se mantienen los temas Breeze instalados como dependencia;
  no se redistribuyen ni se inventan iconos/cursor themes propios.

La paleta aprobada y las reglas de contraste están en `branding/palette.md`. Los
tintes accesibles de estados se derivan de Obsidian, Crimson/Ruby, Amethyst,
Silver/Ivory, Rose y Gold sin cambiar la identidad ni los logos.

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

`zankouria-branding` y `zankouria-kde-theme` dependen de `zankouria-wallpapers`
para que el fondo de SDDM, el wallpaper global y el splash apunten a archivos
instalados. `zankouria-kde-theme` también depende de `zankouria-branding` para
el icono propio del menú, declara `kconfig` por el uso directo de
`kwriteconfig6` y `optdepends` por `konsole`. `10-zankouria-theme.conf` está
marcado como `backup`; el resto de archivos instalados son propiedad del paquete
y se eliminan al desinstalar (sin scripts `.INSTALL`).

## Regenerar exportaciones y previews

```bash
python3 branding/generate.py
bash branding/export.sh
python3 branding/generate_previews.py
```

`export.sh` usa `rsvg-convert`. `generate_previews.py` usa Pillow solo para
regenerar los previews de SDDM y de los temas globales desde exports propios; el
CI valida los PNG resultantes sin necesitar Pillow.

## Validación local

```bash
make validate
python3 -m unittest discover -s tests/ci -v
python3 tests/ci/validate_theme.py --report /tmp/zankouria-contrast.md
```

`make validate` comprueba que cada PKGBUILD genera su `.SRCINFO` exacto, que
las fuentes locales existen y cumplen `sha256sums`, que la licencia declarada
coincide con `branding/LICENSE`, que los tarballs son válidos y su contenido
coincide con los archivos maestros del repositorio, y que existen los activos
requeridos. `validate_theme.py` añade contraste WCAG 2.2 de ambos esquemas y de
Konsole, coherencia de `skel/kdeglobals`, estructura de temas globales/splash,
SDDM, wallpapers y staging real de `package()` para comprobar rutas, enlaces,
permisos y dependencias. No construye paquetes ni sustituye a un build en chroot
limpio.

El CI hosted (`ci.yml`) es solo validación no-release. El workflow
`clean-chroot-build.yml` está deshabilitado como stub fail-closed: no construye,
no usa runners autoalojados, no lee snapshots locales ni publica artefactos.

## Licencias y procedencia

Los recursos originales del repositorio están bajo CC BY-SA 4.0 según
`branding/LICENSE`: SVG generados por `branding/generate.py`, PNG exportados por
`branding/export.sh`, previews derivados por `branding/generate_previews.py`,
paleta y configuraciones/QML/JS propios. No se copiaron recursos gráficos de Arch
Linux ni de otras distribuciones. Los componentes QML de Breeze enlazados por
SDDM y los temas de iconos/cursores Breeze son dependencias externas del sistema
y no se redistribuyen aquí. El inventario del proyecto vive en
<https://github.com/Zankouria-Linux/zankouria-linux/blob/main/docs/BRAND_ASSET_LICENSES.md>.
