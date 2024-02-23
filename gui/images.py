"""
GUI image functionality.

Created on 16 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""

from tkinter import PhotoImage as TkPhoto

def iconPhoto() -> TkPhoto:
	""" Standard icon for application. To properly generate must be called
	after 'root' is instantiated.

	:return: tkinter PhotoImage of application icon
	:rtype: TkPhoto
	"""
	return TkPhoto(file='icon.png')