"""Workspaces (groups).

Six labelled workspaces with nerd-font icons. Extend the ``workspaces`` list to
add more — the keybindings are generated automatically.

  Mod + <n>          -> switch to workspace n
  Mod + Shift + <n>  -> move focused window to workspace n
"""

from libqtile.config import Group, Key
from libqtile.lazy import lazy

# (name, label icon) — labels use Nerd Font glyphs.
workspaces = [
    ("1", "󰈹"),   # web
    ("2", ""),   # code
    ("3", ""),   # terminal
    ("4", ""),   # files
    ("5", "󰙯"),   # chat
    ("6", ""),   # media
]

groups = [Group(name, label=label) for name, label in workspaces]


def init_group_keys(mod: str):
    keys = []
    for index, (name, _label) in enumerate(workspaces, start=1):
        keys.extend([
            Key([mod], str(index), lazy.group[name].toscreen(),
                desc=f"Switch to workspace {index}"),
            Key([mod, "shift"], str(index),
                lazy.window.togroup(name, switch_group=True),
                desc=f"Move window to workspace {index}"),
        ])
    return keys
