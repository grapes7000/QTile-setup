"""Qtile entry point.

This file stays intentionally thin — it just wires together the modules in
``modules/`` and the active ``theme.py``. Edit those, not this. To change the
whole look, edit ``ACTIVE_THEME`` in ``theme.py`` and press Mod+Ctrl+r.
"""

import os
import subprocess
import sys

from libqtile import hook

# Make this directory importable regardless of how qtile launches us, so
# ``from theme import ...`` and ``from modules import ...`` resolve.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from theme import colors, shape  # noqa: E402
from modules.keys import keys, mod  # noqa: E402
from modules.groups import groups, init_group_keys  # noqa: E402
from modules.layouts import layouts, floating_layout  # noqa: E402
from modules.mouse import mouse  # noqa: E402
from modules.screens import screens, widget_defaults, extension_defaults  # noqa: E402

# Merge the per-workspace switch/move bindings into the main key list.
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


@hook.subscribe.startup_once
def autostart():
    """Run the autostart script once per session."""
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "autostart.sh")
    if os.path.isfile(script):
        subprocess.Popen([script])
