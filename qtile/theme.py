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

New to the Python here? See docs/qtile-python-guide.md §3 — this file is the
walkthrough's example of *dynamic imports* and *fail-fast validation*.
"""

import importlib  # lets us import a module whose name is decided at runtime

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
    # f"themes.{name}" builds the import path from the variable, e.g. name="nord"
    # -> "themes.nord". A plain `import themes.nord` couldn't use a variable.
    try:
        mod = importlib.import_module(f"themes.{name}")
    except ModuleNotFoundError as exc:  # ACTIVE_THEME names a file that doesn't exist
        # Fail fast with a clear message instead of a confusing crash later.
        # `from exc` keeps the original error attached for debugging.
        raise SystemExit(
            f"[theme] Unknown theme '{name}'. "
            f"Check ACTIVE_THEME in theme.py against the files in themes/."
        ) from exc

    # A module is just an object; getattr(obj, "x", default) is the dynamic form
    # of obj.x, returning the default ({}) if the attribute is absent.
    colors = getattr(mod, "colors", {})
    shape = getattr(mod, "shape", {})

    # set(colors) is the dict's KEYS as a set. "REQUIRED - present" (set
    # difference) is every required key that's missing — an order-independent
    # way to check the data has all the fields we need.
    missing_c = REQUIRED_COLORS - set(colors)
    missing_s = REQUIRED_SHAPE - set(shape)
    if missing_c or missing_s:
        raise SystemExit(
            f"[theme] Theme '{name}' is missing keys — "
            f"colors: {sorted(missing_c)} shape: {sorted(missing_s)}"
        )
    return colors, shape  # returns a 2-tuple (colors, shape)


# Tuple unpacking: load() returns (colors, shape); assign both names at once.
# These two names are what every other module imports from `theme`.
colors, shape = load(ACTIVE_THEME)
