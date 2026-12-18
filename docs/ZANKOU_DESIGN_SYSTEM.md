# Sistema Visual Zankou — Zankouria Linux

Guía oficial de identidad visual, tokens, accesibilidad y aplicación del
Sistema Visual Zankou. La fuente de verdad de la paleta instalada es
`branding/palette.md`; este documento define roles, reglas y ejemplos de uso.

## 1. Concepto y arte original

El Sistema Visual Zankou es una **interpretación de diseño propia** de
Zankouria Linux inspirada en la referencia estética de Zankou (Neverness to
Everness — NTE): cabello plateado, vestimenta oscura, detalles lavanda y
violetas, y elementos carmesí y rosados. No es una guía oficial de NTE, no
reproduce códigos de color oficiales de NTE y **no copia artwork protegido**:
los wallpapers son composiciones abstractas originales generadas por
`branding/generate.py` (hebras plateadas, planos oscuros de vestimenta,
retículas de diamantes lavanda/violeta, cintas carmesí/escarlata y pétalos
blossom). Los recursos originales están bajo CC BY-SA 4.0 (`branding/LICENSE`).

Los **logos aprobados** (`symbol`, `logo-*`, `app-icon`, `installer`, `boot` y
sus exportaciones) son activos congelados: no se rediseñan ni se alteran. Si
su arte aprobado contiene un color propio, ese color pertenece solo al logo;
no se utiliza como excusa para introducir amarillo/dorado en la UI ni se copia
a temas, QML, wallpapers, Konsole, SDDM o Calamares.

## 2. Paleta canónica

### 2.1 Dark (Night Ink)

| Token | Hex | Rol |
|---|---|---|
| Night Ink | `#14131B` | Fondo principal de ventana y escritorio (`bg.main`) |
| Obsidian Plum | `#201D29` | Superficies oscuras: vistas, paneles, tooltips (`surface`) |
| Raised Plum | `#2C2638` | Superficies elevadas: botones, campos, tarjetas (`surface.elevated`) |
| Pearl | `#ECEAF2` | Texto principal (`text.primary`) |
| Silver Mist | `#B9B5C6` | Texto secundario e inactivo (`text.secondary`) |
| Lavender Mist | `#B6A6D0` | Acento lavanda: foco, enlaces visitados, bordes de componente |
| Amethyst | `#75608F` | Acento violeta: detalles decorativos y rellenos secundarios |
| Deep Violet | `#493651` | Elementos profundos: complementarios, selección alterna, hover |
| Crimson | `#A92D4B` | Acento primario: selección, botones primarios, progreso (`accent.primary`) |
| Scarlet | `#C44260` | Estados activos: hover/pressed, cinta de wallpaper (`state.active.fill`) |
| Blossom | `#DCA8C2` | Acento rosa pálido: estados activos de texto, enlaces, avisos (`accent.secondary`) |

### 2.2 Light (Canvas)

| Token | Hex | Rol |
|---|---|---|
| Canvas | `#F4F1F7` | Fondo principal y ventanas (`bg.main`) |
| Surface | `#FFFFFF` | Vistas y superficies base |
| Surface Secondary | `#ECE7F1` | Superficie secundaria: botones, paneles, cabeceras |
| Primary Text | `#211D29` | Texto principal |
| Secondary Text | `#62596E` | Texto secundario e inactivo |
| Border | `#D7D0E1` | Bordes y separadores decorativos (no es única señal de un control) |
| Primary Accent | `#A92D4B` | Acento primario: selección, enlaces, foco y acciones primarias |

## 3. Tokens semánticos

Los tintes derivados de estados existen solo para cumplir WCAG 2.2 AA sobre
las superficies canónicas; no introducen una paleta paralela ni amarillo/dorado.

### 3.1 Dark

