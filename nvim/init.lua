-- init.lua — managed by QTile-setup.
--
-- A lean, modern Neovim config whose colorscheme matches your desktop theme.
-- The active theme lives in lua/theme.lua (one line); `switch-theme` keeps it
-- in sync with qtile, kitty and starship.
--
-- Learning Lua? See docs/neovim-lua-guide.md. Neovim runs this file as a Lua
-- script and you talk to the editor through the global `vim` table
-- (vim.g, vim.opt, vim.keymap, vim.fn, vim.cmd).

-- ── Leader (set before plugins) ─────────────────────────────────────────────
-- vim.g = global editor variables. The leader is a prefix for your shortcuts
-- (Space here). It MUST be set before plugins load, or their mappings mismatch.
vim.g.mapleader = " "
vim.g.maplocalleader = " "

-- ── Sensible options ────────────────────────────────────────────────────────
-- `local` scopes a name to this file. (Lua variables are GLOBAL by default
-- unless you write `local` — a classic gotcha.) Here we shorten vim.opt to opt.
local opt = vim.opt
opt.number = true
opt.relativenumber = true
opt.mouse = "a"
opt.clipboard = "unnamedplus"     -- share the system clipboard
opt.termguicolors = true          -- 24-bit colour (needed for the themes)
opt.expandtab = true
opt.shiftwidth = 4
opt.tabstop = 4
opt.smartindent = true
opt.wrap = false
opt.ignorecase = true
opt.smartcase = true
opt.signcolumn = "yes"
opt.cursorline = true
opt.scrolloff = 8
opt.splitright = true
opt.splitbelow = true
opt.undofile = true
opt.updatetime = 250

-- ── A few intuitive keymaps ─────────────────────────────────────────────────
-- vim.keymap.set(mode, lhs, rhs, opts): "n" = normal mode; lhs = keys pressed;
-- rhs = what runs; opts is a Lua TABLE ({ ... }) — Lua's version of keyword args.
local map = vim.keymap.set
map("n", "<leader>w", "<cmd>write<cr>", { desc = "Save" })
map("n", "<leader>q", "<cmd>quit<cr>", { desc = "Quit" })
map("n", "<Esc>", "<cmd>nohlsearch<cr>", { desc = "Clear search highlight" })
map("n", "<C-h>", "<C-w>h"); map("n", "<C-j>", "<C-w>j")
map("n", "<C-k>", "<C-w>k"); map("n", "<C-l>", "<C-w>l")

-- ── Theme mapping: shared preset key -> (colorscheme, variant) ──────────────
-- require("theme") returns the string from lua/theme.lua (e.g. "gruvbox").
local active = require("theme")
-- A Lua TABLE used as a dictionary: string key -> a small config table. Tables
-- are Lua's only data structure (dicts, arrays and objects are all tables).
local THEMES = {
  nord                 = { scheme = "nord",       flavour = nil },
  catppuccin_latte     = { scheme = "catppuccin", flavour = "latte" },
  catppuccin_frappe    = { scheme = "catppuccin", flavour = "frappe" },
  catppuccin_macchiato = { scheme = "catppuccin", flavour = "macchiato" },
  catppuccin_mocha     = { scheme = "catppuccin", flavour = "mocha" },
  gruvbox              = { scheme = "gruvbox",    flavour = "dark" },
}
-- The `x or default` idiom: if THEMES[active] is nil (unknown name), Lua returns
-- the right-hand side instead — a compact "look up with a fallback".
local chosen = THEMES[active] or THEMES.catppuccin_mocha

-- ── Bootstrap lazy.nvim (plugin manager) ────────────────────────────────────
-- `..` is Lua's STRING CONCATENATION operator (not +). vim.fn.stdpath calls a
-- Vimscript function from Lua to get Neovim's data dir, portably.
local lazypath = vim.fn.stdpath("data") .. "/lazy/lazy.nvim"
-- (vim.uv or vim.loop): pick whichever name this nvim version exposes. fs_stat
-- returns nil if the path is missing, so `if not ...` means "not installed yet".
if not (vim.uv or vim.loop).fs_stat(lazypath) then
  vim.fn.system({
    "git", "clone", "--filter=blob:none",
    "https://github.com/folke/lazy.nvim.git", "--branch=stable", lazypath,
  })
end
-- `:prepend` is a METHOD CALL (colon). a:b(x) is sugar for a.b(a, x) — it passes
-- the object as a hidden `self`. This adds lazy.nvim to the runtime path.
vim.opt.rtp:prepend(lazypath)

-- ── Plugins: the matching colorschemes + a themed statusline ────────────────
-- Each { "author/repo", ... } is a TABLE describing one plugin — a declarative
-- "spec" lazy.nvim reads. `opts` tables are passed to each plugin's own setup.
require("lazy").setup({
  { "catppuccin/nvim", name = "catppuccin", lazy = false, priority = 1000,
    opts = { flavour = chosen.scheme == "catppuccin" and chosen.flavour or "mocha" } },
  { "shaunsingh/nord.nvim", lazy = false, priority = 1000 },
  { "ellisonleao/gruvbox.nvim", lazy = false, priority = 1000,
    opts = { contrast = "" } },
  { "nvim-tree/nvim-web-devicons", lazy = true },
  { "nvim-lualine/lualine.nvim",
    dependencies = { "nvim-tree/nvim-web-devicons" },
    opts = { options = { theme = "auto", globalstatus = true } } },
}, {
  ui = { border = "rounded" },
  change_detection = { notify = false },
})

-- ── Apply the colorscheme (lualine "auto" follows it) ───────────────────────
if chosen.scheme == "gruvbox" then
  vim.o.background = "dark"
end
-- pcall ("protected call") runs the function but CATCHES any error instead of
-- crashing the whole config — e.g. if a colorscheme plugin isn't installed yet
-- on first launch. It's Lua's lightweight try/except.
pcall(vim.cmd.colorscheme, chosen.scheme)
