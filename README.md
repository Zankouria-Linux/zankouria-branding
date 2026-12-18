# zankouria-branding

Identidad visual de Zankouria Linux: **Sistema Visual Zankou**, SVG, PNG,
paleta canónica, wallpapers originales, assets de Calamares y los PKGBUILDs que
empaquetan esos recursos.

El Sistema Visual Zankou es una interpretación de diseño propia inspirada en la
estética de Zankou (Neverness to Everness — NTE): cabello plateado, vestimenta
oscura, lavanda/violetas y carmesí/rosados. No es una guía oficial de NTE ni
copia artwork protegido. Documentación completa en
[`docs/ZANKOU_DESIGN_SYSTEM.md`](docs/ZANKOU_DESIGN_SYSTEM.md).

## Contenido

- `branding/`: paleta (`palette.md`), generador de wallpapers originales
  (`generate.py`), SVG/PNG aprobados de logos congelados, `export.sh`,
  `generate_previews.py` y `LICENSE`.
- `packages/branding/zankouria-branding/`: logos, iconos, tema SDDM,
  configuración de selección de SDDM y **assets de Calamares** en
  `calamares/` (instalados en `/usr/share/calamares/branding/zankouria/`).
- `packages/branding/zankouria-kde-theme/`: esquemas de color Dark/Light,
  temas globales de Plasma, splash propio, esquema opcional de Konsole, script
  de primer inicio y configuración para usuarios nuevos.
- `packages/branding/zankouria-wallpapers/`: cuatro paquetes de fondo
  (`Zankouria`, `ZankouriaAlt`, `ZankouriaMinimal`, `ZankouriaLight`) con
  resoluciones 16:9, 16:10 y 21:9 según corresponda.
- `docs/ZANKOU_DESIGN_SYSTEM.md`: tokens oficiales, roles, Dark/Light,
  accesibilidad WCAG 2.2 AA, ejemplos, política sin amarillo/dorado y arte
  original.
- `scripts/build_tarballs.py`: generación reproducible de tarballs,
  `sha256sums` y `.SRCINFO`.

## Paleta canónica (resumen)

Dark: Night Ink `#14131B`, Obsidian Plum `#201D29`, Raised Plum `#2C2638`,
Pearl `#ECEAF2`, Silver Mist `#B9B5C6`, Lavender Mist `#B6A6D0`, Amethyst
`#75608F`, Deep Violet `#493651`, Crimson `#A92D4B`, Scarlet `#C44260`,
Blossom `#DCA8C2`.

Light: Canvas `#F4F1F7`, Surface `#FFFFFF`, Surface Secondary `#ECE7F1`,
Primary Text `#211D29`, Secondary Text `#62596E`, Border `#D7D0E1`, Primary
Accent `#A92D4B`.

Amarillo y dorado no forman parte de la identidad visual: no se usan como
principales, secundarios, acentos, estados ni detalles en temas, QML, SDDM,
splash, Konsole, wallpapers, Calamares o documentación activa. Los logos
aprobados se conservan intactos (no se rediseñan); su arte propio no se usa
como excusa para introducir amarillo/dorado en la UI.

## Experiencia KDE Plasma

- **Temas globales**: `org.zankouria.desktop` (Dark) y
  `org.zankouria.light.desktop` (Light) usan Breeze como base y aplican
  `ZankouriaDark`/`ZankouriaLight`, el estilo Plasma `Zankouria`, iconos y
  cursores Breeze, wallpaper y splash propios. El layout reproduce la
  plantilla estándar `defaultPanel` de Plasma 6 y fija el icono de Kickoff al
  icono propio `zankouria`.
- **Splash**: `contents/splash/Splash.qml` de cada tema global muestra el
  símbolo propio sobre el fondo correspondiente con colores canónicos y textos
  accesibles.
- **SDDM**: `theme.conf` reutiliza los componentes QML de Breeze mediante
  enlaces y aporta `metadata.desktop`, `preview.png`, logo y fondo del paquete
  de wallpapers.
- **Calamares**: `calamares/` contiene `branding.desc` (con `slideshow: []`
  obligatorio para Calamares 3.4.3), `stylesheet.qss`, `logo.png`, `icon.png`,
  `welcome.png` y `wallpaper.png`; se instalan en
  `/usr/share/calamares/branding/zankouria/` y los consume
  `zankouria-calamares-config` sin duplicar archivos.
- **Primer inicio**: `zankouria-theme-apply` aplica color, estilo y wallpaper
  según el esquema Zankouria presente (Dark o Light), configura splash y fondo
  de bloqueo con claves KDE, verifica la persistencia con un marcador
  idempotente, no usa root ni configuración GNOME y respeta un tema/estilo
  distinto elegido explícitamente por el usuario.