| Token | Valor | Uso |
|---|---|---|
| `bg.main` | `#14131B` | Fondo de ventana |
| `bg.secondary` | `#201D29` | Vistas, paneles |
| `surface` | `#201D29` | Superficie estándar |
| `surface.elevated` | `#2C2638` | Botones, tooltips, campos |
| `text.primary` | `#ECEAF2` | Texto principal |
| `text.secondary` | `#B9B5C6` | Texto secundario |
| `text.disabled` | sintetizado por `[ColorEffects:Disabled]` | Solo estado deshabilitado (exento WCAG; no usar para información necesaria) |
| `accent.primary` | `#A92D4B` | Relleno de selección y acciones primarias |
| `accent.secondary` | `#B6A6D0` | Acento lavanda y foco |
| `accent.active` | `#DCA8C2` | Texto activo, enlaces y hover |
| `accent.visited` | `#B6A6D0` | Enlaces visitados |
| `state.active.fill` | `#C44260` | Relleno activo/pressed (con texto blanco o Pearl) |
| `state.error` | `#F293A8` | Error (texto/icono) |
| `state.warning` | `#DCA8C2` | Aviso (texto/icono), sin amarillo/dorado |
| `state.success` | `#86D6B8` | Correcto (texto/icono), verde-menta frío |
| `selection.bg` | `#A92D4B` | Selección principal |
| `selection.bg.alt` | `#493651` | Selección alterna |
| `selection.text` | `#FFFFFF` | Texto sobre selección |
| `selection.text.muted` | `#ECEAF2` | Texto secundario sobre selección |
| `focus` | `#B6A6D0` | Anillo de foco (siempre con cambio de forma/contraste) |
| `hover` | `#DCA8C2` | Hover decorativo y borde de foco en selección |
| `border` | `#75608F` | Borde de componentes interactivos (≥3:1 sobre fondo) |
| `border.subtle` | `#493651` | Separador decorativo profundo |

### 3.2 Light

| Token | Valor | Uso |
|---|---|---|
| `bg.main` | `#F4F1F7` | Fondo de ventana |
| `bg.secondary` | `#ECE7F1` | Superficies secundarias |
| `surface` | `#FFFFFF` | Vistas |
| `text.primary` | `#211D29` | Texto principal |
| `text.secondary` | `#62596E` | Texto secundario e inactivo |
| `text.disabled` | `#A098AC` | Solo estado deshabilitado (exento WCAG) |
| `accent.primary` | `#A92D4B` | Selección, enlaces, foco y botones primarios |
| `accent.secondary` | `#493651` | Enlaces visitados y acento profundo |
| `state.error` | `#94213D` | Error (texto/icono) |
| `state.warning` | `#7D2A50` | Aviso (texto/icono), sin amarillo/dorado |
| `state.success` | `#1E6152` | Correcto (texto/icono) |
| `selection.bg` | `#A92D4B` | Selección principal |
| `selection.bg.alt` | `#493651` | Selección alterna |
| `selection.text` | `#FFFFFF` | Texto sobre selección |
| `selection.text.muted` | `#ECEAF2` | Texto secundario sobre selección |
| `focus` | `#A92D4B` | Anillo de foco (siempre con cambio de forma/contraste) |
| `hover` | `#C44260` | Hover decorativo (≥3:1 sobre superficies claras) |
| `border` | `#D7D0E1` | Bordes/separadores decorativos |
| `border.control` | `#62596E` | Borde de controles interactivos (≥3:1) |

## 4. Accesibilidad WCAG 2.2 AA

- Texto normal y estados de texto: **mínimo 4.5:1**.
- Componentes no textuales relevantes (foco, bordes de control, iconos con
  significado, indicadores de selección): **mínimo 3:1**.
- Ningún estado se comunica solo por color: siempre texto o icono además del
  color.
- El foco usa anillo visible (`#B6A6D0` en Dark, `#A92D4B` en Light) y cambio
  de forma/contraste; sobre selección el foco es blanco.
- El texto deshabilitado queda exento como estado deshabilitado y nunca se usa
  para información necesaria.
- Los bordes decorativos (`Border` claro, `border.subtle` oscuro) no son la
  única indicación de un control; los controles usan `border.control`/`focus`.

Ratios medidos con la fórmula de luminancia relativa sRGB de WCAG 2.2
(`python3 tests/ci/validate_theme.py --report <ruta>` genera el detalle
completo por sección):

