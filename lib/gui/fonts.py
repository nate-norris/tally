"""
Common fonts for the application. Expect a root before initializing. Uses a
singleton pattern to only retrieve generate fonts once as there is no need
to create another fon

Created on 26 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations

from tkinter import font as tkFont

from ._type_root import Root

class TkFonts:
	__slots__ = ("_fonts",)
	_instance: TkFonts = None # singleton instance

	def __new__(cls, root: Root) -> TkFonts:
		""" New instance of TkFonts.

		:param root: root of the window. Required to ensure root available.
		:type root: Root
		:raises TypeError: root is not tk.Tk or tk.Ttk
		:return: instance of TkFonts
		:rtype: TkFonts
		"""
		if not(isinstance(root, Root)):
			raise TypeError('Root must be ThemedTk or Tk')
		
		if cls._instance is None:
			cls._instance = super().__new__(cls)
			cls._instance._initialize()
		return cls._instance
	
	def _initialize(self):
		""" Initialize the fonts that are available """
		self._fonts = {
			"FONTXB": tkFont.Font(family='Helvetica', size=30, weight='bold'),
            "FONT14B": tkFont.Font(family='Helvetica', size=14, weight='bold'),
            "FONT14": tkFont.Font(family='Helvetica', size=14),
            "FONT13": tkFont.Font(family='Helvetica', size=13),
            "FONT12B": tkFont.Font(family='Helvetica', size=12, weight='bold'),
            "FONT12": tkFont.Font(family='Helvetica', size=12),
            "FONT11B": tkFont.Font(family='Helvetica', size=11, weight='bold'),
            "FONT11": tkFont.Font(family='Helvetica', size=11),
            "FONT10B": tkFont.Font(family='Helvetica', size=10, weight='bold'),
            "FONT10": tkFont.Font(family='Helvetica', size=10),
            "FONT8": tkFont.Font(family='Helvetica', size=8),
		}

	def get(self, name: str) -> tkFont:
		""" Get specific font from self.fonts by name.

		:param name: Name of tkFont aligned to self.fonts key
		:type name: str
		:raises KeyError: font name provided is not available.
		:return: tkFont object
		:rtype: tkFont
		"""
		if name not in self._fonts:
			raise KeyError(f"Font '{name} not found in TkFonts. Availalbe fonts: {list(self._fonts.keys())}")
		return self._fonts.get(name)