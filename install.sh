#!/usr/bin/env bash
# install.sh — QTile-setup installer.
#
# Sets up zsh + oh-my-zsh + starship + plugins + modern CLI tools, and symlinks
# the qtile / kitty / zsh configs into place. Auto-detects your package manager
# (pacman / apt / dnf). Idempotent and safe to re-run — existing configs are
# backed up, never clobbered.
#
#   ./install.sh              # full install
#   ./install.sh --no-pkgs    # skip system packages, just link configs
#   ./install.sh --no-shell   # don't change your login shell to zsh
set -euo pipefail

# ── Pretty output ────────────────────────────────────────────────────────────
c_reset=$'\e[0m'; c_blue=$'\e[1;34m'; c_green=$'\e[1;32m'
c_yellow=$'\e[1;33m'; c_red=$'\e[1;31m'
info()  { printf '%s==>%s %s\n' "$c_blue"   "$c_reset" "$*"; }
ok()    { printf '%s  ✓%s %s\n' "$c_green"  "$c_reset" "$*"; }
warn()  { printf '%s  !%s %s\n' "$c_yellow" "$c_reset" "$*"; }
err()   { printf '%s  ✗%s %s\n' "$c_red"    "$c_reset" "$*" >&2; }

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG="$HOME/.config"
STAMP="$(date +%Y%m%d-%H%M%S)"
DO_PKGS=1; DO_SHELL=1
for arg in "$@"; do
    case "$arg" in
        --no-pkgs)  DO_PKGS=0 ;;
        --no-shell) DO_SHELL=0 ;;
        -h|--help)  grep '^#' "$0" | sed 's/^# \{0,1\}//' | head -20; exit 0 ;;
        *) warn "Unknown option: $arg" ;;
    esac
done

# ── Detect package manager ───────────────────────────────────────────────────
PM=""
for candidate in pacman apt dnf; do
    if command -v "$candidate" >/dev/null 2>&1; then PM="$candidate"; break; fi
done

pm_install() {
    # Install packages, tolerating ones that don't exist in a given repo.
    [ "$#" -eq 0 ] && return 0
    case "$PM" in
        pacman) sudo pacman -S --needed --noconfirm "$@" ;;
        apt)    sudo apt-get install -y "$@" ;;
        dnf)    sudo dnf install -y "$@" ;;
    esac
}

install_base_packages() {
    info "Installing base packages via $PM ..."
    case "$PM" in
        apt) sudo apt-get update -y ;;
    esac

    # Common set (names differ slightly per distro).
    local base_pacman=(git curl wget zsh neovim kitty rofi picom feh dunst
        flameshot playerctl brightnessctl network-manager-applet ripgrep fd bat
        fzf eza zoxide starship unzip ttf-jetbrains-mono-nerd python-psutil
        python-qtile qtile-extras)
    local base_apt=(git curl wget zsh neovim kitty rofi picom feh dunst
        flameshot playerctl brightnessctl network-manager-gnome ripgrep fd-find
        bat fzf unzip fonts-jetbrains-mono python3-psutil python3-pip pipx)
    local base_dnf=(git curl wget zsh neovim kitty rofi picom feh dunst
        flameshot playerctl brightnessctl network-manager-applet ripgrep fd-find
        bat fzf eza zoxide unzip jetbrains-mono-fonts python3-psutil python3-pip
        pipx)

    case "$PM" in
        pacman) pm_install "${base_pacman[@]}" ;;
        apt)    pm_install "${base_apt[@]}" ;;
        dnf)    pm_install "${base_dnf[@]}" ;;
        *) warn "No supported package manager found — skipping system packages.";;
    esac
}

# ── qtile (+ extras) — via pipx/pip where the distro package is missing ──────
install_qtile() {
    if command -v qtile >/dev/null 2>&1; then ok "qtile already installed"; return; fi
    info "Installing qtile via pipx/pip ..."
    if command -v pipx >/dev/null 2>&1; then
        pipx install qtile || pip install --user qtile
        pipx inject qtile qtile-extras psutil 2>/dev/null || \
            pip install --user qtile-extras psutil
    else
        pip install --user qtile qtile-extras psutil
    fi
}

# ── Extra CLI tools not always in distro repos ───────────────────────────────
install_extra_tools() {
    # starship — official installer if not present.
    if ! command -v starship >/dev/null 2>&1; then
        info "Installing starship ..."
        curl -sS https://starship.rs/install.sh | sh -s -- --yes || \
            warn "starship install failed — install it manually from starship.rs"
    else ok "starship already installed"; fi

    # eza / zoxide — try cargo as a last resort on distros without a package.
    if ! command -v eza >/dev/null 2>&1 && command -v cargo >/dev/null 2>&1; then
        info "Installing eza via cargo ..."; cargo install eza || true
    fi
    if ! command -v zoxide >/dev/null 2>&1; then
        info "Installing zoxide ..."
        curl -sSfL https://raw.githubusercontent.com/ajeetdsouza/zoxide/main/install.sh \
            | sh || warn "zoxide install failed — see github.com/ajeetdsouza/zoxide"
    fi

    # On Debian/Ubuntu, fd/bat land as fdfind/batcat — add friendly shims.
    mkdir -p "$HOME/.local/bin"
    command -v fdfind  >/dev/null 2>&1 && ! command -v fd  >/dev/null 2>&1 \
        && ln -sf "$(command -v fdfind)"  "$HOME/.local/bin/fd"
    command -v batcat  >/dev/null 2>&1 && ! command -v bat >/dev/null 2>&1 \
        && ln -sf "$(command -v batcat)" "$HOME/.local/bin/bat"
}

