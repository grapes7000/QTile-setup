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

**Option A — one command** — reskins **qtile, kitty, the starship prompt, and
Neovim** together, live-reloading qtile and kitty:

```bash
switch-theme            # interactive picker (uses fzf/rofi if available)
switch-theme gruvbox    # switch directly
switch-theme --list     # list available presets
```

(The starship prompt updates on your next prompt automatically; open Neovim
instances pick up the new colorscheme the next time you launch them.)

**Option B — one line, by hand:** edit `ACTIVE_THEME` in `~/.config/qtile/theme.py`:

```python
ACTIVE_THEME = "nord"     # <- change this, then press  Mod+Ctrl+r
```

Both **colors and shapes** (gaps, corner radius, border width, bar height, font)
come from the theme file, so the entire look changes together. For example
`gruvbox` deliberately uses chunkier borders and near-square corners for a retro
feel, while the Catppuccin flavors are soft and rounded.

Everything stays in sync — the **starship prompt** uses matching palettes and
**Neovim** loads the matching colorscheme (with a themed `lualine` statusline),
so your bar, terminal, prompt, and editor all share one look.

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

- **Shell:** zsh, oh-my-zsh, starship prompt (theme-aware palettes)
- **zsh plugins:** autosuggestions, syntax-highlighting, completions,
  history-substring-search, plus omz's `git`, `sudo`, `fzf`, `zoxide`,
  `extract`, `colored-man-pages`
- **Editor:** Neovim with a lean `init.lua` (lazy.nvim, themed `lualine`, and
  matching colorschemes: catppuccin, nord.nvim, gruvbox.nvim)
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
  starship.toml            the prompt (one palette per theme; `palette = ...`)
nvim/
  init.lua                 lean neovim config (lazy.nvim + lualine)
  lua/theme.lua            <- active colorscheme (one line)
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
qtile discovers it automatically. To carry the same name across everything else,
optionally add:

- `kitty/themes/mytheme.conf` — a matching kitty palette
- a `[palettes.mytheme]` block in `zsh/starship.toml`
- an entry in the `THEMES` table in `nvim/init.lua` (pointing at a colorscheme
  plugin/variant)

Then:

```bash
switch-theme mytheme
```

`switch-theme` sets all of them at once; anything you didn't add is simply left
untouched (Neovim, for instance, falls back to its default colorscheme).

---

## Notes

- Configs are **symlinked** from this repo, so `git pull` here updates your live
  setup. The repo is the single source of truth.
- The bar uses `qtile-extras` for rounded pill widgets when available and falls
  back to stock (square) qtile widgets if it isn't — nothing breaks either way.
- Icons look wrong? Make sure a **Nerd Font** is installed and selected in your
  terminal (the installer pulls in JetBrainsMono Nerd Font on most distros).
