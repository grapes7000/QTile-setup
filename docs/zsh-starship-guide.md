---
title: Understanding the zsh + starship Setup
aliases:
  - zsh Starship Guide
  - zshrc explained
  - shell config guide
tags:
  - shell
  - shell/zsh
  - shell/scripting
  - starship
  - dotfiles
  - config-as-code
created: 2026-07-22
source: "QTile-setup repo — zsh/"
up:
  - "[[Shell MOC]]"
  - "[[Linux Ricing MOC]]"
---

# Understanding the zsh + starship Setup

A guided walkthrough of the shell configuration — `zsh/zshrc`, `zsh/aliases.zsh`
and `zsh/starship.toml` — written to teach the [[Shell Scripting]] along the way.
Companion to [[qtile Python Guide|the qtile Python guide]].

> [!important] What a `.zshrc` actually is
> Your `~/.zshrc` is a **shell script that runs top-to-bottom every time you open
> an interactive terminal**. It's not a passive config — it's code. So `if`,
> functions, loops, and command substitution all work here. Order matters (the
> prompt line must be last; syntax-highlighting plugin must load near the end).
> See [[Shell Startup Files]] for the login vs interactive distinction.

> [!info] Concepts covered (for your graph)
> [[Sourcing in Shell]] · [[Environment Variables]] · [[export]] ·
> [[Command Substitution]] · [[eval]] · [[Short-circuit Evaluation]] ·
> [[command -v]] · [[Shell Arrays]] · [[zstyle]] · [[Shell Aliases]] ·
> [[Shell Functions]] · [[Positional Parameters]] · [[Parameter Expansion]] ·
> [[case statement]] · [[Globbing]] · [[bindkey]] · [[Oh My Zsh]] · [[Starship]]

---

## Table of contents

