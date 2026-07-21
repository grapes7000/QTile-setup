-- init.lua — managed by QTile-setup.
--
-- A lean, modern Neovim config whose colorscheme matches your desktop theme.
-- The active theme lives in lua/theme.lua (one line); `switch-theme` keeps it
-- in sync with qtile, kitty and starship.

-- ── Leader (set before plugins) ─────────────────────────────────────────────
vim.g.mapleader = " "
vim.g.maplocalleader = " "

-- ── Sensible options ────────────────────────────────────────────────────────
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
local map = vim.keymap.set
map("n", "<leader>w", "<cmd>write<cr>", { desc = "Save" })
map("n", "<leader>q", "<cmd>quit<cr>", { desc = "Quit" })
map("n", "<Esc>", "<cmd>nohlsearch<cr>", { desc = "Clear search highlight" })
map("n", "<C-h>", "<C-w>h"); map("n", "<C-j>", "<C-w>j")
map("n", "<C-k>", "<C-w>k"); map("n", "<C-l>", "<C-w>l")

-- ── Theme mapping: shared preset key -> (colorscheme, variant) ──────────────
local active = require("theme")
local THEMES = {
  nord                 = { scheme = "nord",       flavour = nil },
  catppuccin_latte     = { scheme = "catppuccin", flavour = "latte" },
  catppuccin_frappe    = { scheme = "catppuccin", flavour = "frappe" },
  catppuccin_macchiato = { scheme = "catppuccin", flavour = "macchiato" },
  catppuccin_mocha     = { scheme = "catppuccin", flavour = "mocha" },
  gruvbox              = { scheme = "gruvbox",    flavour = "dark" },
}
local chosen = THEMES[active] or THEMES.catppuccin_mocha

-- ── Bootstrap lazy.nvim (plugin manager) ────────────────────────────────────
local lazypath = vim.fn.stdpath("data") .. "/lazy/lazy.nvim"
if not (vim.uv or vim.loop).fs_stat(lazypath) then
  vim.fn.system({
    "git", "clone", "--filter=blob:none",
    "https://github.com/folke/lazy.nvim.git", "--branch=stable", lazypath,
  })
end
vim.opt.rtp:prepend(lazypath)

-- ── Plugins: the matching colorschemes + a themed statusline ────────────────
require("lazy").setup({
  { "catppuccin/nvim", name = "catppuccin", lazy = false, priority = 1000,
    opts = { flavour = chosen.flavour or "mocha" } },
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
pcall(vim.cmd.colorscheme, chosen.scheme)
