vim.g.mapleader = " "
vim.o.relativenumber = true
vim.o.number = true
vim.o.wrap = false
vim.o.tabstop = 4
vim.o.showmode = false
vim.o.swapfile = false
vim.o.winborder = "rounded"
						
vim.pack.add({
		{src = 'https://github.com/projekt0n/github-nvim-theme.git'},
		{src = 'https://github.com/mason-org/mason.nvim.git' },
		{src = 'https://github.com/nvim-lua/plenary.nvim.git'},
  {
    src = 'https://github.com/nvim-telescope/telescope.nvim.git',
  },
  {
    src = 'https://github.com/nvim-telescope/telescope-fzf-native.nvim.git',
  },
  {
    src = 'https://github.com/nvim-treesitter/nvim-treesitter',
  },
  { src = "https://github.com/neovim/nvim-lspconfig" },
  { src = "https://github.com/nvim-telescope/telescope-ui-select.nvim" },

})
require("plugins.telescope")
require("plugins.treesitter")

require("mason").setup()

vim.lsp.enable({"pyright", "lua_ls"})
vim.cmd('colorscheme github_dark_default')
vim.api.nvim_set_hl(0, "Normal", { bg = "#181818" })
vim.api.nvim_set_hl(0, "NormalNC", { bg = "#181818" })

vim.cmd("hi StatusLine guibg=NONE guifg=#ffffff")

vim.api.nvim_create_autocmd('LspAttach', {
	group = vim.api.nvim_create_augroup('my.lsp', {}),
	callback = function(args)
		local client = assert(vim.lsp.get_client_by_id(args.data.client_id))
	end,
})
vim.schedule(function()
  vim.o.clipboard = 'unnamedplus'
end)

vim.o.breakindent = true
vim.o.undofile = true

-- Case-insensitive searching UNLESS \C or one or more capital letters in the search term
vim.o.ignorecase = true
vim.o.smartcase = true

-- Keep git status line on column on by default
vim.o.signcolumn = 'yes'

-- Decrease update time
vim.o.updatetime = 50

-- Decrease mapped sequence wait time
vim.o.timeoutlen = 300



-- Minimal number of screen lines to keep above and below the cursor.
vim.o.scrolloff = 10
-- Highlight when yanking (copying) text
--  Try it with `yap` in normal mode
--  See `:help vim.hl.on_yank()`
vim.api.nvim_create_autocmd('TextYankPost', {
  desc = 'Highlight when yanking (copying) text',
  group = vim.api.nvim_create_augroup('highlight-yank', { clear = true }),
  callback = function()
    vim.hl.on_yank()
  end,
})

vim.keymap.set('n', '<Esc>', '<cmd>nohlsearch<CR>')
vim.keymap.set('n', '<leader>pv', '<cmd>Ex<CR>')