- **Konsole (opcional)**: `Zankouria.colorscheme` se instala en
  `/usr/share/konsole` cuando el paquete opcional Konsole está disponible; se
  selecciona manualmente. Su slot ANSI 3 usa Blossom, sin amarillo.
- **Iconos y cursores**: se mantienen los temas Breeze instalados como
  dependencia; no se redistribuyen ni se inventan iconos/cursor themes propios.

Los ratios de contraste WCAG 2.2 AA y las reglas están en
`branding/palette.md` y `docs/ZANKOU_DESIGN_SYSTEM.md`.

## Fuentes y tarballs reproducibles

Cada PKGBUILD es autocontenido y declara un único tarball reproducible
`<pkgname>-0.1.0.tar.gz` en su propio directorio. El tarball incluye los activos
de `branding/` y los archivos propios que instala el paquete; un chroot limpio
solo necesita el directorio del PKGBUILD y no lee `../../../branding/`.

Los tarballs se generan con `tar --sort=name --mtime='@1767225600' --owner=0
--group=0 --numeric-owner --format=gnu` y `gzip -n -9`. El generador
reproducible es:

```bash
python3 scripts/build_tarballs.py          # regenera tarballs, sha256sums y .SRCINFO
python3 scripts/build_tarballs.py --check  # verifica bytes, checksums y .SRCINFO
```

Al cambiar un recurso o archivo de paquete hay que actualizar los activos
maestros y ejecutar `python3 scripts/build_tarballs.py`; esto regenera el
tarball, actualiza `sha256sums` en el PKGBUILD y ejecuta
`makepkg --printsrcinfo > .SRCINFO`. Los activos maestros se siguen editando en
`branding/` o en el directorio del paquete.

`zankouria-branding` y `zankouria-kde-theme` dependen de `zankouria-wallpapers`
para que el fondo de SDDM, el wallpaper global y el splash apunten a archivos
instalados. `zankouria-kde-theme` también depende de `zankouria-branding` para
el icono propio del menú, declara `kconfig` por el uso directo de
`kwriteconfig6` y `optdepends` por `konsole`. `10-zankouria-theme.conf` está
marcado como `backup`; el resto de archivos instalados son propiedad del paquete
y se eliminan al desinstalar (sin scripts `.INSTALL`).

## Regenerar exportaciones, wallpapers y previews

```bash
python3 branding/generate.py
bash branding/export.sh
python3 branding/generate_previews.py
python3 scripts/build_tarballs.py
```

`generate.py` solo genera los wallpapers SVG originales con la paleta canónica;
los logos aprobados son activos congelados y no se redibujan. `export.sh` usa
`rsvg-convert` y exporta también los PNG de Calamares desde los SVG aprobados y
el wallpaper oscuro. `generate_previews.py` usa Pillow solo para regenerar los
previews de SDDM y de los temas globales desde exports propios; el CI valida
los PNG resultantes sin necesitar Pillow.

## Validación local

```bash
make validate
python3 -m unittest discover -s tests/ci -v
python3 tests/ci/validate_theme.py --report /tmp/zankouria-contrast.md
```

`make validate` comprueba sintaxis shell, que cada PKGBUILD genera su
`.SRCINFO` exacto, que los tarballs son reproducibles byte a byte y coinciden
con `sha256sums`, que las fuentes locales coinciden con los archivos maestros
del repositorio y que existen los activos requeridos. `validate_theme.py` añade
contraste WCAG 2.2 de ambos esquemas y de Konsole, coherencia de
`skel/kdeglobals`, estructura de temas globales/splash, SDDM, wallpapers,
Calamares, ausencia de tokens amarillo/dorado y paleta antigua en activos
activos, integridad de la paleta canónica y staging real de `package()` para
comprobar rutas, enlaces, permisos y dependencias. No construye paquetes ni
sustituye a un build en chroot limpio.

El CI hosted (`ci.yml`) es solo validación no-release. El workflow
`clean-chroot-build.yml` está deshabilitado como stub fail-closed: no construye,
no usa runners autoalojados, no lee snapshots locales ni publica artefactos.

## Licencias y procedencia

Los recursos originales del repositorio están bajo CC BY-SA 4.0 según
`branding/LICENSE`: wallpapers SVG generados por `branding/generate.py`, PNG
exportados por `branding/export.sh`, previews derivados por
`branding/generate_previews.py`, paleta, configuraciones/QML/JS propios y
assets de Calamares derivados de recursos propios. Los logos aprobados se
conservan tal como fueron aprobados. No se copiaron recursos gráficos de Arch
Linux, de Neverness to Everness ni de otras distribuciones. Los componentes QML
de Breeze enlazados por SDDM y los temas de iconos/cursores Breeze son
dependencias externas del sistema y no se redistribuyen aquí. El inventario del
proyecto vive en
<https://github.com/Zankouria-Linux/zankouria-linux/blob/main/docs/BRAND_ASSET_LICENSES.md>.
