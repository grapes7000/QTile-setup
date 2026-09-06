"""Workspaces (groups).

Six labelled workspaces with nerd-font icons. Extend the ``workspaces`` list to
add more — the keybindings are generated automatically.

  Mod + <n>          -> switch to workspace n
  Mod + Shift + <n>  -> move focused window to workspace n

Python notes (full version in docs/qtile-python-guide.md §6): this file shows a
LIST COMPREHENSION and a FACTORY FUNCTION — define the workspaces once as data,
then GENERATE both the Group objects and their keybindings from that one list.
Add a workspace by adding a tuple below; everything else follows automatically.
"""

from libqtile.config import Group, Key
from libqtile.lazy import lazy

# Each entry is a (name, label) 2-tuple. This is the single source of truth —
# the Groups and the keys are both derived from it.
workspaces = [
    ("1", "󰈹"),   # web
    ("2", "2"),   # code
    ("3", "3"),   # terminal
    ("4", "4"),   # files
    ("5", "󰙯"),   # chat
    ("6", "6"),   # media
]

# LIST COMPREHENSION: "make a Group for each (name, label) pair in workspaces".
# Equivalent to a for-loop that appends to a list, but in one readable line.
# `for name, label in workspaces` unpacks each tuple into the two names.
groups = [Group(name, label=label) for name, label in workspaces]


def init_group_keys(mod: str):
    """FACTORY FUNCTION: build and return the per-workspace keybindings.

    It takes `mod` as a parameter (defined over in keys.py) and returns a fresh
    list of Key objects, so config.py can do `keys += init_group_keys(mod)`.
    Generating these avoids copy-pasting ~12 near-identical Key lines.
    """
    keys = []
    # enumerate(..., start=1) yields (1, item), (2, item)... giving us the number
    # keys 1..6 without a manual counter. `_label` is unpacked but unused — the
    # leading underscore is the convention for "I don't need this value".
    for index, (name, _label) in enumerate(workspaces, start=1):
        # .extend() adds MULTIPLE items to the list (vs .append() = one item).
        keys.extend([
            # str(index): the key on the keyboard is the string "1", not the int 1.
            Key([mod], str(index), lazy.group[name].toscreen(),
                desc=f"Switch to workspace {index}"),
            Key([mod, "shift"], str(index),
                lazy.window.togroup(name, switch_group=True),
                desc=f"Move window to workspace {index}"),
        ])
    return keys
