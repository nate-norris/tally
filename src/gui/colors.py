"""
Common color themes and color structures for the application.

Created on 26 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from enum import StrEnum

class GuiColors(StrEnum):
	########################################################################
	# commonly used GUI colors							 				   #
	# official tcl colors: https://www.tcl.tk/man/tcl/TkCmd/colors.html	   #
	########################################################################
	AMBER: str = 'goldenrod1'
	ORANGE: str = 'orange'
	WHITE: str = 'AntiqueWhite1'
	BLACK: str = 'gray1'

	GREY: str = 'gray45'
	DARK_GREY: str = 'gray22'
	GREY_BLUE: str = 'LightSteelBlue3'
	
	RED: str = 'red2'
	MATRIX_GREEN: str = 'green4'