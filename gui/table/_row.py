"""
Store needed information for each table row. This will assist in background
updates, frame unpacking, widget binding, as well as any other attributes the
caller needs to track for each row.
Use of addAttribute will add any additional needed attributes to the dataclass.

Created on 26 Mar 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any

import tkinter as tk
from _types import Widgets # tuple of either tk or ttk widgets

@dataclass
class _DynamicRow:
	""" References for widgets inside of a table row. """
	frame: tk.Frame
	bg: str # background color
	widgets: Widgets # default widgets in row
	bindings: function # bindings to widgets

	def addAttribute(self, name: str, value: Any):
		""" Dynamically add additional attributes to the row object for table
		tracking purposes.
		TODO test this

		:param name: name of the attribute
		:type name: str
		:param value: value to be assigned to the attribute
		:type value: Any
		"""
		setattr(self, name, value)