"""
Created on 7 Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""

""" shared object structure within package
"""
from typing import NamedTuple
from tkinter import Tk as tkRoot
from ttkthemes import ThemedTk

class Geo(NamedTuple):
	width: int
	height: int

class WindowDetails(NamedTuple):
	root: ThemedTk | tkRoot
	geo: Geo
	row_weights: tuple
	col_weights: tuple
	   
class FrameGrid(NamedTuple):
	row: int = 0
	column: int = 0
	row_span: int = 1
	column_span: int = 1

class Weightings(NamedTuple):
	row: tuple
	column: tuple

""" classes needed for package export
"""
from .gui_director import GuiDirector
from .builder_main import MainBuilder