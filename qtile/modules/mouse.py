"""Mouse bindings — drag to move, drag to resize, middle-click to bring-to-front.

Python note (docs/qtile-python-guide.md §8): `mod` is defined once in keys.py and
IMPORTED here rather than redefined — the DRY ("Don't Repeat Yourself") principle.
Change the mod key in one place and both keyboard and mouse bindings follow.
"""

from libqtile.config import Click, Drag
from libqtile.lazy import lazy

from modules.keys import mod  # reuse the single definition from keys.py

# Same list-of-objects + lazy-action pattern as keys.py, but for the mouse.
mouse = [
    Drag([mod], "Button1", lazy.window.set_position_floating(),
         start=lazy.window.get_position()),
    Drag([mod], "Button3", lazy.window.set_size_floating(),
         start=lazy.window.get_size()),
    Click([mod], "Button2", lazy.window.bring_to_front()),
]