1. [[#1 The big picture]]
2. [[#2 `zshrc` — Oh My Zsh, options, tools]]
3. [[#3 `aliases.zsh` — aliases & functions]]
4. [[#4 `starship.toml` — the themed prompt]]
5. [[#5 The patterns, and where else to use them]]

---

## 1. The big picture

Three files, each with one job:

| File | Role | Loaded by |
|---|---|---|
| `zshrc` | bootstrap: [[Oh My Zsh]], history, options, tools, prompt | zsh at startup (as `~/.zshrc`) |
| `aliases.zsh` | short commands + helper functions | `source`d from `zshrc` |
| `starship.toml` | the prompt's look (colours per theme) | the [[Starship]] binary |

`zshrc` is the conductor; it `source`s `aliases.zsh` and hands the prompt to
starship at the very end.

---

## 2. `zshrc` — Oh My Zsh, options, tools

### Environment variables and `export`

```sh
export ZSH="$HOME/.oh-my-zsh"
export EDITOR="${EDITOR:-nvim}"
export PATH="$HOME/.local/bin:$PATH"
```

An [[Environment Variables|environment variable]] is a named value processes can
read. **[[export]]** marks it so *child* processes inherit it (without `export`
it'd be a plain shell variable, invisible to programs you launch).

- `"${EDITOR:-nvim}"` is [[Parameter Expansion]] with a **default**: "use
  `$EDITOR` if it's set, otherwise `nvim`." Great for respecting an existing
  preference while providing a fallback.
- `PATH="$HOME/.local/bin:$PATH"` **prepends** a directory to the search path by
  rebuilding it with the old value on the end. See [[The PATH Variable]].

### Arrays and Oh My Zsh

```sh
plugins=(
  git sudo fzf zoxide command-not-found colored-man-pages extract
  zsh-completions zsh-autosuggestions zsh-history-substring-search
  zsh-syntax-highlighting
)
source "$ZSH/oh-my-zsh.sh"
```

`plugins=( ... )` is a [[Shell Arrays|shell array]] — a list [[Oh My Zsh]] reads
to decide what to load. **[[Sourcing in Shell|`source`]]** runs another script's
lines *in the current shell* (so its functions/vars stick around), unlike
executing it, which would run in a subshell and vanish. Order matters:
`zsh-syntax-highlighting` must come last so it can wrap everything before it.

> [!note] `zstyle`
> `zstyle ':omz:update' mode auto` configures zsh's [[zstyle|style system]] — a
> hierarchical key/value store that frameworks like OMZ and the completion system
> query. You rarely write your own; you mostly set values a framework documents.

### Options and history with `setopt`

```sh
HISTSIZE=50000
setopt HIST_IGNORE_ALL_DUPS
setopt SHARE_HISTORY
setopt AUTO_CD
setopt CORRECT
```

**[[setopt]]** flips a named zsh behaviour on. Highlights: `SHARE_HISTORY` pools
history across open terminals; `HIST_IGNORE_SPACE` skips commands you prefix with
a space (handy for secrets); `AUTO_CD` lets you type a directory name to enter it.

### `command -v` guards and `eval`

```sh
command -v zoxide >/dev/null 2>&1 && eval "$(zoxide init zsh)"
```

This one line packs three ideas:

- **[[command -v]]** checks whether `zoxide` exists; `>/dev/null 2>&1` throws away
  its output (we only want the exit status). See [[Redirection]].
- **`&&`** is [[Short-circuit Evaluation]]: the right side runs *only if* the left
  succeeded. A compact "if installed, then…".
- **`eval "$(zoxide init zsh)"`** — `$(...)` is [[Command Substitution]] (run a
  command, substitute its *output* as text); [[eval]] then executes that text as
  shell code. Tools ship setup code this way so a single line wires them in.

### `bindkey`

```sh
bindkey '^[[A' history-substring-search-up
```

**[[bindkey]]** maps a key sequence (`^[[A` is the Up arrow's escape code) to a
zsh widget. Here Up/Down search history for lines matching what you've typed.

---

## 3. `aliases.zsh` — aliases & functions

### Aliases with graceful fallback

```sh
if command -v eza >/dev/null 2>&1; then
    alias ls='eza --group-directories-first --icons'
    alias ll='eza -lh --git --icons'
else
    alias ls='ls --color=auto'
    alias ll='ls -lh'
fi
command -v bat >/dev/null 2>&1 && alias cat='bat --paging=never'
```

An **[[Shell Aliases|alias]]** is a text substitution: type `ll`, zsh expands it
to the full command before running. Wrapping them in `command -v` checks means the
config works whether or not the fancy tool is installed — an idea we also used for
[[Optional Dependencies]] on the qtile side.

> [!tip] Distro-aware `update`
> The `update` alias is chosen at load time by checking `command -v pacman/apt/dnf`,
> so the *same* alias does the right upgrade on Arch, Debian, or Fedora. One name,
> three implementations — a shell take on the [[Strategy Pattern]].

### Functions and positional parameters

```sh
mkcd() { mkdir -p "$1" && builtin cd "$1"; }
```

A [[Shell Functions|function]] groups commands under a name. **[[Positional
Parameters|`$1`]]** is the first argument, `$2` the second, etc. `mkcd docs/new`
runs `mkdir -p docs/new && cd docs/new`. `builtin cd` forces the real `cd` even
though we aliased `cd` to zoxide — see [[builtin]].

> [!warning] Always quote your arguments
> `"$1"` (quoted) survives spaces in filenames; bare `$1` would break on
> `my file.txt`. See [[Quoting in Shell]] — the #1 source of shell bugs.

### Defaults, loops, and the `up` function

```sh
up() {
    local n="${1:-1}" p=""
    for ((i = 0; i < n; i++)); do p="../$p"; done
    builtin cd "$p" || return
}
```

- **[[local]]** scopes variables to the function so they don't leak out.
- `"${1:-1}"` — [[Parameter Expansion]] default again: "up" with no arg means 1.
- The `for (( ... ))` C-style [[Shell Loops|loop]] builds `../../../` by
  repetition, then `cd`s there. `|| return` bails if the `cd` fails
  ([[Short-circuit Evaluation]]).

### `case` and globs — the `extract` function

```sh
extract() {
    case "$1" in
        *.tar.gz|*.tgz) tar xzf "$1" ;;
        *.zip)          unzip   "$1" ;;
        *) echo "don't know how to unpack '$1'"; return 1 ;;
    esac
}
```

**[[case statement]]** matches `$1` against [[Globbing|glob]] patterns (`*.zip`
means "anything ending in .zip") and runs the first match. `|` lists alternatives;
`*)` is the catch-all default. This is the shell's `switch`, and glob matching
(not regex) is what makes it read so cleanly for filenames.

### A neat parameter-expansion trick

```sh
alias path='echo -e ${PATH//:/\\n}'
```

`${PATH//:/\n}` is [[Parameter Expansion]] doing **search-and-replace**: replace
every `:` in `$PATH` with a newline, so `path` prints your PATH one entry per
line. `//` means "replace all" (a single `/` would replace only the first).

---

## 4. `starship.toml` — the themed prompt

Unlike the others, this is **[[TOML]]**, a *data* format (not a script). The
[[Starship]] binary reads it to draw the prompt.

### Palettes — the theme-aware trick

```toml
palette = "catppuccin_mocha"

format = "...[](fg:seg1)$os...[](bg:seg2 fg:seg1)$directory..."

[palettes.catppuccin_mocha]
seg1 = "#89b4fa"
seg2 = "#b4befe"
base = "#1e1e2e"
```

The `format` string never mentions a hex colour — it references **named palette
colours** (`seg1`, `seg2`, `base`, …). Each theme defines those names under
`[palettes.<name>]`, and the single top line `palette = "..."` picks which set is
live. Switching the whole prompt's colours = changing one string (the
`switch-theme` script `sed`s it for you). This is the same
[[Indirection|name-not-value indirection]] as the qtile theme loader — and the
same [[Data Contract]]: every palette defines the *same* names.

> [!note] Powerline segments
> The `` / `` glyphs in `format` are [[Nerd Fonts]] powerline characters. Each
> `[](bg:next fg:current)` is the little arrow "transition" between two coloured
> segments; that's why the prompt looks like connected pills.

---

## 5. The patterns, and where else to use them

| Pattern | In these files | Reuse it for |
|---|---|---|
| [[Sourcing in Shell]] | `zshrc` sources `aliases.zsh` | Splitting long rc files |
| [[export]] + [[Parameter Expansion]] defaults | `EDITOR="${EDITOR:-nvim}"` | Respect-or-default any setting |
| [[command -v]] + [[Short-circuit Evaluation]] | tool guards everywhere | "run only if installed" |
| [[Command Substitution]] + [[eval]] | `eval "$(zoxide init zsh)"` | Tool bootstrap one-liners |
| [[Shell Arrays]] | `plugins=(...)` | Any list a program consumes |
| [[Shell Aliases]] with fallback | `ls`/`cat`/`update` | Portable dotfiles |
| [[Shell Functions]] + [[Positional Parameters]] | `mkcd`, `up`, `extract` | Reusable mini-commands |
| [[case statement]] + [[Globbing]] | `extract` | Dispatch on a string/filename |
| [[Parameter Expansion]] replace | `${PATH//:/\n}` | String munging without `sed` |
| [[Indirection]] via named palettes | `starship.toml` | Theme/skin systems |

> [!example]- Try it yourself (click to expand)
> 1. **Add an alias** — put `alias gp='git push'` in `aliases.zsh`, run `reload`.
> 2. **Write a function** — add `mkbak() { cp "$1" "$1.bak"; }` and use it.
> 3. **Swap the prompt palette** — change `palette` in `starship.toml` to
>    `gruvbox`, open a new prompt. ([[Data Contract]] in action.)
> 4. **Read a tool's init** — run `zoxide init zsh` (no `eval`) to *see* the shell
>    code `eval` was executing. ([[Command Substitution]] demystified.)

---

## See also

- [[qtile Python Guide]] — the companion walkthrough for the window manager
- [[Neovim Lua Guide]] — the editor side
- [[Oh My Zsh]] · [[Starship]] · [[Nerd Fonts]]
- [[Configuration as Code]] · [[Dotfiles]]
- Source: the `zsh/` files carry inline teaching comments pointing back here.
