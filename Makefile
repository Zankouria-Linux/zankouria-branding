SHELL := /bin/bash

.PHONY: validate

validate:
	@set -euo pipefail; \
	bash -n branding/export.sh; \
	sh -n packages/branding/zankouria-kde-theme/bin/zankouria-theme-apply; \
	python3 scripts/build_tarballs.py --check; \
	python3 tests/ci/validate_branding.py; \
	python3 tests/ci/validate_theme.py; \
	for f in branding/LICENSE branding/palette.md docs/ZANKOU_DESIGN_SYSTEM.md \
		branding/logo-horizontal.svg branding/logo-vertical.svg \
		branding/symbol.svg branding/app-icon.svg \
		branding/installer.svg branding/boot.svg \
		packages/branding/zankouria-branding/calamares/branding.desc \
		packages/branding/zankouria-branding/calamares/stylesheet.qss \
		packages/branding/zankouria-branding/calamares/logo.png \
		packages/branding/zankouria-branding/calamares/icon.png \
		packages/branding/zankouria-branding/calamares/welcome.png \
		packages/branding/zankouria-branding/calamares/wallpaper.png \
		branding/exports/zankouria-icon-{16,32,48,64,128,256,512}.png \
		branding/exports/wallpaper-dark-{1920x1080,2560x1440,2560x1600,3440x1440,3840x2160}.png \
		branding/exports/wallpaper-alt-3840x2160.png \
		branding/exports/wallpaper-minimal-3840x2160.png \
		branding/exports/wallpaper-light-3840x2160.png; do \
		test -f "$$f" || { echo "Falta $$f"; exit 1; }; \
	done
