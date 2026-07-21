"""The bar — the "pretty" part.

A floating top bar with rounded, colour-tinted "pill" widgets. If the optional
``qtile-extras`` package is installed we use its RectDecoration for real rounded
pills; otherwise we fall back cleanly to stock qtile widgets (still themed, just
square). The installer pulls in qtile-extras for the full look.

Everything — colours, corner radius, bar height, gaps, fonts — comes from the
active theme, so re-skinning is a one-line change in ``theme.py``.
"""

import os

from libqtile import bar
from libqtile.config import Screen

from theme import colors, shape

# ── Optional pretty decorations ──────────────────────────────────────────────
try:
    from qtile_extras import widget
    from qtile_extras.widget.decorations import RectDecoration
    HAS_EXTRAS = True
except ImportError:  # pragma: no cover - depends on host packages
    from libqtile import widget
    HAS_EXTRAS = False


def pill(bg):
    """Return a decoration list that draws a rounded pill in colour ``bg``."""
    if not HAS_EXTRAS:
        return []
    return [
        RectDecoration(
            colour=bg,
            radius=shape["radius"],
            filled=True,
            padding_y=4,
            group=True,
        )
    ]


# Defaults every widget inherits.
widget_defaults = dict(
    font=shape["font"],
    fontsize=shape["fontsize"],
    padding=shape["widget_padding"],
    foreground=colors["fg"],
)
extension_defaults = widget_defaults.copy()

_sep = dict(padding=6, foreground=colors["bg_light"])


def layout_indicator(**kwargs):
    """The current-layout icon, robust across qtile versions.

    qtile >= 0.33 merged CurrentLayoutIcon into CurrentLayout(mode="icon");
    older releases still expose CurrentLayoutIcon. Try the new form first.
    """
    try:
        return widget.CurrentLayout(mode="icon", **kwargs)
    except TypeError:
        return widget.CurrentLayoutIcon(**kwargs)


def build_widgets():
    """Assemble the full widget list for the bar."""
    icon = dict(font=shape["icon_font"], fontsize=shape["fontsize"] + 4)

    left = [
        widget.Spacer(length=6, background=colors["bg_alt"]),
        widget.GroupBox(
            font=shape["icon_font"],
            fontsize=shape["fontsize"] + 6,
            margin_y=4,
            margin_x=4,
            padding_y=6,
            padding_x=6,
            borderwidth=3,
            rounded=True,
            active=colors["fg"],
            inactive=colors["fg_dim"],
            disable_drag=True,
            highlight_method="line",
            highlight_color=[colors["bg_alt"], colors["bg_alt"]],
            this_current_screen_border=colors["accent"],
            this_screen_border=colors["accent2"],
            other_current_screen_border=colors["bg_light"],
            other_screen_border=colors["bg_light"],
            urgent_alert_method="line",
            urgent_border=colors["urgent"],
            background=colors["bg_alt"],
        ),
        widget.TextBox(text="", **_sep),
        widget.WindowName(
            foreground=colors["fg"],
            background=colors["bg_alt"],
            max_chars=60,
            empty_group_string="Desktop",
        ),
    ]

    # Right side — each cluster gets its own coloured pill.
    right = [
        widget.Spacer(background=colors["bg_alt"]),

        # System monitors
        widget.TextBox(text="", foreground=colors["blue"],
                       background=colors["bg_alt"], **icon),
        widget.CPU(format="{load_percent:.0f}%", background=colors["bg_alt"],
                   foreground=colors["fg"], decorations=pill(colors["bg_light"])),
        widget.Memory(format="{MemPercent:.0f}%", background=colors["bg_alt"],
                      foreground=colors["fg"], measure_mem="G",
                      decorations=pill(colors["bg_light"])),

        widget.Spacer(length=8, background=colors["bg_alt"]),

        # Volume
        widget.TextBox(text="", foreground=colors["green"],
                       background=colors["bg_alt"], **icon),
        widget.Volume(background=colors["bg_alt"], foreground=colors["fg"],
                      decorations=pill(colors["bg_light"])),

        widget.Spacer(length=8, background=colors["bg_alt"]),

        # Clock
        widget.TextBox(text="", foreground=colors["accent"],
                       background=colors["bg_alt"], **icon),
        widget.Clock(format="%a %d %b  %H:%M", background=colors["bg_alt"],
                     foreground=colors["fg"], decorations=pill(colors["bg_light"])),

        widget.Spacer(length=8, background=colors["bg_alt"]),

        # System tray + layout indicator
        widget.Systray(background=colors["bg_alt"], padding=6),
        widget.Spacer(length=8, background=colors["bg_alt"]),
        layout_indicator(scale=0.6, background=colors["bg_alt"],
                         foreground=colors["fg"]),
        widget.Spacer(length=6, background=colors["bg_alt"]),
    ]

    # Battery only shows up if a battery exists — harmless on desktops but tidy
    # to guard so desktop users don't get a permanent "no battery" widget.
    try:
        if os.path.isdir("/sys/class/power_supply") and any(
            b.startswith("BAT") for b in os.listdir("/sys/class/power_supply")
        ):
            battery = [
                widget.Spacer(length=8, background=colors["bg_alt"]),
                widget.TextBox(text="", foreground=colors["yellow"],
                               background=colors["bg_alt"], **icon),
                widget.Battery(
                    format="{percent:2.0%}",
                    background=colors["bg_alt"],
                    foreground=colors["fg"],
                    low_foreground=colors["urgent"],
                    low_percentage=0.2,
                    notify_below=20,
                    decorations=pill(colors["bg_light"]),
                ),
            ]
            # insert battery just before the systray cluster
            right[-4:-4] = battery
    except OSError:
        pass

    return left + right


def build_screens():
    return [
        Screen(
            top=bar.Bar(
                build_widgets(),
                size=shape["bar_height"],
                margin=shape["bar_margin"],
                background=colors["bg_alt"],
                opacity=1.0,
            ),
        )
    ]


screens = build_screens()
