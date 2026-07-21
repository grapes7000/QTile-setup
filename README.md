# QTile-setup

A modern, clean, and *pretty* Linux desktop kit — a fully-themed **qtile** window
manager plus a batteries-included **zsh + oh-my-zsh + starship** shell, with
**one-line theme switching** across the whole system.

Ships with 6 ready-to-use theme presets (colors **and** shapes in one file each):

| Preset | | Preset |
|---|---|---|
| `nord` | | `catppuccin_frappe` |
| `catppuccin_latte` | | `catppuccin_macchiato` |
| `gruvbox` | | `catppuccin_mocha` *(default)* |

---

## Quick start

```bash
git clone https://github.com/grapes7000/qtile-setup.git ~/QTile-setup
cd ~/QTile-setup
./install.sh
```

The installer **auto-detects your package manager** (`pacman` / `apt` / `dnf`),
installs everything, and symlinks the configs into `~/.config` (backing up
anything already there — nothing is silently overwritten).

Then:
- Log out and choose **qtile** at your display manager (or add `exec qtile start`
  to `~/.xinitrc` if you use `startx`).
- Open a new terminal to get zsh + starship.

Installer flags:

```bash
./install.sh --no-pkgs    # only link configs, skip system packages
./install.sh --no-shell   # don't change your login shell to zsh
```

---

## Switching themes — the whole point

**Option A — one command** (changes qtile *and* kitty, then live-reloads both):

```bash
switch-theme            # interactive picker (uses fzf/rofi if available)
switch-theme gruvbox    # switch directly
switch-theme --list     # list available presets
```

**Option B — one line, by hand:** edit `ACTIVE_THEME` in `~/.config/qtile/theme.py`:

```python
ACTIVE_THEME = "nord"     # <- change this, then press  Mod+Ctrl+r
```

Both **colors and shapes** (gaps, corner radius, border width, bar height, font)
come from the theme file, so the entire look changes together. For example
`gruvbox` deliberately uses chunkier borders and near-square corners for a retro
feel, while the Catppuccin flavors are soft and rounded.

---

## Keybindings (cheat-sheet)

`Mod` = **Super** (Windows key).

| Keys | Action |
|---|---|
| `Mod + Return` | Terminal (kitty) |
| `Mod + d` | App launcher (rofi) |
| `Mod + b` / `Mod + e` | Browser / file manager |
| `Mod + q` | Close window |
| `Mod + h/j/k/l` | Focus left/down/up/right |
| `Mod + Shift + h/j/k/l` | Move window |
| `Mod + Ctrl + h/j/k/l` | Resize window |
| `Mod + Tab` | Next layout |
| `Mod + f` / `Mod + Shift + f` | Fullscreen / toggle floating |
| `Mod + 1..6` | Switch to workspace |
| `Mod + Shift + 1..6` | Send window to workspace |
| `Mod + Ctrl + r` | Reload qtile (apply theme changes) |
| `Mod + Ctrl + q` | Quit qtile |
| `Print` / `Mod + Print` | Screenshot region / full |
| Media & brightness keys | Volume, play/pause, brightness |

Full list: [`qtile/modules/keys.py`](qtile/modules/keys.py).

---

## Terminal shortcuts (aliases)

A few highlights — full list in [`zsh/aliases.zsh`](zsh/aliases.zsh):

| Alias | Does |
|---|---|
| `..`, `...`, `....` | Go up 1/2/3 directories |
| `ll`, `la`, `lt` | Long / all / tree listing (via `eza`) |
| `cd` | Smart jump via `zoxide` (learns your dirs) |
| `g`, `gs`, `ga`, `gc`, `gp`, `gl`, `gd` | git status/add/commit/push/log/diff |
| `lazy` | lazygit |
| `update` | Distro-aware system upgrade |
| `please` / `fk` | Re-run last command with `sudo` |
| `cat`, `grep`, `find` | Upgraded to `bat`, `ripgrep`, `fd` |
| `myip`, `localip`, `ports` | Networking info |
| `reload` | Re-source `~/.zshrc` |
| `theme` | Open the theme switcher file in `$EDITOR` |

Helper functions: `mkcd <dir>`, `backup <file>`, `up <n>`, `f` (fuzzy-open a
file), `extract <archive>` (unpacks almost any archive format).

---

## What gets installed

- **Shell:** zsh, oh-my-zsh, starship prompt
- **zsh plugins:** autosuggestions, syntax-highlighting, completions,
  history-substring-search, plus omz's `git`, `sudo`, `fzf`, `zoxide`,
  `extract`, `colored-man-pages`
- **CLI tools:** eza, bat, fd, ripgrep, fzf, zoxide
- **Desktop:** qtile (+ qtile-extras for the rounded "pill" bar), kitty, rofi,
  picom, dunst, feh, flameshot, playerctl, brightnessctl, network applet
- **Font:** JetBrainsMono Nerd Font (needed for the icons/glyphs)

---

## Repository layout

```
install.sh                 auto-detecting installer
scripts/switch-theme.sh    one-command theme swapper (linked as `switch-theme`)
zsh/
  zshrc                    oh-my-zsh + starship + plugins
  aliases.zsh              all aliases & helper functions
  starship.toml            the prompt
qtile/
  config.py                thin entry point (wires the modules together)
  theme.py                 <- ACTIVE_THEME lives here
  themes/*.py              one file per preset: colors{} + shape{}
  modules/                 keys, groups, layouts, screens (bar), mouse
  autostart.sh             compositor, wallpaper, applets on startup
kitty/
  kitty.conf               includes theme.conf
  themes/*.conf            matching kitty palette per preset
```

---

## Adding your own theme

Drop one file in `qtile/themes/`, say `mytheme.py`, copying the structure of any
existing theme — it must define a `colors` dict and a `shape` dict with the same
keys (they're validated on load, so a typo fails loudly with a clear message).
Optionally add a matching `kitty/themes/mytheme.conf`. Then:

```bash
switch-theme mytheme
```

No code changes needed — the loader and switcher discover it automatically.

---

## Notes

- Configs are **symlinked** from this repo, so `git pull` here updates your live
  setup. The repo is the single source of truth.
- The bar uses `qtile-extras` for rounded pill widgets when available and falls
  back to stock (square) qtile widgets if it isn't — nothing breaks either way.
- Icons look wrong? Make sure a **Nerd Font** is installed and selected in your
  terminal (the installer pulls in JetBrainsMono Nerd Font on most distros).