| Combinación | Ratio | Uso |
|---|---:|---|
| Pearl / Night Ink | 15.47:1 | Texto principal Dark |
| Pearl / Obsidian Plum | 13.88:1 | Texto en superficies |
| Pearl / Raised Plum | 12.22:1 | Texto en botones/tooltips |
| Silver Mist / Night Ink | 9.21:1 | Texto secundario |
| Silver Mist / Raised Plum | 7.28:1 | Texto secundario en superficie elevada |
| Lavender Mist / Night Ink | 8.21:1 | Acento lavanda/foco |
| Lavender Mist / Raised Plum | 6.49:1 | Foco y etiquetas en botones |
| Blossom / Night Ink | 9.15:1 | Enlaces/activo |
| Blossom / Raised Plum | 7.23:1 | Enlaces/activo en superficie elevada |
| Blossom / Deep Violet | 5.40:1 | Texto activo en complementarios |
| White / Crimson | 6.64:1 | Texto sobre selección/primario |
| Pearl / Crimson | 5.57:1 | Texto secundario sobre selección |
| White / Deep Violet | 10.88:1 | Texto sobre selección alterna |
| White / Scarlet | 4.89:1 | Texto sobre estado activo |
| Blossom / Crimson | 3.29:1 | Hover sobre selección (no textual, ≥3:1) |
| Error `#F293A8` / Raised Plum | 6.60:1 | Error Dark |
| Error `#F293A8` / Deep Violet | 4.93:1 | Error en complementarios Dark |
| Success `#86D6B8` / Raised Plum | 8.55:1 | Correcto Dark |
| Crimson / Night Ink | 2.78:1 | **Prohibido como texto**; solo relleno con texto blanco |
| Primary Text / Canvas | 14.75:1 | Texto principal Light |
| Primary Text / Surface | 16.50:1 | Texto principal Light sobre vista |
| Secondary Text / Canvas | 5.92:1 | Texto secundario Light |
| Secondary Text / Surface Secondary | 5.44:1 | Texto secundario Light en botones |
| Crimson / Canvas | 5.93:1 | Acento/enlaces Light |
| Crimson / Surface Secondary | 5.46:1 | Enlaces/foco Light en superficies |
| Deep Violet / Surface Secondary | 8.95:1 | Enlaces visitados Light |
| Error `#94213D` / Surface Secondary | 6.79:1 | Error Light |
| Warning `#7D2A50` / Surface Secondary | 7.45:1 | Aviso Light |
| Success `#1E6152` / Surface Secondary | 5.98:1 | Correcto Light |
| Scarlet / Surface Secondary | 4.02:1 | Solo UI/hover (no texto normal) |

Reglas específicas:

- Crimson (`#A92D4B`) y Amethyst (`#75608F`) no se usan como color de texto
  sobre fondos oscuros; para texto se usan Pearl, Silver Mist, Lavender Mist o
  Blossom.
- Scarlet (`#C44260`) no se usa como texto normal en Light ni como foco sobre
  Raised Plum; se reserva a rellenos activos con texto blanco/Pearl y hover.
- Blossom (`#DCA8C2`) no se usa como texto sobre fondos claros.

## 5. Política sin amarillo/dorado

Amarillo y dorado **no forman parte de la identidad visual** de Zankouria:
no se usan como color principal, secundario, acento, estado, decoración ni
color de tema. Tampoco se sustituye carmesí por naranja/amarillo ni se añade
estética cyberpunk genérica.

- Los temas activos (Global Themes Dark/Light, `ZankouriaDark.colors`,
  `ZankouriaLight.colors`, `skel`, splash QML, SDDM, Konsole, Calamares,
  wallpapers, previews y configuraciones) se validan contra una lista de
  colores prohibidos y contra el rango de tono amarillo/dorado.
- El arte aprobado de los logos se conserva intacto; si contiene un detalle
  propio, queda limitado al archivo de logo aprobado y no se copia a la UI.
- `tests/ci/validate_theme.py` falla si aparece un color antiguo o
  amarillo/dorado en temas, splash, SDDM, Konsole, wallpapers, Calamares o
  documentación de paleta.
- Los estados de aviso usan Blossom/rosa profundo y texto/icono, nunca un
  token amarillo.

## 6. Ejemplos de uso

### QML (splash o componente Plasma)

```qml
Rectangle {
    color: "#14131B"              // Night Ink
    border.color: "#75608F"       // borde de componente
    Text { text: "ZANKOURIA"; color: "#ECEAF2" } // Pearl
    Text { text: "LINUX"; color: "#DCA8C2" }     // Blossom
}
```

