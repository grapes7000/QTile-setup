"""Active-theme selector.

Change ONE line below to re-skin your entire desktop, then reload qtile with
``Mod+Ctrl+r``. Colors AND shapes update together.

Available presets (see ./themes/):
    nord
    catppuccin_latte
    catppuccin_frappe
    catppuccin_macchiato
    catppuccin_mocha
    gruvbox

Tip: the ``switch-theme.sh`` helper sets this for you AND swaps the matching
kitty palette in one go.
"""

import importlib

# ─── THE ONE LINE TO CHANGE ──────────────────────────────────────────────────
ACTIVE_THEME = "catppuccin_mocha"
# ─────────────────────────────────────────────────────────────────────────────

# Keys every theme MUST define — validated at import so a typo in a theme file
# fails loudly and clearly instead of producing a broken bar.
REQUIRED_COLORS = {
    "bg", "bg_alt", "bg_light", "bg_lighter", "fg", "fg_dim",
    "accent", "accent2", "red", "orange", "yellow", "green",
    "cyan", "blue", "magenta", "active", "inactive", "urgent",
}
REQUIRED_SHAPE = {
    "border_width", "gap", "radius", "bar_height", "bar_margin",
    "widget_padding", "font", "fontsize", "icon_font",
}


def load(name: str):
    """Import a theme module and return (colors, shape), validating its keys."""
    try:
        mod = importlib.import_module(f"themes.{name}")
    except ModuleNotFoundError as exc:  # bad ACTIVE_THEME value
        raise SystemExit(
            f"[theme] Unknown theme '{name}'. "
            f"Check ACTIVE_THEME in theme.py against the files in themes/."
        ) from exc

    colors = getattr(mod, "colors", {})
    shape = getattr(mod, "shape", {})

    missing_c = REQUIRED_COLORS - set(colors)
    missing_s = REQUIRED_SHAPE - set(shape)
    if missing_c or missing_s:
        raise SystemExit(
            f"[theme] Theme '{name}' is missing keys — "
            f"colors: {sorted(missing_c)} shape: {sorted(missing_s)}"
        )
    return colors, shape


colors, shape = load(ACTIVE_THEME)
