"""Layouts + floating rules, styled from the active theme."""

from libqtile import layout
from libqtile.config import Match

from theme import colors, shape

# Shared styling pulled straight from the theme — borders and gaps follow the
# theme's shape knobs, so switching themes restyles the layouts too.
_layout_defaults = {
    "border_focus": colors["active"],
    "border_normal": colors["inactive"],
    "border_width": shape["border_width"],
    "margin": shape["gap"],
}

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
