"""Keybindings.

mod = Super (Windows key). A printable cheat-sheet lives in the repo README.

Python notes (full version in docs/qtile-python-guide.md §5):
  • `keys` is just a LIST of Key OBJECTS. Adding a shortcut = adding a Key.
  • `Key(modifiers, key, action, desc=...)` — modifiers is a list, so combining
    keys is `[mod, "shift"]`.
  • `lazy.<thing>()` builds a DEFERRED action: it records "do this" now and qtile
    runs it only when you press the key. Nothing here executes at import time.
"""

from libqtile.config import Key
from libqtile.lazy import lazy

# Naming these once (instead of repeating literals below) means one edit swaps
# your terminal/launcher everywhere they're used.
mod = "mod4"          # Super / Windows key
terminal = "kitty"
launcher = "rofi -show drun"
browser = "firefox"
file_manager = "thunar"

keys = [
    # ── Launching ────────────────────────────────────────────────────────────
    # lazy.spawn("cmd") = run a shell command when the key is pressed.
    Key([mod], "Return", lazy.spawn(terminal), desc="Launch terminal"),
    Key([mod], "d", lazy.spawn(launcher), desc="App launcher (rofi)"),
    Key([mod], "b", lazy.spawn(browser), desc="Launch browser"),
    Key([mod], "e", lazy.spawn(file_manager), desc="Launch file manager"),
    Key([mod], "r", lazy.spawn("rofi -show run"), desc="Command runner"),

    # ── Window focus (vim + arrows) ──────────────────────────────────────────
    Key([mod], "h", lazy.layout.left(), desc="Focus left"),
    Key([mod], "l", lazy.layout.right(), desc="Focus right"),
    Key([mod], "j", lazy.layout.down(), desc="Focus down"),
    Key([mod], "k", lazy.layout.up(), desc="Focus up"),
    Key([mod], "Left", lazy.layout.left(), desc="Focus left"),
    Key([mod], "Right", lazy.layout.right(), desc="Focus right"),
    Key([mod], "Down", lazy.layout.down(), desc="Focus down"),
    Key([mod], "Up", lazy.layout.up(), desc="Focus up"),
    Key([mod], "space", lazy.layout.next(), desc="Focus next window"),

    # ── Move windows ─────────────────────────────────────────────────────────
    Key([mod, "shift"], "h", lazy.layout.shuffle_left(), desc="Move left"),
    Key([mod, "shift"], "l", lazy.layout.shuffle_right(), desc="Move right"),
    Key([mod, "shift"], "j", lazy.layout.shuffle_down(), desc="Move down"),
    Key([mod, "shift"], "k", lazy.layout.shuffle_up(), desc="Move up"),

    # ── Resize windows ───────────────────────────────────────────────────────
    Key([mod, "control"], "h", lazy.layout.grow_left(), desc="Grow left"),
    Key([mod, "control"], "l", lazy.layout.grow_right(), desc="Grow right"),
    Key([mod, "control"], "j", lazy.layout.grow_down(), desc="Grow down"),
    Key([mod, "control"], "k", lazy.layout.grow_up(), desc="Grow up"),
    Key([mod], "n", lazy.layout.normalize(), desc="Reset window sizes"),

    # ── Layout management ────────────────────────────────────────────────────
    Key([mod], "Tab", lazy.next_layout(), desc="Next layout"),
    Key([mod, "shift"], "Tab", lazy.prev_layout(), desc="Previous layout"),
    Key([mod], "f", lazy.window.toggle_fullscreen(), desc="Toggle fullscreen"),
    Key([mod, "shift"], "f", lazy.window.toggle_floating(), desc="Toggle floating"),
    Key([mod], "q", lazy.window.kill(), desc="Close focused window"),

    # ── Session ──────────────────────────────────────────────────────────────
    Key([mod, "control"], "r", lazy.reload_config(), desc="Reload qtile config"),
    Key([mod, "control"], "q", lazy.shutdown(), desc="Quit qtile"),
    Key([mod], "x", lazy.spawn("rofi -show power-menu -modi power-menu:rofi-power-menu"),
        desc="Power menu"),

    # ── Screenshots ──────────────────────────────────────────────────────────
    Key([], "Print", lazy.spawn("flameshot gui"), desc="Screenshot (region)"),
    Key([mod], "Print", lazy.spawn("flameshot full -c"), desc="Screenshot (full)"),

    # ── Media & brightness (works out of the box on most laptops) ────────────
    Key([], "XF86AudioRaiseVolume",
        lazy.spawn("wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%+"), desc="Volume up"),
    Key([], "XF86AudioLowerVolume",
        lazy.spawn("wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-"), desc="Volume down"),
    Key([], "XF86AudioMute",
        lazy.spawn("wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle"), desc="Mute"),
    Key([], "XF86AudioPlay", lazy.spawn("playerctl play-pause"), desc="Play/pause"),
    Key([], "XF86AudioNext", lazy.spawn("playerctl next"), desc="Next track"),
    Key([], "XF86AudioPrev", lazy.spawn("playerctl previous"), desc="Prev track"),
    Key([], "XF86MonBrightnessUp", lazy.spawn("brightnessctl set +5%"), desc="Brightness up"),
    Key([], "XF86MonBrightnessDown", lazy.spawn("brightnessctl set 5%-"), desc="Brightness down"),
]
