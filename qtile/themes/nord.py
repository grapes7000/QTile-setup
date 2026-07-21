# Nord — arctic, north-bluish clean palette. https://www.nordtheme.com/
#
# Every theme module exposes two dicts:
#   colors -> semantic color roles consumed by the bar, borders and layouts
#   shape  -> geometry knobs (gaps, radius, bar size, font) — the "shapes" you
#             can tweak to change the *feel* without touching any real code.
#
# Keep the KEYS identical across every theme file; only change the VALUES.

colors = {
    # backgrounds (dark -> light)
    "bg":        "#2e3440",  # window / root background
    "bg_alt":    "#3b4252",  # bar background
    "bg_light":  "#434c5e",  # inactive borders, subtle surfaces
    "bg_lighter":"#4c566a",
    # foregrounds
    "fg":        "#eceff4",  # primary text
    "fg_dim":    "#d8dee9",  # secondary text
    # accents
    "accent":    "#88c0d0",  # primary accent — focused border, active group
    "accent2":   "#81a1c1",
    # named colors used to tint individual widgets
    "red":       "#bf616a",
    "orange":    "#d08770",
    "yellow":    "#ebcb8b",
    "green":     "#a3be8c",
    "cyan":      "#8fbcbb",
    "blue":      "#5e81ac",
    "magenta":   "#b48ead",
    # semantic aliases used by layouts / bar
    "active":    "#88c0d0",  # focused window border
    "inactive":  "#434c5e",  # unfocused window border
    "urgent":    "#bf616a",
}

shape = {
    "border_width":  2,     # window border thickness
    "gap":           8,     # gap between tiled windows / screen edge
    "radius":        10,    # corner radius of the rounded widget "pills"
    "bar_height":    36,    # height of the top bar
    "bar_margin":    [8, 8, 0, 8],  # [top, right, bottom, left] — floating bar
    "widget_padding":10,    # inner padding of each widget
    "font":          "JetBrainsMono Nerd Font Bold",
    "fontsize":      13,
    "icon_font":     "JetBrainsMono Nerd Font",
}
