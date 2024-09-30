"""
Example usage of TkMenuBuilder

Created on 30 Sep 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
import tkinter as tk
from __init__ import setup_path; setup_path()
from tkinter_menu import MenuCascade, MenuCommand, TkMenuBuilder

if __name__ == "__main__":
	# Example usage:
	class MethodHandler:
		def __init__(self):
			pass

		def open_file(self, file_name):
			print(f"Opening file: {file_name}")

		def exit_program(self):
			print("Exiting program...")

		def pull_data(self):
			print("Pulling data...")

		def push_data(self):
			print("Pushing data...")

		def bang(self):
			print("Bang!")

		def pop_data(self, index=1):
			print(f"Pop Data: {index}")

	# Define your updated menu items
	mh = MethodHandler()
	menu_items = {
		"File": MenuCascade({
			"Open": MenuCommand(lambda: mh
				.open_file('The Fellowship of the Ring')),
			"Edit": MenuCommand(lambda: print("Editing...")),
			"Exit": MenuCommand(mh.exit_program)
		}, separator_indices=[2]),  # Separator after "Open"
		"Operations": MenuCascade({
			"Pull": MenuCommand(mh.pull_data),
			"Push": MenuCommand(mh.push_data),
			"Bang": MenuCommand(mh.bang),
			"Pop": MenuCascade({
				"Pop Data 1": MenuCommand(mh.pop_data),
				"Pop Data 2": MenuCommand(lambda: mh.pop_data(index=2)),
				"Pop Data 3": MenuCommand(lambda: mh.pop_data(index=3))
			})
		}, separator_indices=[2]),
		"Help": MenuCommand(lambda: print("Helping...")),
	}

	root = tk.Tk()
	menu = TkMenuBuilder(root, menu_items)
	# Attach the menu to the root window
	root.config(menu=menu)
	root.mainloop()