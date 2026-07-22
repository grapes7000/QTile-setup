"""Layouts + floating rules, styled from the active theme.

Python note (docs/qtile-python-guide.md §7): this file shows ``**dict`` unpacking
— define the shared styling ONCE, then spread it into every layout so they all
stay consistent with the theme.
"""

from libqtile import layout
from libqtile.config import Match

from theme import colors, shape

# Shared styling pulled straight from the theme — borders and gaps follow the
# theme's shape knobs, so switching themes restyles the layouts too. The leading
# underscore marks this dict as "private to this module".
_layout_defaults = {
    "border_focus": colors["active"],      # focused-window border colour
    "border_normal": colors["inactive"],   # unfocused-window border colour
    "border_width": shape["border_width"],
    "margin": shape["gap"],                 # the gap between tiled windows
}

# `**_layout_defaults` EXPANDS the dict into keyword arguments, so each layout
# call receives border_focus=..., border_normal=..., border_width=..., margin=...
# We then add per-layout extras (e.g. single_border_width=0) alongside it.
layouts = [
    layout.MonadTall(**_layout_defaults, single_border_width=0),
    layout.Columns(**_layout_defaults, border_on_single=False),
    layout.Max(**_layout_defaults),
    layout.MonadWide(**_layout_defaults, single_border_width=0),
    layout.Bsp(**_layout_defaults),
    layout.Floating(
        border_focus=colors["active"],
        border_normal=colors["inactive"],
        border_width=shape["border_width"],
    ),
]

# Windows that should always float (dialogs, pop-ups, utilities).
floating_layout = layout.Floating(
    border_focus=colors["active"],
    border_normal=colors["inactive"],
    border_width=shape["border_width"],
    float_rules=[
        # `*list` SPREADS the built-in rules into this new list, then we append
        # our own Match() rules after them — "keep the defaults, add mine".
        *layout.Floating.default_float_rules,
        Match(wm_class="confirmreset"),
        Match(wm_class="makebranch"),
        Match(wm_class="maketag"),
        Match(wm_class="ssh-askpass"),
        Match(wm_class="pavucontrol"),
        Match(wm_class="blueman-manager"),
        Match(wm_class="nm-connection-editor"),
        Match(wm_class="galculator"),
        Match(title="branchdialog"),
        Match(title="pinentry"),
    ],
)
