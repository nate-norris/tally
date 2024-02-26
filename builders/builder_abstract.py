"""
Abstract builder for concrete builders to inherit from.
Forces implementation of methods that will be used for director
guiding GUI building.

Created on 7 Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""

from __future__ import annotations
import abc
from tkinter import ttk as ttk
import tkinter as tk

from gui import GuiFonts

# imports only for type hinting
from typing import TYPE_CHECKING
if TYPE_CHECKING:
	Weightings = list[int]
	FrameDimensions = tuple[int, int]
	from gui_logic import GuiLogic
	from ttkthemes import ThemedTk


class AbsFrameBuilder(object):
	###########################################################################
	# Abstract class to implement builder pattern. Builds separate portions   #
	#   of tkinter widgets. Each class inheriting these class methods         #
	#   controls their own implementation.                                    #
	# GuiDirector controls flow of build.                                     #
	# GuiLogic contains cross builder functionality                           #
	#                                                                         #
	# NOTE: builders contain their own tk vars in order to hide               #
	#   implementation since GuiLogic would quickly contain extensive         #
	#   functionality if included here.                                       #
	###########################################################################
	__metaclass__ = abc.ABCMeta

	@abc.abstractmethod
	def frameSetup(self, root: ThemedTk, screen_height: int, screen_width: int,
		row_weightings: Weightings, col_weightings: Weightings):
		"""ABSTRACT METHOD
		initialize abstract frame class.

		:param ThemedTk root: place new gui objects under root
		:param int screen_height: height of gui screen
		:param int screen_width: width of gui screen
		:param row_weightings: percentage of row space
		:type row_weightings: list[int]
		:param col_weightings: percentage of column space
		:type col_weightings: list[int]
		"""
		pass

	@abc.abstractmethod
	def addFrame(self, name: str):
		"""ABSTRACT METHOD
		creates the parent frame for all child widgets under the builder
		implement to add customized options to parent frame

		:param str name: frame name for reference
		"""
		pass

	@abc.abstractmethod
	def frameWidgets(self):
		"""ABSTRACT METHOD
		widgets initialized outside of frame layout
		"""
		pass

	@abc.abstractmethod
	def frameLayout(self):
		"""ABSTRACT METHOD
		additional placement of widgets
		"""
		pass

	@abc.abstractmethod
	def frameLogic(self, logic: GuiLogic):
		"""ABSTRACT METHOD
		create reference to cross builder logic
		create any additional class parameters, traced vars, method calls

		:param GuiLogic logic: mediator between builders
		"""
		pass

	@abc.abstractmethod
	def cleanup(self):
		"""ABSTRACT METHOD
		implement if any memory or file deletion, etc is needed upon program
		exit
		"""
		pass