"""
GUI root management of grid/outer sizes.

Created on 22 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations

from lib.gui import Geo, WindowDetails

from typing import TYPE_CHECKING
if TYPE_CHECKING:
	from lib.gui import Root, Weights

class RootManager:
	__slots__ = ('_root', '_details')

	DEFAULT_MAX_WIDTH: int = 1500 #width in pixels

	def __init__(self, root: Root, closeRoot: function, weights: Weights, 
		title: str = '', is_resizeable: bool = False, 
		iconCreate: function = None, menuCreate: function = None):
		""" create title/icon/menu as well as grid weightings for root

		:param root: root of the application
		:type root: Root
		:param closeRoot: function to call when root is closed. Will be bound
		to various exits
		:type closeRoot: function
		:param weights: row and column weights for window
		:type weights: Weights
		:param title: name of the app, defaults to ''
		:type title: str, optional
		:param is_resizeable: make screen resizeable?, defaults to False
		:type is_resizeable: bool, optional
		:param iconCreate: function to create icon for root, defaults to None
		:type iconCreate: function, optional
		:param menuCreate:function to create menu for root, defaults to None
		:type menuCreate: function, optional
		"""
		self._root = root
		self._root.title(title) #set title

		# row and column weights that builders will occupy
		# 	must add to 100 percent
		try:
			if not weights.isValid():
				raise ValueError('Error: row/column weightings.')
			RootManager.gridConfigureRoot(self._root, 
				weights.row, weights.column)
		except ValueError:
			closeRoot()

		# bind all app closing actions
		self._root.protocol("WM_DELETE_WINDOW", closeRoot)
		self._root.bind(sequence='<Control-c>', \
			func=lambda event: closeRoot())
		self._root.bind(sequence='<Escape>', \
			func=lambda event: closeRoot())
		
		# initiate root size
		geo = self._rootGeometry() # Geo.width, Geo.height
		# lock in or all expansion of root size after intial
		# 	geometery is set.
		self._root.resizable(is_resizeable, is_resizeable)

		# set the icon if available
		if iconCreate:
			self._root.iconphoto(True, iconCreate())

		# create menu if available
		#	expects a tkinter Menu
		if menuCreate is not None:
			menu = menuCreate(self._root)
			self._root.config(menu=menu)

		# caller details
		self._details = WindowDetails(self._root, geo, weights)

	@property
	def details(self) -> WindowDetails:
		""" retrieve any and all details on RootManager

		:return: return typing.NamedTuple of all details for root manager
		including root, geo (width, height), row_weights, col_weights
		:rtype: WindowDetails
		"""
		return self._details
	
	@staticmethod
	def gridConfigureRoot(root: Root, rows: tuple, cols: tuple):
		""" helper function to setup grid configure for inner root row/columns.
		Can be used for any root.

		:param root: root of window
		:type root: ThemedTk
		:param rows: all row weightings
		:type rows: tuple
		:param cols: all column weightings
		:type cols: tuple
		"""
		for i, v in enumerate(rows):
			root.grid_rowconfigure(i, weight=v, pad=0, uniform='row')
		for i, v in enumerate(cols):
			root.grid_columnconfigure(i, weight=v, pad=0, uniform='row')

	def _rootGeometry(self) -> Geo:
		""" set window size geometry based off user screen

		:return: width and height of screen
		:rtype: Geo
		"""
		padx = 100
		# override width if too large
		width = self._root.winfo_screenwidth() - padx
		if width > RootManager.DEFAULT_MAX_WIDTH:
			width = RootManager.DEFAULT_MAX_WIDTH

		green, dash, pady = 14, 71, 80
		height = self._root.winfo_screenheight() - green \
			- dash - pady
		plus_x, plus_y = int(padx/2), int(pady/2)+green

		#set new dimensions
		geo_string = "{}x{}+{}+{}".format(width, height, plus_x, plus_y)
		self._root.geometry(geo_string)
		
		return Geo(width, height)
	
	def destroyRoot(self):
		""" destory looping root
		"""
		self._root.destroy()