"""
Utility class for creating a tkinter Menu.

Created on 23 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
import tkinter as tk

from typing import TYPE_CHECKING
if TYPE_CHECKING:
	from tkinter import Tk as tkRoot
	from ttkthemes import ThemedTk

class TkMenuBuilder(tk.Menu):
	def __init__(self, root: tkRoot | ThemedTk, menu_items: dict):
		""" initialize and call create menu

		:param root: root of window
		:type root: tkRoot | ThemedTk
		:param menu_items: dictionary of labels to MenuCommand or MenuCascade
		:type menu_items: dict
		:raises ValueError: incorrect dictionary structure supplied
		"""
		super().__init__(root)
		try:
			self._createMenu(self, menu_items)
		except Exception:
			raise ValueError('Incorrect menu item structure')
	
	def _createMenu(self, parent: tk.Menu, menu_items: dict, 
		sep_indexes: list =[]):
		""" Create all labels, commands, separators, and cascade items in the
		menu. This function is recursively called for all embedded cascade
		menus.

		:param parent: menu to add commands/labels to
		:type parent: tk.Menu
		:param menu_items: key: label string, value: MenuCommand or MenuCascade
		:type menu_items: dict
		:param sep_indexes: indexes for adding a separator, defaults to []
		:type sep_indexes: list, optional
		:raises ValueError: values added to dict other than MenuCommand or
		MenuCascade.
		"""
	
		for index, (menu_label, menu_item) in enumerate(menu_items.items()):
			if index in sep_indexes:
				parent.add_separator()

			if isinstance(menu_item, MenuCommand):
				parent.add_command(label=menu_label, 
					command=TkMenuBuilder.makeCommand(menu_item.command))
			elif isinstance(menu_item, MenuCascade):
				cascade = tk.Menu(parent, tearoff=False)
				parent.add_cascade(label=menu_label, menu=cascade)
				self._createMenu(cascade, menu_item.items, 
					 sep_indexes=menu_item.separators)
			else:
				raise ValueError # not MenuCommand or MenuCascade

	@staticmethod
	def makeCommand(command: function) -> function:
		""" Utility function for assigning command args/kwargs to menu.

		:param command: the function to bind to the menu
		:type command: function
		:return: function structured for binding
		:rtype: function
		"""
		return lambda *args, **kwargs: command(*args, **kwargs)

class MenuCommand:
	def __init__(self, command: function):
		""" function command only to be tied to label

		:param command: _description_
		:type command: function
		"""
		self.command = command

class MenuCascade:
	def __init__(self, items: dict, separator_indices: list =[]):
		""" Cascade menu to be tied root or submenu.

		:param items: key: label string, value: MenuCommand or MenuCascade
		:type items: dict
		:param separator_indices: indexes for adding a separator, 
		defaults to []
		:type separator_indices: list, optional
		"""
		self.items = items
		self.separators = separator_indices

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