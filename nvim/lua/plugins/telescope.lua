local telescope = require("telescope")
telescope.setup({
	defaults = {
		color_devicons = true },
	extensions = {
		fzf = {
			fuzzy = false,
			override_generic_sorter = true,
			override_file_sorter = true,
			case_mode = "smart_case",
		},
		["ui-select"] = {
			require("telescope.themes").get_dropdown({}),
		},
	},
})
-- must be installed
telescope.load_extension('fzf')
telescope.load_extension('ui-select')

local builtin = require('telescope.builtin')
vim.keymap.set("n", "<leader>ft", function()
	builtin.find_files({
		find_command = {
			"rg",
			"--files",
			"--no-ignore",
			"--glob", "*.txt",
		},
	})
end, { desc = "Find .txt (include ignored)" })
vim.keymap.set('n', '<leader>fd', builtin.find_files, { desc = 'Telescope find files' })
vim.keymap.set('n', '<leader>fa', function()
	builtin.find_files({
		cwd = vim.fn.expand('~'),
		prompt_title = 'Find files across home',
		find_command = { 'rg', '--files', '--hidden', '--no-ignore', '--glob', '!.git' },
	})
end, { desc = 'Find all home files (including hidden and ignored)' })
vim.keymap.set('n', '<leader>fg', builtin.live_grep, { desc = 'Telescope live grep' })
vim.keymap.set('n', '<leader>fb', builtin.buffers, { desc = 'Telescope buffers' })
vim.keymap.set('n', '<leader>fh', builtin.help_tags, { desc = 'Telescope help tags' })
