# Paleta de Zankouria Linux

Tokens de marca y tokens semánticos. Los valores son propuestas originales del proyecto;
no son muestras oficiales de ningún videojuego ni de otra distribución.

La identidad aprobada se mantiene: Obsidian como base, Crimson/Ruby como acento
principal, Amethyst como acento secundario, Silver/Ivory para texto y Gold solo como
detalle decorativo. Los tintes accesibles de la tabla semántica son derivados de esos
mismos colores para cumplir WCAG 2.2 en superficies elevadas y temas claros.

## Marca

| Token | Hex | Uso |
|---|---|---|
| Obsidian | `#14121A` | Fondo principal |
| Midnight | `#1E1927` | Superficies |
| Graphite | `#302B38` | Superficies elevadas |
| Crimson | `#A8324C` | Acento primario (rellenos) |
| Ruby | `#C64B65` | Acento de resalte |
| Amethyst | `#856A9F` | Acento secundario |
| Silver | `#D5D7E0` | Texto principal |
| Ivory | `#F0EDF2` | Fondos claros |
| Gold | `#B49A68` | Detalle decorativo |
| Rose | `#B77D95` | Detalle secundario |

## Tokens semánticos (tema oscuro)

| Token | Valor | Uso |
|---|---|---|
| `bg.main` | `#14121A` | Fondo de ventana |
| `bg.secondary` | `#1E1927` | Vistas y paneles |
| `surface` | `#1E1927` | Superficie estándar |
| `surface.elevated` | `#302B38` | Botones, tooltips |
| `text.primary` | `#D5D7E0` | Texto principal |
| `text.secondary` | `#B9A6CF` | Texto secundario (lavanda accesible) |
| `text.disabled` | `#6E667C` | Texto deshabilitado (exento WCAG; no usar para información necesaria) |
| `accent.primary` | `#A8324C` | Selección y foco (relleno) |
| `accent.text` | `#D693A8` | Enlaces y acentos de texto (tinte accesible de Rose) |
| `state.active` | `#D99AAE` | Texto activo (tinte accesible de Rose) |
| `state.visited` | `#C4B3DB` | Enlaces visitados (tinte accesible de Amethyst) |
| `accent.secondary` | `#856A9F` | Detalles decorativos |
| `focus` | `#C4B3DB` | Anillo de foco oscuro (con cambio de forma/contraste) |
| `selection.bg` | `#A8324C` | Fondo de selección |
| `selection.bg.alt` | `#8E2A42` | Fila alterna de selección |
| `selection.text` | `#FFFFFF` | Texto sobre selección |
| `selection.text.muted` | `#F0EDF2` | Texto secundario sobre selección |
| `border` | `#3A3444` | Bordes decorativos |
| `success` | `#5BD6A2` | Estado correcto |
| `warning` | `#F2C14E` | Aviso |
| `error` | `#F26D6D` | Error |
| `gold.detail` | `#B49A68` | Detalle ornamental |

## Tokens semánticos (tema claro)

| Token | Valor | Uso |
|---|---|---|
| `bg.main` | `#F0EDF2` | Fondo |
| `bg.secondary` | `#E3DEE8` | Superficies |
| `surface` | `#FFFFFF` | Vistas |
| `text.primary` | `#14121A` | Texto |
| `text.secondary` | `#5A5266` | Texto secundario |
| `text.disabled` | `#A09BA5` | Texto deshabilitado (exento WCAG) |
| `accent.primary` | `#A8324C` | Selección |
| `accent.text` | `#8E2A42` | Enlaces, texto activo |
| `state.visited` | `#6B4C86` | Enlaces visitados |
| `focus` | `#A8324C` | Anillo de foco claro |
| `success` | `#155C3D` | Estado correcto |
| `warning` | `#665000` | Aviso |
| `error` | `#9C253D` | Error |
| `border` | `#CFC8D8` | Bordes decorativos |

## Contraste (WCAG 2.2)

Medido con la fórmula de luminancia relativa sRGB. Texto normal y estados de texto:
mínimo 4.5:1. Componentes no textuales (foco, hover, bordes significativos): mínimo 3:1.
La tabla siguiente resume los pares representativos; el detalle completo por sección y
esquema se genera con `python3 tests/ci/validate_theme.py --report <ruta>`.

| Combinación | Ratio | Uso |
|---|---|---|
| Silver / Obsidian | 12.93:1 | Texto principal |
| Silver / Midnight | 11.95:1 | Texto en superficies |
| Silver / Graphite | 9.57:1 | Texto en botones/tooltips |
| Lavender / Obsidian | 8.33:1 | Texto secundario |
| Lavender / Graphite | 6.16:1 | Texto secundario en superficie elevada |
| Active `#D99AAE` / Graphite | 6.01:1 | Texto activo oscuro |
| Link `#D693A8` / Graphite | 5.63:1 | Enlaces oscuros |
| Visited `#C4B3DB` / Graphite | 7.08:1 | Enlaces visitados oscuros |
| Focus `#C4B3DB` / Graphite | 7.08:1 | Foco oscuro (no textual) |
| Rose / Graphite | 4.18:1 | Hover decorativo (no textual, >=3:1) |
| Gold / Obsidian | 6.86:1 | Detalle legible |
| Rose / Obsidian | 5.64:1 | Detalle decorativo |
| White / Crimson | 6.51:1 | Texto sobre selección |
| Ivory / Crimson | 5.61:1 | Texto secundario sobre selección |
| White / Deep Crimson `#8E2A42` | 8.20:1 | Texto sobre fila alterna de selección |
| Ruby / Obsidian | 4.06:1 | Solo texto grande o UI; no se usa como primer plano de texto |
| Crimson / Obsidian | 2.85:1 | Solo relleno decorativo; no se usa como texto |
| Amethyst / Obsidian | 4.03:1 | Detalle decorativo; el foco usa el tinte accesible |
| Graphite / Ivory | 11.84:1 | Texto en claro |
| Crimson / Ivory | 5.61:1 | Acento en claro |
| Crimson / Botón claro `#E3DEE8` | 4.92:1 | Foco claro (no textual) |
| Obsidian / Ivory | 16.00:1 | Texto principal claro |
| `#5A5266` / Botón claro | 5.60:1 | Texto secundario claro |
| `#8E2A42` / Botón claro | 6.20:1 | Enlaces claros |
| `#8E2A42` / White | 8.20:1 | Enlaces claros sobre vista |
| `#6B4C86` / Ivory | 6.03:1 | Enlaces visitados claros |
| `#6B4C86` / Botón claro | 5.29:1 | Enlaces visitados en superficie |
| `#9C253D` / Botón claro | 5.78:1 | Error claro |
| `#665000` / Botón claro | 5.85:1 | Aviso claro |
| `#155C3D` / Botón claro | 6.04:1 | Correcto claro |

Reglas:

- Ningún estado se comunica solo por color: siempre texto o icono.
- Crimson no se usa como color de texto sobre fondo oscuro.
- El foco usa un anillo accesible (`#C4B3DB` en oscuro, `#A8324C` en claro) y un cambio de
  forma/contraste; en selección el anillo es blanco para conservar el contraste.
- El texto deshabilitado no se usa para información necesaria.
- Las variantes `Color0`/`Color0Faint` del esquema de Konsole representan el negro ANSI y
  se usan como fondo o relleno; el resto de colores ANSI mantiene >=4.5:1 sobre el fondo.
