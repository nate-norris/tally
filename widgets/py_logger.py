import tkinter as tk
from tkinter import ttk as ttk

from builders.gui_customization import GuiColors

class PyLogger(object):
	#############################################################################
	# widget to outputs of assessment logs			                            #
	# messages are simply appended and colored by tags							#
	# scroller constantly goes to end of logger except for when scrolling		#
	#############################################################################

	EMPTY_TEXT = 'It sure is quiet around here....'
	SCROLLER_WIDTH = 22

	def __init__(self, frame, fonts):
		self._frame = tk.Frame(frame)
		self._frame.pack(fill=tk.BOTH, expand=True)
		fscroller = tk.Frame(self._frame, width=PyLogger.SCROLLER_WIDTH)
		fscroller.pack(side=tk.RIGHT, fill=tk.Y, expand=False)
		fbody = tk.Frame(self._frame)
		fbody.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

		self.is_scrolling = False

		self._widget = tk.Text(fbody, relief='flat', \
			background=GuiColors.BLACK, fg=GuiColors.WHITE, font=fonts.FONT11)
		self._widget.pack(fill=tk.BOTH, expand=True)
		self._widget.bind(sequence="<Key>", func=lambda event: "break") #readonly

		scroller = ttk.Scrollbar(fscroller, command=self._widget.yview)
		scroller.pack(fill=tk.Y, expand=True)
		scroller.configure(command=self._widget.yview)
		scroller.bind(sequence='<Button-1>', func=lambda event, s=True: self._setScrolling(s))
		scroller.bind(sequence='<ButtonRelease-1>', func=lambda event, s=False: self._setScrolling(s))

		self._widget['yscrollcommand'] = scroller.set

		self.reset()

		# tags for font coloring
		self._widget.tag_configure('alert', foreground=GuiColors.RED)
		self._widget.tag_configure('clear', foreground=GuiColors.MATRIX_GREEN)
		self._widget.tag_configure('warn', foreground=GuiColors.AMBER)
		self._widget.tag_configure('default', foreground=GuiColors.WHITE)
		self._widget.tag_configure('cal', foreground=GuiColors.ORANGE)

	def _setScrolling(self, yesno):
		self.is_scrolling = yesno
	
	def reset(self):
		self._logger_empty = True
		self._widget.delete('1.0', tk.END)
		self._widget.insert(tk.END, PyLogger.EMPTY_TEXT)

	def appendMessage(self, message, tag='default'):
		''' add a row of text to the end of the logger
		Args:
			message - (str)
		Kwargs:
			tag - (str) associates to text styling
				options include alert, clear, warn, default for coloring of
				red, green, yellow or white
		'''
		if self._logger_empty:
			self._logger_empty = False
			self._widget.delete('1.0', tk.END)

		self._widget.insert(tk.END, message+'\n', (tag, ))
		if not self.is_scrolling:
			self._widget.see(tk.END)

	def grid(self, **kwargs):
		self._frame.grid(**kwargs)

	def pack(self, **kwargs):
		self._frame.pack(**kwargs)