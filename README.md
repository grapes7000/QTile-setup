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
./install.sh --vm    # omit --vm on a physical desktop
```

Run as your regular desktop user with sudo access, **not** as root. On a fresh
Arch installation, install `git` and `sudo` first and ensure networking works.
The installer detects `pacman` / `apt` / `dnf`; **Arch/X11 is the validated
installation target**. The apt/dnf paths are best-effort and may need additional
distro-specific packages. Arch uses a full `pacman -Syu` transaction to avoid
partial upgrades; review its package/conflict prompts.

Configs are symlinked into `~/.config`, with timestamped backups of existing
files. Keep the checkout in place: moving it breaks those links. A new
`~/.xinitrc` is supplied only if you do not already have one. Existing session
configuration and your network service selection are preserved.

Then:
- Log out/in and choose **Qtile (X11)** in your existing display manager, or run
  `startx` from a local text console. If you already had an `.xinitrc`, its final
  window-manager command must be `exec qtile start`.
- On a fresh VM using NetworkManager, enable it with
  `sudo systemctl enable --now NetworkManager`. Do not enable competing network
  managers on an already-configured machine.
- Open a new terminal to get zsh + starship.

Installer flags:

```bash
./install.sh --no-pkgs    # skip packages; still downloads Oh My Zsh/plugins
./install.sh --offline    # link configs only; no downloads or shell change
./install.sh --vm         # persistently disable Picom for this user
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

**Option B — Qtile only, by hand:** edit `ACTIVE_THEME` in `~/.config/qtile/theme.py`:

```python
ACTIVE_THEME = "nord"     # <- change this, then press  Mod+Ctrl+r
```

Qtile **colors and shapes** (gaps, bar-widget corner radius, border width, bar height, font)
come from the theme file, so the entire look changes together. For example
`gruvbox` deliberately uses chunkier borders and near-square corners for a retro
feel, while the Catppuccin flavors are soft and rounded.

Using `switch-theme` keeps the four supported applications in sync. Picom
window corners, Rofi, Dunst and wallpaper are configured separately. The **starship prompt** uses matching palettes and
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
| `Mod + x` | Confirmed logout / suspend / reboot / power-off menu |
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
- **Desktop (Arch):** Qtile, Xorg/startx, Kitty, Rofi, Firefox, Thunar, Dunst,
  Feh, Flameshot, playerctl, brightnessctl, NetworkManager applet, Blueman
- **Audio (Arch):** PipeWire, pipewire-pulse, WirePlumber, alsa-utils, pavucontrol;
  services/socket activation manage audio, rather than autostart spawning daemons
- **Optional bar decorations:** `qtile-extras` is an AUR package on Arch and is
  excluded from the official pacman transaction. Install a release matching
  your Qtile version for rounded widget backgrounds. Without it, the bar uses
  stock Qtile widgets.
- **Compositor:** picom, pre-configured for blur, transparency, rounded corners,
  shadows and fades (see below)
- **Font:** JetBrainsMono Nerd Font (needed for the icons/glyphs)

---

## Compositor — blur & transparency

The desktop uses **picom** for a modern "glass" look, configured in
[`picom/picom.conf`](picom/picom.conf) (symlinked to `~/.config/picom/picom.conf`
and launched from `qtile/autostart.sh`). Out of the box you get:

- **Blur** — `dual_kawase` blur behind translucent windows
- **Transparency** — inactive windows dim to `0.92`; terminals ~`0.90`,
  rofi/dunst ~`0.95`; **fullscreen apps are forced fully opaque** so video and
  games stay sharp
- **Rounded corners** (10px, matching the bar), soft **shadows**, and quick
  **fade** animations
- `glx` backend + vsync (tear-free)

**Tuning** (all values are commented in `picom.conf`):

| Want | Change |
|---|---|
| More / less blur | `blur.strength` (1–10) |
| More / less see-through terminal | the `kitty`/`Alacritty` line under `opacity-rule`, or `background_opacity` in `kitty/kitty.conf` |
| Rounder / sharper corners | `corner-radius` |

### Disabling picom (VMs & GPU-less machines)

