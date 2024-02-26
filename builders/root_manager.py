"""
GUI root management of grid/outer sizes.

Created on 22 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations

from ttkthemes import ThemedTk

from builders import Geo, WindowDetails # common typing.NamedTuples

from typing import TYPE_CHECKING
if TYPE_CHECKING:
	from tkinter import Tk as tkRoot

class RootManager():

	__slots__ = ('_root', '_details')

	def __init__(self, closeRoot: function, title: str = '', 
		rw: tuple = (100,), cw: tuple = (100,), is_resizeable: bool = False, 
		iconCreate: function = None, menuCreate = None):

		self._root = ThemedTk(theme='breeze') #arc
		self._root.title(title) #set title

		# row and column weights that builders will occupy
		# 	must add to 100 percent
		try:
			RootManager.gridConfigureRoot(self._root, rw, cw)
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
		self._details = WindowDetails(self._root, geo, rw, cw)

	@property
	def details(self) -> WindowDetails:
		""" retrieve any and all details on RootManager

		:return: return typing.NamedTuple of all details for root manager
		including root, geo (width, height), row_weights, col_weights
		:rtype: WindowDetails
		"""
		return self._details

	@staticmethod
	def isValidWeightings(rows: tuple, cols: tuple) -> bool:
		""" verify proper row/col weightings supplied.

		:param rows: row weightings
		:type rows: tuple
		:param cols: column weightings
		:type cols: tuple
		:return: True if weightings sum to 100, False otherwise.
		:rtype: bool
		"""
		return sum(rows) == 100 and sum(cols) == 100
	
	@staticmethod
	def gridConfigureRoot(root: ThemedTk | tkRoot, rows: tuple, cols: tuple):
		""" helper function to setup grid configure for inner root row/columns.
		Can be used for any root.

		:param root: root of window
		:type root: ThemedTk or tkRoot
		:param rows: all row weightings
		:type rows: tuple
		:param cols: all column weightings
		:type cols: tuple
		:raises ValueError: the weightings were invalid
		"""

		if not RootManager.isValidWeightings(rows, cols):
			raise ValueError(
				'Row and column weightings must total 100 percent.'
			)
		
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
		width = self._root.winfo_screenwidth() - padx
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