Para Light: fondo `#F4F1F7`, superficie `#FFFFFF`, texto `#211D29`,
texto secundario `#62596E`, acento/foco `#A92D4B`.

### Qt Widgets / QSS (Calamares)

```css
QWidget { background-color: #14131B; color: #ECEAF2; }
QPushButton { background-color: #2C2638; border: 1px solid #B6A6D0; }
QPushButton:focus { border: 2px solid #DCA8C2; }
QPushButton:pressed { background-color: #A92D4B; border-color: #DCA8C2; }
QLineEdit { background-color: #201D29; border: 1px solid #B6A6D0; }
```

### KDE Color Scheme

`packages/branding/zankouria-kde-theme/ZankouriaDark.colors` y
`ZankouriaLight.colors` mapean las secciones `Colors:Window`, `Colors:View`,
`Colors:Button`, `Colors:Selection`, `Colors:Tooltip`,
`Colors:Complementary`, `Colors:Header` y `[WM]` a los tokens anteriores.
`skel/kdeglobals` replica exactamente `ZankouriaDark` para usuarios nuevos.

### Konsole

`Zankouria.colorscheme` usa fondo Night Ink, superficies Obsidian Plum y
colores ANSI accesibles derivados de la paleta; el slot ANSI 3 (tradicional
amarillo) se sustituye por Blossom `#DCA8C2` para no introducir amarillo.

### Calamares

`zankouria-branding` instala en `/usr/share/calamares/branding/zankouria/`:
`branding.desc`, `stylesheet.qss`, `logo.png`, `icon.png`, `welcome.png` y
`wallpaper.png`. `branding.desc` declara `componentName: zankouria`,
`slideshow: []` (clave obligatoria para Calamares 3.4.3; lista vacía = sin
presentación de diapositivas) y colores
`SidebarBackground=#14131B`, `SidebarText=#ECEAF2`,
`SidebarBackgroundCurrent=#C44260`, `SidebarTextCurrent=#FFFFFF`
(texto actual 4.89:1 y estado actual 3.77:1 frente al fondo).

### Documentación y CLI

Títulos y texto normal: Pearl/Primary Text. Enlaces: Blossom o Crimson/Deep
Violet. Avisos: rosa/plum con etiqueta textual. Código de estado nunca depende
solo del color.

## 7. Aplicación y persistencia

- **Global Themes**: `org.zankouria.desktop` (Dark) y
  `org.zankouria.light.desktop` (Light) usan Breeze como base con esquema
  Zankouria, estilo Plasma `Zankouria`, iconos Breeze, wallpaper y splash
  propios.
- **SDDM**: tema `zankouria` sobre componentes QML de Breeze con
  `color=#14131B`, logo aprobado y wallpaper Zankouria.
- **Wallpapers**: cuatro variantes originales (`Zankouria` Dark,
  `ZankouriaAlt` vertical, `ZankouriaMinimal` y `ZankouriaLight`), con 16:9,
  16:10 y 21:9 según corresponda; previews derivados de exportaciones propias.
- **Primer inicio**: `zankouria-theme-apply` aplica esquema/estilo/wallpaper
  según el esquema elegido (`ZankouriaDark`/`ZankouriaLight`), configura
  splash y lockscreen coherentes, registra un marcador de aplicación y no
  sobrescribe un `ColorScheme` o estilo distinto elegido explícitamente por el
  usuario. No usa root ni configuración GNOME.
- **Calamares**: assets consumidos por `zankouria-calamares-config`; el
  paquete de branding es dueño de los archivos instalados y no requiere tocar
  archivos del instalador.

## 8. Assets, generación y validación

```bash
python3 branding/generate.py       # wallpapers SVG originales (logos congelados)
bash branding/export.sh            # exports PNG + assets Calamares
python3 branding/generate_previews.py
python3 scripts/build_tarballs.py  # tarballs reproducibles, sha256sums, .SRCINFO
make validate                      # validadores de branding y tema
python3 -m unittest discover -s tests/ci -v
python3 tests/ci/validate_theme.py --report /tmp/zankouria-contrast.md
```

`scripts/build_tarballs.py --check` verifica que los tarballs pueden
reconstruirse byte a byte con metadatos fijos, que `sha256sums` coincide y que
`.SRCINFO` está actualizado. Los logos aprobados se conservan sin cambios y se
verifican por hash en las pruebas.
