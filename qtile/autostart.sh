#!/usr/bin/env bash
# Autostart — runs once when qtile starts (hooked from config.py).
# `run` only launches a program if it isn't already running, so this script is
# safe to re-run and safe when some tools aren't installed.

run() {
    # $1 = process name to check, rest = command to launch
    local name="$1"; shift
    if command -v "$1" >/dev/null 2>&1 && ! pgrep -u "$(id -u)" -x "$name" >/dev/null 2>&1; then
        "$@" &
    fi
}

# Compositor — blur, transparency, rounded corners, shadows, fades.
# Uses the tuned config at ~/.config/picom/picom.conf. If picom fails to start
# (e.g. no GLX on a VM) the desktop still works, just without the eye-candy.
export PATH="$HOME/.local/bin:$PATH"
# Disable effects automatically in a VM; session.env can explicitly override it.
QTILE_COMPOSITOR=1
if command -v systemd-detect-virt >/dev/null 2>&1 && systemd-detect-virt --vm --quiet; then
    QTILE_COMPOSITOR=0
fi
if [ -f "$HOME/.config/qtile-setup/session.env" ]; then
    # shellcheck source=/dev/null
    . "$HOME/.config/qtile-setup/session.env"
fi
if [ "$QTILE_COMPOSITOR" = 1 ]; then
    run picom picom --config "$HOME/.config/picom/picom.conf"
fi

# Wallpaper — drop your image at ~/.config/qtile/wallpaper.png (or edit path).
WALL="$HOME/.config/qtile/wallpaper.png"
if command -v feh >/dev/null 2>&1 && [ -f "$WALL" ]; then
    feh --bg-fill "$WALL" &
elif command -v feh >/dev/null 2>&1; then
    # No wallpaper file yet — set a solid colour so the desktop isn't black/ugly.
    xsetroot -solid "#1e1e2e" &
fi

# Network / bluetooth / audio applets in the system tray
run nm-applet nm-applet
run blueman-applet blueman-applet
# PipeWire and WirePlumber are managed by their user services/socket activation.

# Notifications
run dunst dunst

# Screenshot daemon
run flameshot flameshot

# Idle / lock (uncomment if you use them)
# run xss-lock xss-lock -- betterlockscreen -l &

# Keyboard: sensible key-repeat rate
xset r rate 300 50 &
