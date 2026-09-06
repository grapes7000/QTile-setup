#!/usr/bin/env bash
# Local rofi menu; cancelled selections never perform an action.
set -euo pipefail
choice=$(printf 'Log out\nSuspend\nReboot\nPower off\n' | rofi -dmenu -i -p Session) || exit 0
case "$choice" in
    'Log out'|'Suspend'|'Reboot'|'Power off') ;;
    *) exit 0 ;;
esac
confirm=$(printf 'Cancel\nConfirm\n' | rofi -dmenu -i -p "$choice?") || exit 0
[ "$confirm" = Confirm ] || exit 0
case "$choice" in
    'Log out') qtile cmd-obj -o cmd -f shutdown ;;
    'Suspend') systemctl suspend ;;
    'Reboot') systemctl reboot ;;
    'Power off') systemctl poweroff ;;
esac
