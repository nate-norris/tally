"""
Tkinter Console output for stdout. Can add text message to console and
customize tags to produce different colored fonts.

Created on 7 Oct 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""

import tkinter as tk
from tkinter import ttk as ttk
from tkinter import font as tkFont

from ._data_configuration_tags import _ConfigurationTagManager	

class TkStdOut:
	#########################################################################
	# widget to outputs of assessment logs			                        #
	# messages are simply appended and colored by tags						#
	# scroller constantly goes to end of logger except for when scrolling	#
	#########################################################################

	EMPTY_TEXT = 'It sure is quiet around here....'
	SCROLLER_WIDTH = 22
	def __init__(self, frame: tk.Frame, bg: str = 'gray1', 
		fg: str = 'AntiqueWhite1'): 
		"""Initialize StdOut widget

		:param frame: frame for widget to reside in
		:type frame: tk.Frame
		:param std_font: user defined font, defaults to 
			tkFont.Font(family='Helvetica',size=11)
		:type std_font: tkFont, optional
		:param bg: background color, defaults to 'gray1'
		:type bg: str, optional
		:param fg: foreground color, defaults to 'AntiqueWhite1'
		:type fg: str, optional
		"""
		# outer frame
		self._frame = tk.Frame(frame)
		fscroller = tk.Frame(self._frame, width=TkStdOut.SCROLLER_WIDTH)
		fscroller.pack(side=tk.RIGHT, fill=tk.Y, expand=False)
		fbody = tk.Frame(self._frame)
		fbody.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

		# text body setup
		std_font: tkFont = tkFont.Font(family='Helvetica',size=11)
		self._widget = tk.Text(fbody, relief='flat', \
			background=bg, foreground=fg, font=std_font)
		self._widget.pack(fill=tk.BOTH, expand=True)
		#readonly
		self._widget.bind(sequence="<Key>", func=lambda event: "break") 
		
		# scroller setup
		self._is_scrolling = False
		scroller = ttk.Scrollbar(fscroller, command=self._widget.yview)
		scroller.pack(fill=tk.Y, expand=True)
		scroller.configure(command=self._widget.yview)
		scroller.bind(sequence='<Button-1>', 
			func=lambda event, s=True: self._setScrolling(s))
		scroller.bind(sequence='<ButtonRelease-1>', 
			func=lambda event, s=False: self._setScrolling(s))
		self._widget['yscrollcommand'] = scroller.set


		# tags for font coloring
		self._tag_manager = _ConfigurationTagManager() # default tags
		for tag in self._tag_manager.getTags():
			self._configureTag(tag.name, tag.color)

		self.reset() # initialize empty text

	def _setScrolling(self, yesno: bool):
		""" limit auto scrolling while user is scrolling

		:param yesno: True if scrolling, False otherwise
		:type yesno: bool
		"""
		self._is_scrolling = yesno
	
	def reset(self):
		""" wipe the stdout text and show default message """
		self._logger_empty = True
		self._widget.delete('1.0', tk.END)
		self._widget.insert(tk.END, TkStdOut.EMPTY_TEXT)

	def appendMessage(self, message: str, tag: str ='INFO'):
		''' add a row of text to the end of the logger
		Args:
			message - (str)
		Kwargs:
			tag - (str) associates to text styling
				options include alert, clear, warn, default for coloring of
				red, green, yellow or white
		'''
		# wipe stdout text
		if self._logger_empty:
			self._logger_empty = False
			self._widget.delete('1.0', tk.END)

		self._widget.insert(tk.END, message+'\n', (tag, )) # place the text

		# scroll widget to end after insertion
		if not self._is_scrolling:
			self._widget.see(tk.END)

	def grid(self, **kwargs):
		self._frame.grid(**kwargs)

	def pack(self, **kwargs):
		self._frame.pack(**kwargs)

	def addNewTextTag(self, name: str, color: str):
		""" allow new text tags for widget colors

		:param name: name of the tag
		:type name: str
		:param color: color of the text when tag is applied
		:type color: str
		"""
		try:
			self._tag_manager.addTag(name, color)
			self._configureTag(name, color)
		except ValueError:
			pass # already added

	def _configureTag(self, name: str, color: str):
		""" setup tkinter text configuration for color coded output

		:param name: name of the tag
		:type name: str
		:param color: _description_
		:type color: str
		"""
		self._widget.tag_configure(name, foreground=color)