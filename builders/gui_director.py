"""
Director of builder pattern for main GUI. Calls builders to create their 
designated portions of the GUI.
Composed of a RootManager and GuiLogic

Created on 7 Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations

from builders.root_manager import RootManager
from builders.gui_logic import GuiLogic
from gui import Weights, Geo

from typing import TYPE_CHECKING
if TYPE_CHECKING:
	from builders import FrameGrid
	from abc import ABCMeta
	from gui import Root

class GuiDirector():
	###########################################################################
	# implements Builder pattern as Director								  #
	###########################################################################

	__slots__ = ('builders', 'window_mngr', 'logic')

	def __init__(self, root: Root, title: str, icon: function = None, 
		menuCreate: function = None, 
		weights: Weights = Weights((100,),(100,))):
		""" initialize window and builders dict

		:param root: root of the application
		:type root: Root
		:param title: title of application
		:type title: str
		:param icon: tk photo image creation function to be called after
			root initialized., defaults to None
		:type icon: function, optional
		:param menuCreate: function to create menu with root as its
		argument, defaults to None
		:type menuCreate: function, optional
		:param weights: row and column weights for entire application, 
		defaults where weights.row/column is (100,) for single row and column
		:type weights: Weights, optional

		"""
		self.builders = dict() # name of builder to the builder object
		self.window_mngr = RootManager(root, self.closeWindow, weights, 
			title=title, is_resizeable=True, iconCreate=icon, 
			menuCreate=menuCreate)
		self.logic = GuiLogic(root, self.builders)

	def buildFrame(self, Builder: ABCMeta, name: str, 
		frame_grid: FrameGrid, bg='white', fg='black'):
		"""call methods for builder pattern on passed builder object

		:param Builder: uninstantiated builder to create gui portion
		:type Builder: ABCMeta
		:param name: name assigned to builder for later access.
		:type name: str
		:param frame_grid: info for specific frame layout applied to builder
		:type frame_grid: FrameGrid
		:param bg: background color for GUI, defaults to white
		:type bg: str, optional
		:param fg: foreground color for GUI, defaults to black
		:type fg: str, optional
		"""
		# get dimension for this builder
		window = self.window_mngr.details
		builder_geo = GuiDirector.getFrameGeo(window.geo, window.weights, 
			frame_grid)
		
		# builder pattern for frame
		builder = Builder(window.root, bg, fg, self.logic)
		builder.frameSetup(builder_geo)
		builder.addFrame(name) #create frame in root
		builder.frameWidgets() #add widgets
		builder.frameLayout() # widget layout management

		# add builder to dict reference also contained in logic
		self.builders[name] = builder

	def loop(self):
		""" window thread loop
		"""
		self.window_mngr.details.root.mainloop()

	def closeWindow(self):
		""" Cleanup any residual tasks in builders and close the window.
		"""
		from sys import exit

		for _, builder in self.builders.items():
			builder.cleanup()

		self.window_mngr.destroyRoot()
		exit(0)

	@staticmethod
	def getFrameGeo(outer_geo: Geo, outer_weights: Weights, 
		frame_grid: FrameGrid) -> Geo:
		""" Helper method to get geometry for a smaller geo portion of the rows
		and columns of the other window.

		:param outer_geo: width and height of screen
		:type outer_geo: Geo
		:param outer_weights: all weights for rows/cols
		:type outer_weights: Weights
		:param frame_grid: row, column, rowspan, and colspan of this frame
		:type frame_grid: FrameGrid
		:return: width and height Geo adjusted by weightings and total screen
		size. 
		:rtype: Geo
		"""
		# which indexes in weightings used for this builder
		row_indexes = [x for x in range(frame_grid.row, frame_grid.row_span)]
		column_indexes = [x for x in range(frame_grid.column, 
			frame_grid.column_span)]
		# sum of weightings by row/column
		row_sum = sum([x for i, x in enumerate(outer_weights.row) 
			if i in row_indexes])
		col_sum = sum([x for i, x in enumerate(outer_weights.column) 
			if i in column_indexes])

		# width and height based off weightings percent of total width/height
		return Geo(int(col_sum*outer_geo.width/100), 
			 int(row_sum*outer_geo.height/100))