"""
Utility class for creating a tkinter Menu.

Created on 23 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
import tkinter as tk

try:
	from gui.root import Root
except ModuleNotFoundError:
	from root import Root

class TkMenuBuilder(tk.Menu):
	def __init__(self, root: Root, menu_items: dict):
		""" initialize and call create menu

		:param root: root of window
		:type root: Root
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