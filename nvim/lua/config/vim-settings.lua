vim.g.mapleader = " "
vim.o.relativenumber = true
vim.o.number = true
vim.o.wrap = false
vim.o.tabstop = 4
vim.o.showmode = false
vim.o.swapfile = false
vim.o.winborder = "rounded"
vim.o.breakindent = true
vim.o.undofile = true
vim.o.ignorecase = true
vim.o.smartcase = true
vim.o.signcolumn = 'yes'
vim.o.updatetime = 50
vim.o.timeoutlen = 300
vim.opt.incsearch = true
vim.o.scrolloff = 10

vim.cmd('colorscheme github_dark_default')
vim.api.nvim_set_hl(0, "Normal", { bg = "#181818" })
vim.api.nvim_set_hl(0, "NormalNC", { bg = "#181818" })

vim.cmd("hi StatusLine guibg=NONE guifg=#ffffff")

vim.diagnostic.config({
	virtual_text = true,
	signs = true,
	underline = true,
	update_in_insert = false,
	severity_sort = true,
})

vim.api.nvim_create_autocmd('TextYankPost', {
	desc = 'Highlight when yanking (copying) text',
	group = vim.api.nvim_create_augroup('highlight-yank', { clear = true }),
	callback = function()
		vim.hl.on_yank()
	end,
})

