"""Qtile entry point.

This file stays intentionally thin — it just wires together the modules in
``modules/`` and the active ``theme.py``. Edit those, not this. To change the
whole look, edit ``ACTIVE_THEME`` in ``theme.py`` and press Mod+Ctrl+r.

Learning the Python? Start with docs/qtile-python-guide.md — it walks through
this whole config file-by-file. qtile *imports* this module and reads specific
names out of it (keys, groups, layouts, screens, mouse, and the flags below),
so our job is simply to build those names.
"""

import os
import subprocess
import sys

from libqtile import hook

# Put THIS file's own folder on Python's import search path (sys.path) so the
# lines below can find our neighbouring `theme.py` and `modules/` package.
#   __file__                -> path to this file
#   os.path.abspath(...)    -> make it absolute (survives symlinks/relative runs)
#   os.path.dirname(...)    -> strip the filename, leaving the directory
#   sys.path.insert(0, ...) -> search it FIRST, so our names win
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# These imports MUST come after the sys.path line above, which is why linters
# are told to ignore "E402: import not at top of file" via `# noqa: E402`.
# Each name here was built by the module it comes from.
from theme import colors, shape  # noqa: E402
from modules.keys import keys, mod  # noqa: E402
from modules.groups import groups, init_group_keys  # noqa: E402
from modules.layouts import layouts, floating_layout  # noqa: E402
from modules.mouse import mouse  # noqa: E402
from modules.screens import screens, widget_defaults, extension_defaults  # noqa: E402

# `keys` is a list; `+=` extends it in place. init_group_keys(mod) returns a
# freshly-built list of per-workspace Key objects (see modules/groups.py), so
# the final keymap = the static keys + the generated group keys.
keys += init_group_keys(mod)

# ── Global behaviour ─────────────────────────────────────────────────────────
dgroups_key_binder = None
dgroups_app_rules = []  # type: list
follow_mouse_focus = True
bring_front_click = "floating_only"
cursor_warp = False
auto_fullscreen = True
focus_on_window_activation = "smart"
reconfigure_screens = True
auto_minimize = True
wl_input_rules = None
wmname = "LG3D"  # helps some Java apps behave


# A DECORATOR registers the function below as a callback. qtile calls
# autostart() exactly once, the first time it starts (not on every reload).
# This is the standard way to hook into an event system.
@hook.subscribe.startup_once
def autostart():
    """Run the autostart script once per session."""
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "autostart.sh")
    if os.path.isfile(script):
        # Popen launches the script and returns immediately (non-blocking),
        # unlike subprocess.run which would wait for it to finish.
        subprocess.Popen([script])
