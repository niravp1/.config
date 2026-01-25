vim.pack.add({
	{ src = 'https://github.com/projekt0n/github-nvim-theme.git' },
	{ src = 'https://github.com/mason-org/mason.nvim.git' },
	{ src = 'https://github.com/nvim-lua/plenary.nvim.git' },
	{ src = 'https://github.com/nvim-telescope/telescope.nvim.git' },
	{ src = 'https://github.com/nvim-telescope/telescope-fzf-native.nvim.git' },
	{ src = 'https://github.com/nvim-treesitter/nvim-treesitter' },
	{ src = "https://github.com/neovim/nvim-lspconfig" },
	{ src = "https://github.com/nvim-telescope/telescope-ui-select.nvim" },

})
require("mason").setup()
require("config.keymap")
require("config.vim-settings")
require("plugins.telescope")
require("plugins.treesitter")

vim.lsp.enable({ "pyright", "lua_ls" })


local lsp_group = vim.api.nvim_create_augroup("my.lsp", { clear = true })

vim.api.nvim_create_autocmd("LspAttach", {
  group = lsp_group,
  callback = function(args)
    local buf = args.buf
    local client = vim.lsp.get_client_by_id(args.data.client_id)
    if not client then
      return
    end

    local opts = { buffer = buf, silent = true }

    -- navigation
    vim.keymap.set("n", "gd", vim.lsp.buf.definition, opts)
    vim.keymap.set("n", "K", vim.lsp.buf.hover, opts)
    vim.keymap.set("n", "gD", vim.lsp.buf.declaration, opts)

    -- workspace / symbols
    vim.keymap.set("n", "<leader>vws", vim.lsp.buf.workspace_symbol, opts)

    -- diagnostics
    vim.keymap.set("n", "<leader>vd", vim.diagnostic.open_float, opts)
    vim.keymap.set("n", "[d", vim.diagnostic.goto_prev, opts)
    vim.keymap.set("n", "]d", vim.diagnostic.goto_next, opts)

    -- code actions
    vim.keymap.set("n", "<leader>vca", vim.lsp.buf.code_action, opts)
    vim.keymap.set("n", "<leader>vrr", vim.lsp.buf.references, opts)
    vim.keymap.set("n", "<leader>vrn", vim.lsp.buf.rename, opts)

    -- insert-mode help
    vim.keymap.set("i", "<C-h>", vim.lsp.buf.signature_help, opts)

    -- OPTIONAL: only set formatting key if client supports it
    if client.server_capabilities.documentFormattingProvider then
      vim.keymap.set("n", "<leader>lf", function()
        vim.lsp.buf.format({ bufnr = buf })
      end, opts)
    end
  end,
})
vim.schedule(function()
	vim.o.clipboard = 'unnamedplus'
end)

vim.api.nvim_create_autocmd('TextYankPost', {
	desc = 'Highlight when yanking (copying) text',
	group = vim.api.nvim_create_augroup('highlight-yank', { clear = true }),
	callback = function()
		vim.hl.on_yank()
	end,
})

