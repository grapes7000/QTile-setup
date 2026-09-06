"""The bar — the "pretty" part.

A floating top bar with rounded, colour-tinted "pill" widgets. If the optional
``qtile-extras`` package is installed we use its RectDecoration for real rounded
pills; otherwise we fall back cleanly to stock qtile widgets (still themed, just
square). The installer pulls in qtile-extras for the full look.

Everything — colours, corner radius, bar height, gaps, fonts — comes from the
active theme, so re-skinning is a one-line change in ``theme.py``.

Python notes (full version in docs/qtile-python-guide.md §9): this module shows
an OPTIONAL DEPENDENCY (try/except ImportError), a HELPER that hides a conditional
(pill), and BUILDING UI IN A LIST with a runtime insert. The bar is just a list
of widget objects — read it top to bottom, left to right.
"""

import os

from libqtile import bar
from libqtile.config import Screen

from theme import colors, shape

# ── Optional pretty decorations ──────────────────────────────────────────────
# TRY to import the optional `qtile-extras` package (for rounded "pill"
# backgrounds). If it isn't installed, ImportError is caught and we fall back to
# qtile's built-in `widget` module. HAS_EXTRAS records which path we took so the
# code below can adapt. This is the "use it if present, degrade if not" pattern.
try:
    from qtile_extras import widget
    from qtile_extras.widget.decorations import RectDecoration
    HAS_EXTRAS = True
except ImportError:  # pragma: no cover - depends on host packages
    from libqtile import widget
    HAS_EXTRAS = False


def pill(bg):
    """Return a decoration list that draws a rounded pill in colour ``bg``.

    Returns [] (no decoration) when qtile-extras is missing, or a one-item list
    describing the rounded background when it's present. Because widgets accept
    ``decorations=[]`` happily, callers never need their own if-check — this
    helper absorbs the difference, keeping the widget list readable.
    """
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


# qtile applies these defaults to any widget that doesn't set them itself.
widget_defaults = dict(
    font=shape["font"],
    fontsize=shape["fontsize"],
    padding=shape["widget_padding"],
    foreground=colors["fg"],
)
# .copy() makes an INDEPENDENT dict with the same values. Without it, both names
# would point at the SAME dict and editing one would change the other.
extension_defaults = widget_defaults.copy()

_sep = dict(padding=6, foreground=colors["bg_light"])


def layout_indicator(**kwargs):
    """The current-layout icon, robust across qtile versions.

    qtile >= 0.33 merged CurrentLayoutIcon into CurrentLayout(mode="icon");
    older releases still expose CurrentLayoutIcon. Try the new form first.

    `**kwargs` in a DEFINITION collects any keyword arguments the caller passes
    into a dict, which we then forward with `**kwargs` in the CALL. This lets the
    helper accept the same styling arguments as a normal widget.
    """
    try:
        return widget.CurrentLayout(mode="icon", **kwargs)
    except TypeError:
        return widget.CurrentLayoutIcon(**kwargs)


def build_widgets():
    """Assemble the full widget list for the bar.

    We build two lists — `left` and `right` — and return them joined. Each item
    is a widget object; the bar renders them in order. `icon` is a small reusable
    dict of styling we splash onto the little glyph TextBoxes with `**icon`.
    """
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
        widget.TextBox(text=" · ", **_sep),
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
        widget.TextBox(text="CPU", foreground=colors["blue"],
                       background=colors["bg_alt"], **icon),
        widget.CPU(format="{load_percent:.0f}%", background=colors["bg_alt"],
                   foreground=colors["fg"], decorations=pill(colors["bg_light"])),
        widget.Memory(format="{MemPercent:.0f}%", background=colors["bg_alt"],
                      foreground=colors["fg"], measure_mem="G",
                      decorations=pill(colors["bg_light"])),

        widget.Spacer(length=8, background=colors["bg_alt"]),

        # Volume
        widget.TextBox(text="VOL", foreground=colors["green"],
                       background=colors["bg_alt"], **icon),
        widget.Volume(background=colors["bg_alt"], foreground=colors["fg"],
                      decorations=pill(colors["bg_light"])),

        widget.Spacer(length=8, background=colors["bg_alt"]),

        # Clock
        widget.TextBox(text="TIME", foreground=colors["accent"],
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
    # any(... for b in ...) is a GENERATOR EXPRESSION: it returns True as soon as
    # a filename starting with "BAT" is found — i.e. "does this machine have a
    # battery?". Desktops skip the widget automatically.
    try:
        if os.path.isdir("/sys/class/power_supply") and any(
            b.startswith("BAT") for b in os.listdir("/sys/class/power_supply")
        ):
            battery = [
                widget.Spacer(length=8, background=colors["bg_alt"]),
                widget.TextBox(text="BAT", foreground=colors["yellow"],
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
            # SLICE ASSIGNMENT: assigning a list into an empty slice INSERTS
            # those items at that position (here, 4 from the end — just before
            # the systray cluster) without removing anything.
            right[-4:-4] = battery
    except OSError:
        pass

    return left + right  # list concatenation -> the full ordered widget list


def build_screens():
    """Return the list of Screens (one per monitor; here, one)."""
    return [
        Screen(
            top=bar.Bar(          # a bar pinned to the top of the screen
                build_widgets(),  # the widget list we just assembled
                size=shape["bar_height"],
                margin=shape["bar_margin"],
                background=colors["bg_alt"],
                opacity=1.0,
            ),
        )
    ]


# `screens` is the name qtile reads. We build it by CALLING the function, so any
# error surfaces at a clear line rather than inside a giant top-level expression.
screens = build_screens()
