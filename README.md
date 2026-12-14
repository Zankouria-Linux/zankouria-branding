# zankouria-branding

Identidad visual de Zankouria Linux: SVG, exportaciones PNG, paleta,
wallpapers y los PKGBUILDs que empaquetan esos recursos.

## Contenido

- `branding/`: fuentes SVG, exportaciones PNG, paleta y licencia.
- `packages/branding/zankouria-branding/`: logos, iconos y tema SDDM.
- `packages/branding/zankouria-kde-theme/`: esquemas de color y global theme.
- `packages/branding/zankouria-wallpapers/`: fondos de escritorio.

Los PKGBUILDs leen `branding/` con rutas relativas (`../../../branding/`);
mantén esa estructura al mover o regenerar recursos.

## Regenerar exportaciones

```bash
bash branding/export.sh
```

## Licencias

Los recursos están bajo CC BY-SA 4.0 salvo indicación contraria en
`branding/LICENSE`. El inventario del proyecto vive en
<https://github.com/Zankouria-Linux/zankouria-linux/blob/main/docs/BRAND_ASSET_LICENSES.md>.
