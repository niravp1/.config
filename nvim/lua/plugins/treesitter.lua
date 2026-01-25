require "nvim-treesitter.config".setup({
		ensure_installed = {"c", "lua", "vim", "vimdoc",
		"css", "html", "python", "typescript", "javascript"}
})
vim.api.nvim_create_autocmd('FileType', {
  pattern = { 'python', 'typescript', 'javascript', 'html', 'css' },
  callback = function() vim.treesitter.start() end,
})
