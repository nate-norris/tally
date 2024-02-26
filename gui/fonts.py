"""
Common fonts for the application. Expect a root before initializing

Created on 26 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations

from ttkthemes import ThemedTk
from tkinter import Tk as tkRoot
from tkinter import font as tkFont

class GuiFonts:
	def __init__(self, root: tkRoot | ThemedTk):
		if not(isinstance(root, tkRoot) or isinstance(root, ThemedTk)):
			raise TypeError('Root must be tk.Tk or ttkthemed ThemedTk')
		
		self._root = root #fonts cannot be created without tkinter root
		self.FONTXB = tkFont.Font(family='Helvetica',size=30, weight='bold')
		self.FONT14B = tkFont.Font(family='Helvetica',size=14, weight='bold')
		self.FONT14 = tkFont.Font(family='Helvetica',size=14)
		self.FONT13 = tkFont.Font(family='Helvetica',size=13)
		self.FONT12B = tkFont.Font(family='Helvetica',size=12,weight='bold')
		self.FONT12 = tkFont.Font(family='Helvetica',size=12)
		self.FONT11B = tkFont.Font(family='Helvetica',size=11, weight='bold')
		self.FONT11 = tkFont.Font(family='Helvetica',size=11)
		self.FONT10B = tkFont.Font(family='Helvetica',size=10,weight='bold')
		self.FONT10 = tkFont.Font(family='Helvetica',size=10)
		self.FONT8 = tkFont.Font(family='Helvetica',size=8)