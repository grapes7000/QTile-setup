#!/usr/bin/env bash
# Autostart — runs once when qtile starts (hooked from config.py).
# `run` only launches a program if it isn't already running, so this script is
# safe to re-run and safe when some tools aren't installed.

run() {
    # $1 = process name to check, rest = command to launch
    local name="$1"; shift
    if ! pgrep -x "$name" >/dev/null 2>&1; then
        "$@" &
    fi
}

# Compositor — blur, transparency, rounded corners, shadows, fades.
# Uses the tuned config at ~/.config/picom/picom.conf. If picom fails to start
# (e.g. no GLX on a VM) the desktop still works, just without the eye-candy.
run picom picom --daemon --config "$HOME/.config/picom/picom.conf"

# Wallpaper — drop your image at ~/.config/qtile/wallpaper.png (or edit path).
WALL="$HOME/.config/qtile/wallpaper.png"
if command -v feh >/dev/null 2>&1 && [ -f "$WALL" ]; then
    feh --bg-fill "$WALL" &
elif command -v feh >/dev/null 2>&1; then
    # No wallpaper file yet — set a solid colour so the desktop isn't black/ugly.
    feh --bg-fill --image-bg "#1e1e2e" /dev/null 2>/dev/null || \
        xsetroot -solid "#1e1e2e" &
fi

# Network / bluetooth / audio applets in the system tray
run nm-applet nm-applet --indicator
run blueman-applet blueman-applet
command -v pipewire >/dev/null 2>&1 && run pipewire pipewire

# Notifications
run dunst dunst

# Screenshot daemon
run flameshot flameshot

# Idle / lock (uncomment if you use them)
# run xss-lock xss-lock -- betterlockscreen -l &

# Keyboard: sensible key-repeat rate
xset r rate 300 50 &
