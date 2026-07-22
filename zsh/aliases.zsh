# Aliases & helper functions — short, intuitive, easy to remember.
# Sourced from ~/.zshrc. Each alias degrades gracefully if the tool is missing.
#
# Learning the shell? See docs/zsh-starship-guide.md §3. An ALIAS is a text
# substitution (type `ll`, the shell expands it before running). A FUNCTION can
# take arguments ($1, $2, ...) and run real logic.

# ── Navigation ───────────────────────────────────────────────────────────────
alias ..='cd ..'
alias ...='cd ../..'
alias ....='cd ../../..'
alias .....='cd ../../../..'
alias -- -='cd -'          # jump back to the previous directory
alias ~='cd ~'
# Smart cd: use zoxide if available (learns your most-used dirs), else plain cd.
if command -v zoxide >/dev/null 2>&1; then
    alias cd='z'
    alias cdi='zi'         # interactive fuzzy jump
fi

# ── Listing (eza = a modern, colourful ls with icons) ────────────────────────
if command -v eza >/dev/null 2>&1; then
    alias ls='eza --group-directories-first --icons'
    alias l='eza -1 --icons'
    alias ll='eza -lh --group-directories-first --icons --git'
    alias la='eza -lah --group-directories-first --icons --git'
    alias lt='eza --tree --level=2 --icons'
    alias ltt='eza --tree --level=3 --icons'
else
    alias ls='ls --color=auto --group-directories-first'
    alias l='ls -1'
    alias ll='ls -lh'
    alias la='ls -lah'
    alias lt='ls -R'
fi

# ── Better core tools (fall back to the originals if not installed) ──────────
command -v bat  >/dev/null 2>&1 && alias cat='bat --paging=never' && alias catp='bat'
command -v rg   >/dev/null 2>&1 && alias grep='rg'
command -v fd   >/dev/null 2>&1 && alias find='fd'
command -v btop >/dev/null 2>&1 && alias top='btop'
command -v duf  >/dev/null 2>&1 && alias df='duf'
command -v dust >/dev/null 2>&1 && alias du='dust'

# ── Git (the essentials, muscle-memory friendly) ─────────────────────────────
alias g='git'
alias gs='git status -sb'
alias ga='git add'
alias gaa='git add --all'
alias gc='git commit -m'
alias gca='git commit --amend'
alias gp='git push'
alias gpl='git pull'
alias gf='git fetch --all --prune'
alias gl='git log --oneline --graph --decorate -20'
alias gll='git log --oneline --graph --decorate --all'
alias gd='git diff'
alias gds='git diff --staged'
alias gco='git checkout'
alias gcb='git checkout -b'
alias gb='git branch'
alias gsw='git switch'
alias grh='git reset --hard'
alias gst='git stash'
alias gstp='git stash pop'
command -v lazygit >/dev/null 2>&1 && alias lazy='lazygit'

# ── System (distro-aware `update`) ───────────────────────────────────────────
if   command -v pacman >/dev/null 2>&1; then
    alias update='sudo pacman -Syu'
    alias install='sudo pacman -S'
    alias search='pacman -Ss'
    command -v yay >/dev/null 2>&1 && alias aur='yay -S'
elif command -v apt >/dev/null 2>&1; then
    alias update='sudo apt update && sudo apt upgrade'
    alias install='sudo apt install'
    alias search='apt search'
elif command -v dnf >/dev/null 2>&1; then
    alias update='sudo dnf upgrade --refresh'
    alias install='sudo dnf install'
    alias search='dnf search'
fi

# ── Handy shortcuts ──────────────────────────────────────────────────────────
alias c='clear'
alias cls='clear'
alias v="\$EDITOR"
alias e="\$EDITOR"
alias vim='nvim'
alias reload='source ~/.zshrc && echo "  zsh reloaded"'
alias zshrc="\$EDITOR ~/.zshrc"
alias please='sudo $(fc -ln -1)'   # re-run last command with sudo
alias fk='sudo $(fc -ln -1)'
alias myip='curl -s https://ifconfig.me && echo'
alias localip="ip -4 addr | grep -oP '(?<=inet\s)\d+(\.\d+){3}' | grep -v '127.0.0.1'"
alias ports='sudo ss -tulpn'
alias path='echo -e ${PATH//:/\\n}'
alias week='date +%V'
alias now='date +"%T"'
alias qtile-log='tail -f ~/.local/share/qtile/qtile.log'
alias theme="\$EDITOR ~/.config/qtile/theme.py"   # jump straight to the theme switcher

# ── Helper functions ─────────────────────────────────────────────────────────
# $1 is the first argument. ALWAYS quote it ("$1") so filenames with spaces work.
# `builtin cd` forces the real cd even though we aliased `cd` to zoxide above.

# mkcd — make a directory and cd into it in one step.
mkcd() { mkdir -p "$1" && builtin cd "$1"; }

# backup — copy a file to file.bak.<timestamp>. $(date ...) is command
# substitution: the date command's output is spliced into the filename.
backup() { cp -r "$1" "$1.bak.$(date +%Y%m%d-%H%M%S)"; }

# up — go up N directories:  `up 3` == cd ../../..
up() {
    # `local` scopes these to the function. "${1:-1}" defaults to 1 if no arg.
    local n="${1:-1}" p=""
    # C-style loop builds "../../../" by repetition.
    for ((i = 0; i < n; i++)); do p="../$p"; done
    builtin cd "$p" || return   # || return: bail if the cd fails
}

# f — fuzzy-find a file and open it in $EDITOR (needs fzf).
f() {
    local file
    file="$(fzf)" && [ -n "$file" ] && "$EDITOR" "$file"
}

# extract — unpack (almost) any archive by extension.
# `case` matches $1 against GLOB patterns (*.zip = "ends in .zip") and runs the
# first match; `|` lists alternatives, `*)` is the catch-all default.
extract() {
    if [ -z "$1" ] || [ ! -f "$1" ]; then   # -z: empty?  ! -f: not a file?
        echo "usage: extract <archive>"; return 1
    fi
    case "$1" in
        *.tar.bz2|*.tbz2) tar xjf "$1" ;;
        *.tar.gz|*.tgz)   tar xzf "$1" ;;
        *.tar.xz)         tar xJf "$1" ;;
        *.tar)            tar xf  "$1" ;;
        *.bz2)            bunzip2 "$1" ;;
        *.gz)             gunzip  "$1" ;;
        *.zip)            unzip   "$1" ;;
        *.rar)            unrar x "$1" ;;
        *.7z)             7z x    "$1" ;;
        *.Z)              uncompress "$1" ;;
        *) echo "extract: don't know how to unpack '$1'" ; return 1 ;;
    esac
}