Picom is automatically skipped when `systemd-detect-virt --vm` detects a VM.
`./install.sh --vm` also saves `QTILE_COMPOSITOR=0` in
`~/.config/qtile-setup/session.env`. This preference lives outside the repository.

To override detection, put `QTILE_COMPOSITOR=1` in that file and start a new
session. GLX and blur require suitable graphics support. If effects lag, use
`backend = "xrender"` and `method = "none"` in `picom.conf`.

To stop a running compositor immediately, run `pkill picom`. Autostart runs
**once per session**; reloading Qtile does not stop or restart its background
programs. Editing `session.env` affects the next session.

To make picom **fully opaque again** without removing it, set
`inactive-opacity = 1.0`, `frame-opacity = 1.0`, and clear the `opacity-rule`
list.

---

## Repository layout

```
install.sh                 auto-detecting installer
scripts/switch-theme.sh    one-command theme swapper (linked as `switch-theme`)
scripts/power-menu.sh      local Rofi session menu with confirmation
session/xinitrc            initial X11 session launcher
tests/test_setup.py        isolated installer/theme regression checks
zsh/
  zshrc                    oh-my-zsh + starship + plugins
  aliases.zsh              all aliases & helper functions
  starship.toml            the prompt (one palette per theme; `palette = ...`)
nvim/
  init.lua                 lean neovim config (lazy.nvim + lualine)
  lua/theme.lua            <- active colorscheme (one line)
docs/
  qtile-python-guide.md    learn the Python behind the qtile config
  zsh-starship-guide.md    learn the shell (zshrc, aliases, starship)
  neovim-lua-guide.md      learn the Lua (init.lua, theme.lua)
qtile/
  config.py                thin entry point (wires the modules together)
  theme.py                 <- ACTIVE_THEME lives here
  themes/*.py              one file per preset: colors{} + shape{}
  modules/                 keys, groups, layouts, screens (bar), mouse
  autostart.sh             compositor, wallpaper, applets on startup
kitty/
  kitty.conf               includes theme.conf
  themes/*.conf            matching kitty palette per preset
picom/
  picom.conf               compositor: blur, transparency, corners, shadows
```

---

## Learn the code

Want to understand *how* everything works and pick up reusable skills along the
way? Three file-by-file walkthroughs, each formatted for an Obsidian vault
(frontmatter, tags, `[[wikilinks]]`, callouts) and paired with inline teaching
comments in the code that point back to the guide's sections:

- **[`docs/qtile-python-guide.md`](docs/qtile-python-guide.md)** — the **Python**
  behind qtile: dynamic imports, factory functions, `**kwargs` unpacking,
  decorators, comprehensions, optional dependencies…
- **[`docs/zsh-starship-guide.md`](docs/zsh-starship-guide.md)** — the **shell**:
  sourcing, `export`, `command -v` guards, `eval "$(...)"`, arrays, functions,
  `case`/globs, parameter expansion, and starship's palette trick.
- **[`docs/neovim-lua-guide.md`](docs/neovim-lua-guide.md)** — the **Lua**:
  modules & `require`, the `vim` API, tables, the `and/or` idiom, `pcall`, and
  lazy.nvim plugin specs.

Read each guide alongside its config files — the comments and the explanation
line up section by section.

---

## Adding your own theme

Drop one file in `qtile/themes/`, say `mytheme.py`, copying the structure of any
existing theme — it must define a `colors` dict and a `shape` dict with the same
keys (they're validated on load, so a typo fails loudly with a clear message).
Use lowercase letters, digits and underscores for preset names. Qtile discovers it automatically. To carry the same name across everything else,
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

## Validation

Run `python -m unittest discover -s tests -v` for isolated installer and theme
regressions. They never install packages or alter your live configuration.
With ShellCheck installed, run:

```bash
shellcheck -S warning install.sh scripts/*.sh qtile/autostart.sh session/xinitrc
```

The configuration has also been imported and validated with Qtile 0.37.0,
including all six themes, reloads, stock widgets and matching Qtile extras. A graphical VM session still
needs checking for display-driver, compositor and audio behavior.
