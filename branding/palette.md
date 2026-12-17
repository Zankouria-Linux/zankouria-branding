# Paleta del Sistema Visual Zankou

Tokens oficiales de la identidad visual de Zankouria Linux. Es una
interpretación de diseño propia inspirada en la estética de Zankou (cabello
plateado, vestimenta oscura, lavanda/violetas, carmesí/rosados), no códigos
oficiales de Neverness to Everness ni copia de artwork protegido. La guía
completa de roles, accesibilidad y ejemplos está en `docs/ZANKOU_DESIGN_SYSTEM.md`.

Amarillo y dorado no forman parte de la identidad: no se usan como color
principal, secundario, acento, estado ni detalle en temas, UI, wallpapers o
Calamares. Los logos aprobados se conservan intactos; su arte propio no se
traslada a la UI.

## Marca Dark

| Token | Hex | Uso |
|---|---|---|
| Night Ink | `#14131B` | Fondo principal |
| Obsidian Plum | `#201D29` | Superficies oscuras |
| Raised Plum | `#2C2638` | Superficies elevadas |
| Pearl | `#ECEAF2` | Texto principal |
| Silver Mist | `#B9B5C6` | Texto secundario |
| Lavender Mist | `#B6A6D0` | Acento lavanda |
| Amethyst | `#75608F` | Acento violeta |
| Deep Violet | `#493651` | Elementos profundos |
| Crimson | `#A92D4B` | Acento primario |
| Scarlet | `#C44260` | Estados activos |
| Blossom | `#DCA8C2` | Acento rosa pálido |

## Marca Light

| Token | Hex | Uso |
|---|---|---|
| Canvas | `#F4F1F7` | Fondo principal |
| Surface | `#FFFFFF` | Superficie |
| Surface Secondary | `#ECE7F1` | Superficie secundaria |
| Primary Text | `#211D29` | Texto principal |
| Secondary Text | `#62596E` | Texto secundario |
| Border | `#D7D0E1` | Bordes decorativos |
| Primary Accent | `#A92D4B` | Acento primario |

## Tokens semánticos (Dark)

| Token | Valor | Uso |
|---|---|---|
| `bg.main` | `#14131B` | Fondo de ventana |
| `bg.secondary` | `#201D29` | Vistas y paneles |
| `surface` | `#201D29` | Superficie estándar |
| `surface.elevated` | `#2C2638` | Botones, tooltips |
| `text.primary` | `#ECEAF2` | Texto principal |
| `text.secondary` | `#B9B5C6` | Texto secundario |
| `text.disabled` | sintetizado por KDE | Deshabilitado (exento WCAG; no usar para información necesaria) |
| `accent.primary` | `#A92D4B` | Selección y relleno primario |
| `accent.secondary` | `#B6A6D0` | Acento lavanda/foco |
| `accent.active` | `#DCA8C2` | Texto activo, enlaces, hover |
| `accent.visited` | `#B6A6D0` | Enlaces visitados |
| `state.error` | `#F293A8` | Error |
| `state.warning` | `#DCA8C2` | Aviso (rosa, sin amarillo/dorado) |
| `state.success` | `#86D6B8` | Correcto |
| `selection.bg` | `#A92D4B` | Selección principal |
| `selection.bg.alt` | `#493651` | Selección alterna |
| `selection.text` | `#FFFFFF` | Texto sobre selección |
| `selection.text.muted` | `#ECEAF2` | Texto secundario sobre selección |
| `focus` | `#B6A6D0` | Anillo de foco |
| `hover` | `#DCA8C2` | Hover decorativo |
| `border` | `#75608F` | Borde de componentes interactivos |
| `border.subtle` | `#493651` | Separador decorativo |

## Tokens semánticos (Light)

| Token | Valor | Uso |
|---|---|---|
| `bg.main` | `#F4F1F7` | Fondo |
| `bg.secondary` | `#ECE7F1` | Superficies secundarias |
| `surface` | `#FFFFFF` | Vistas |
| `text.primary` | `#211D29` | Texto |
| `text.secondary` | `#62596E` | Texto secundario |
| `text.disabled` | `#A098AC` | Deshabilitado (exento WCAG) |
| `accent.primary` | `#A92D4B` | Selección, enlaces, foco |
| `accent.secondary` | `#493651` | Enlaces visitados/acento profundo |
| `state.error` | `#94213D` | Error |
| `state.warning` | `#7D2A50` | Aviso (plum, sin amarillo/dorado) |
| `state.success` | `#1E6152` | Correcto |
| `selection.bg` | `#A92D4B` | Selección principal |
| `selection.bg.alt` | `#493651` | Selección alterna |
| `selection.text` | `#FFFFFF` | Texto sobre selección |
| `selection.text.muted` | `#ECEAF2` | Texto secundario sobre selección |
| `focus` | `#A92D4B` | Anillo de foco |
| `hover` | `#C44260` | Hover decorativo (≥3:1) |
| `border` | `#D7D0E1` | Bordes decorativos |
| `border.control` | `#62596E` | Borde de controles interactivos |

## Contraste (WCAG 2.2 AA)

Medido con la fórmula de luminancia relativa sRGB. Texto normal y estados de
texto: mínimo 4.5:1. Componentes no textuales relevantes: mínimo 3:1. El
detalle completo por sección y esquema se genera con
`python3 tests/ci/validate_theme.py --report <ruta>`.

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
| White / Crimson | 6.64:1 | Texto sobre selección |
| Pearl / Crimson | 5.57:1 | Texto secundario sobre selección |
| White / Deep Violet | 10.88:1 | Texto sobre selección alterna |
| White / Scarlet | 4.89:1 | Texto sobre estado activo |
| Blossom / Crimson | 3.29:1 | Hover sobre selección (no textual) |
| Error `#F293A8` / Raised Plum | 6.60:1 | Error Dark |
| Success `#86D6B8` / Raised Plum | 8.55:1 | Correcto Dark |
| Crimson / Night Ink | 2.78:1 | Prohibido como texto; solo relleno |
| Primary Text / Canvas | 14.75:1 | Texto principal Light |
| Secondary Text / Canvas | 5.92:1 | Texto secundario Light |
| Secondary Text / Surface Secondary | 5.44:1 | Texto secundario en botones |
| Crimson / Canvas | 5.93:1 | Acento/enlaces Light |
| Crimson / Surface Secondary | 5.46:1 | Enlaces/foco Light |
| Deep Violet / Surface Secondary | 8.95:1 | Enlaces visitados Light |
| Error `#94213D` / Surface Secondary | 6.79:1 | Error Light |
| Warning `#7D2A50` / Surface Secondary | 7.45:1 | Aviso Light |
| Success `#1E6152` / Surface Secondary | 5.98:1 | Correcto Light |
| Scarlet / Surface Secondary | 4.02:1 | Solo UI/hover, no texto normal |

Reglas:

- Ningún estado se comunica solo por color: siempre texto o icono.
- Crimson y Amethyst no se usan como texto sobre fondos oscuros.
- Blossom no se usa como texto sobre fondos claros.
- El foco usa anillo accesible (`#B6A6D0` en Dark, `#A92D4B` en Light) y
  cambio de forma/contraste; sobre selección el anillo es blanco.
- El texto deshabilitado no se usa para información necesaria.
- En Konsole, `Color0`/`Color0Faint` son el negro ANSI (fondo/relleno), no
  texto; el slot ANSI 3 usa Blossom `#DCA8C2` en lugar de amarillo.
- `border`/`Border` claros son decorativos; los controles usan bordes/foco
  con contraste ≥3:1.
