#!/usr/bin/env bash
# switch-theme.sh — swap the whole look (qtile + kitty) in one command.
#
#   switch-theme.sh              # interactive picker (fzf/rofi if present)
#   switch-theme.sh gruvbox      # switch directly
#   switch-theme.sh --list       # print available themes
#
# It edits ACTIVE_THEME in qtile/theme.py, repoints kitty's theme.conf, then
# live-reloads both qtile and every running kitty window.
set -euo pipefail

QTILE_DIR="${QTILE_DIR:-$HOME/.config/qtile}"
KITTY_DIR="${KITTY_DIR:-$HOME/.config/kitty}"

# Discover themes from the qtile themes/ directory (single source of truth).
mapfile -t THEMES < <(
    find "$QTILE_DIR/themes" -maxdepth 1 -name '*.py' ! -name '__init__.py' \
        -exec basename {} .py \; 2>/dev/null | sort
)

list_themes() { printf '%s\n' "${THEMES[@]}"; }

if [ "${1:-}" = "--list" ] || [ "${1:-}" = "-l" ]; then
    list_themes; exit 0
fi

theme="${1:-}"

# No argument -> interactive picker.
if [ -z "$theme" ]; then
    if command -v fzf >/dev/null 2>&1; then
        theme="$(list_themes | fzf --prompt='theme> ' --height=40% --reverse)"
    elif command -v rofi >/dev/null 2>&1; then
        theme="$(list_themes | rofi -dmenu -p 'Theme')"
    else
        echo "Available themes:"; list_themes
        read -r -p "Enter theme name: " theme
    fi
fi
[ -z "$theme" ] && { echo "No theme selected."; exit 1; }

# Validate.
if ! printf '%s\n' "${THEMES[@]}" | grep -qx "$theme"; then
    echo "Unknown theme: '$theme'"; echo "Available:"; list_themes; exit 1
fi

# 1) qtile — rewrite the ACTIVE_THEME line.
if [ -f "$QTILE_DIR/theme.py" ]; then
    sed -i -E "s/^ACTIVE_THEME = .*/ACTIVE_THEME = \"$theme\"/" "$QTILE_DIR/theme.py"
    echo "  qtile   -> $theme"
fi

# 2) kitty — repoint the theme.conf symlink (if a matching palette exists).
if [ -f "$KITTY_DIR/themes/$theme.conf" ]; then
    ln -sf "themes/$theme.conf" "$KITTY_DIR/theme.conf"
    echo "  kitty   -> $theme"
fi

# 3) Live reload.
if command -v qtile >/dev/null 2>&1; then
    qtile cmd-obj -o cmd -f reload_config >/dev/null 2>&1 \
        && echo "  reloaded qtile" || true
fi
# SIGUSR1 tells every running kitty to re-read its config.
pkill -USR1 -x kitty 2>/dev/null && echo "  reloaded kitty" || true

echo "Done. Theme set to '$theme'."