# ── oh-my-zsh + plugins ──────────────────────────────────────────────────────
install_ohmyzsh() {
    if [ -d "$HOME/.oh-my-zsh" ]; then
        ok "oh-my-zsh already installed"
    else
        info "Installing oh-my-zsh ..."
        RUNZSH=no CHSH=no KEEP_ZSHRC=yes \
            sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)"
    fi

    local ZC="${ZSH_CUSTOM:-$HOME/.oh-my-zsh/custom}"
    clone() { # clone <repo-url> <dest> — skip if already there
        [ -d "$2" ] && { ok "$(basename "$2") already present"; return; }
        git clone --depth=1 "$1" "$2"
    }
    info "Installing zsh plugins ..."
    clone https://github.com/zsh-users/zsh-autosuggestions          "$ZC/plugins/zsh-autosuggestions"
    clone https://github.com/zsh-users/zsh-syntax-highlighting       "$ZC/plugins/zsh-syntax-highlighting"
    clone https://github.com/zsh-users/zsh-completions               "$ZC/plugins/zsh-completions"
    clone https://github.com/zsh-users/zsh-history-substring-search  "$ZC/plugins/zsh-history-substring-search"
}

# ── Symlink configs (backing up anything already there) ──────────────────────
link() { # link <source> <target>
    local src="$1" dst="$2"
    mkdir -p "$(dirname "$dst")"
    if [ -L "$dst" ] && [ "$(readlink -f "$dst")" = "$(readlink -f "$src")" ]; then
        ok "$dst already linked"; return
    fi
    if [ -e "$dst" ] || [ -L "$dst" ]; then
        mv "$dst" "$dst.bak.$STAMP"
        warn "backed up existing $dst -> $dst.bak.$STAMP"
    fi
    ln -s "$src" "$dst"
    ok "linked $dst"
}

link_configs() {
    info "Linking configuration files ..."
    # zsh
    link "$REPO_DIR/zsh/zshrc"        "$HOME/.zshrc"
    link "$REPO_DIR/zsh/aliases.zsh"  "$CONFIG/zsh/aliases.zsh"
    link "$REPO_DIR/zsh/starship.toml" "$CONFIG/starship.toml"
    # qtile
    link "$REPO_DIR/qtile"            "$CONFIG/qtile"
    chmod +x "$REPO_DIR/qtile/autostart.sh"
    # neovim
    link "$REPO_DIR/nvim"             "$CONFIG/nvim"
    # picom (blur + transparency compositor)
    link "$REPO_DIR/picom/picom.conf" "$CONFIG/picom/picom.conf"
    # kitty
    link "$REPO_DIR/kitty/kitty.conf" "$CONFIG/kitty/kitty.conf"
    mkdir -p "$CONFIG/kitty/themes"
    for t in "$REPO_DIR"/kitty/themes/*.conf; do
        link "$t" "$CONFIG/kitty/themes/$(basename "$t")"
    done
    # default kitty theme -> match qtile's default (catppuccin_mocha)
    [ -e "$CONFIG/kitty/theme.conf" ] || \
        ln -sf "themes/catppuccin_mocha.conf" "$CONFIG/kitty/theme.conf"
    # theme switcher on PATH
    chmod +x "$REPO_DIR/scripts/switch-theme.sh"
    link "$REPO_DIR/scripts/switch-theme.sh" "$HOME/.local/bin/switch-theme"
}

# ── Login shell ──────────────────────────────────────────────────────────────
set_default_shell() {
    [ "$DO_SHELL" -eq 0 ] && { warn "skipping shell change (--no-shell)"; return; }
    local zsh_path; zsh_path="$(command -v zsh || true)"
    [ -z "$zsh_path" ] && { warn "zsh not found — cannot set default shell"; return; }
    if [ "${SHELL:-}" = "$zsh_path" ]; then ok "zsh is already your default shell"; return; fi
    info "Setting zsh as your default shell ..."
    if chsh -s "$zsh_path" 2>/dev/null; then
        ok "default shell set to zsh (log out/in to take effect)"
    else
        warn "couldn't run chsh automatically — run:  chsh -s $zsh_path"
    fi
}

# ── Run ──────────────────────────────────────────────────────────────────────
main() {
    info "QTile-setup installer — repo: $REPO_DIR"
    [ -z "$PM" ] && warn "Unknown package manager; will still link configs and install user-level tools."

    if [ "$DO_PKGS" -eq 1 ] && [ -n "$PM" ]; then
        install_base_packages
        install_qtile
        install_extra_tools
    else
        warn "skipping system packages (--no-pkgs or no package manager)"
    fi

    install_ohmyzsh
    link_configs
    set_default_shell

    echo
    ok "All done!"
    cat <<EOF

Next steps:
  • Log out and pick 'qtile' from your display manager (or add 'exec qtile start'
    to ~/.xinitrc if you use startx).
  • Open a new terminal to load zsh + starship.
  • Switch the whole look any time:   switch-theme          (interactive)
                                       switch-theme gruvbox  (direct)
  • Or edit ONE line — ACTIVE_THEME — in  ~/.config/qtile/theme.py, then Mod+Ctrl+r.

Tip: install a Nerd Font if the prompt/bar icons look wrong (JetBrainsMono Nerd
Font is pulled in automatically on most distros).
EOF
}

main "$@"
