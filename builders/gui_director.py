"""
Director of builder pattern for main GUI. Calls builders to create their 
designated portions of the GUI.

Created on 7 Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations


#from file_access.current_file import CurrentFile #TODO move to gui package
#from widgets.tally_menu import TallyMenu
from builders.root_manager import RootManager

from typing import TYPE_CHECKING
if TYPE_CHECKING:
	from builders.builder_abstract import AbsFrameBuilder

class GuiDirector():
	###########################################################################
	# implements Builder pattern as Director								  #
	###########################################################################

	__slots__ = ('builders', 'window_mngr')

	def __init__(self, title: str, icon: function = None, menuCreate = None):
		""" initialize window and builders dict

		:param title: title of application
		:type title: str
		:param icon: tk photo image creation function to be called after
			root initialized., defaults to None
		:type icon: function, optional
		:param menuCreate: function to create menu with root as its
		argument, defaults to None
		:type menuCreate: _type_, optional
		"""
		self.builders = dict()
		self.window_mngr = RootManager(self.closeWindow, 
			title=title, is_resizeable=True, iconCreate=icon, menuCreate=menuCreate)

	def buildFrame(self, builder: AbsFrameBuilder, name: str):
		""" call methods for builder pattern on passed builder object

		:param builder: builder to create gui
		:type builder: AbsFrameBuilder
		:param name: name assigned to builder for later access.
		:type name: str
		"""
		window = self.window_mngr.details
		builder.frameSetup(window.root, window.geo.height, window.geo.width, \
			window.row_weights, window.col_weights)
		builder.addFrame(name) #create frame in root
		builder.frameWidgets() #add widgets
		builder.frameLayout() # widget layout management

		# add builder to dict reference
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