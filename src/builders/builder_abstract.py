"""
Abstract builder for concrete builders to inherit from.
Forces implementation of methods that will be used for director
guiding GUI building.
GuiDirector controls build calling.
GuiLogic controls cross builder functions.

Created on 7 Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from abc import ABC, abstractmethod
import tkinter as tk

from lib.gui import GuiFonts

# imports only for type hinting
from typing import TYPE_CHECKING
if TYPE_CHECKING:
	from lib.gui import Root, Geo, FrameGrid
	from builders.gui_logic import GuiLogic

class AbsFrameBuilder(ABC):
	__slots__ = ('root', 'fonts', 'BG', 'FG', 'logic', 'geo', 'frame')

	def __init__(self, root: Root, geo: Geo, background_color: str, 
		foreground_color: str, logic: GuiLogic):
		""" Create standard variable references

		:param root: window root
		:type root: Root
		:param geo: width and height geometry for builder
		:type geo: Geo
		:param background_color: background color
		:type background_color: str
		:param foreground_color: foreground color
		:type foreground_color: str
		:param logic: cross builder logic
		:type logic: GuiLogic
		"""
		self.root = root
		self.fonts = GuiFonts(self.root)
		self.BG = background_color
		self.FG = foreground_color
		self.logic = logic # cross builder functional reference
		self.geo = geo # width and height
		self.frame = None # initiated in frameInit

	def frameInit(self, name: str, frame_grid: FrameGrid):
		"""Creates the parent frame for all child widgets under the builder.

		:param name: frame name for reference
		:type name: str
		:param frame_grid: row, column and span for this builder
		:type frame_grid: FrameGrid
		"""
		# bind frame to root
		frame = tk.Frame(self.root, name=name)
		frame.configure(bg=self.BG)
		#frame.pack(fill=tk.BOTH, expand=True, padx=0)
		frame.grid(row=frame_grid.row, rowspan=frame_grid.row_span, 
			 column=frame_grid.column, columnspan=frame_grid.column_span, 
			 sticky=tk.NSEW, pady=0, padx=0, ipady=0, ipadx=0)  # grid layout
		frame.grid_propagate(False)
		self.frame = frame

	@abstractmethod
	def frameGridLayout(self):
		"""ABSTRACT METHOD
		Create grid layout for primary frame.
		"""
		pass

	@abstractmethod
	def frameLogic(self):
		"""ABSTRACT METHOD
		Create any additional class parameters, traced vars, method calls
		"""
		pass

	@abstractmethod
	def frameWidgets(self):
		"""ABSTRACT METHOD
		Widgets initialized in parent frame.
		"""
		pass

	@abstractmethod
	def cleanup(self):
		"""ABSTRACT METHOD
		implement if any memory or file deletion, etc is needed upon program
		exit
		"""
		pass