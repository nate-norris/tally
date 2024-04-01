"""
Abstract base class for creating a resizeable table.

Created on  Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional, Tuple, Any
from functools import wraps

import tkinter as tk
from tkinter import ttk as ttk

try:
	from gui.table.settings import TableSettings
	from gui.table._table_rows import _TableRows, RowKey
	from gui.table._row import _DynamicRow
	from gui.table.events import EventBinding
	from gui.table.widgets import Widgets, AnyWidget
	from gui.table.bindings import Bindings
except Exception:
	from settings import TableSettings
	from _table_rows import _TableRows, RowKey
	from _row import _DynamicRow
	from events import EventBinding
	from widgets import Widgets, AnyWidget
	from bindings import Bindings


class ScrollingTable(ABC):
	###########################################################################
	# abstract scroller objects allows extensions for table                   #
	# requires frame that scroller is being placed in                         #
	# only scrolls in Y direction                                             #
	###########################################################################
	__slots__ = ('settings', 'canvas', 'canvas_frame', '_table_rows')

	def __init__(self, parent: tk.Frame, settings: TableSettings):
		""" init scrolling table

		:param parent: frame table will be placed in
		:type parent: tk.Frame
		:param settings: all settings for the table
		:type settings: TableSettings
		"""
		self.settings = settings
		# all indexes of columns
		bg_update_indexes = [x for x in range(0, len(settings.column_names))]
		self._table_rows = _TableRows(self.settings.colors, bg_update_indexes)

		# keep canvas references for updates
		self.canvas, self.canvas_frame = \
			ScrollingTable._configureOuterTable(parent, settings)
		self.canvas.bind(sequence='<Configure>', func=self._windowSized)

	@staticmethod
	def _configureOuterTable(frame: tk.Frame, table_settings: TableSettings
		) -> Tuple[tk.Canvas, tk.Frame]:
		""" setup for table frames, scroller, column names, column weightings,
		and canvas/canvas_frame.

		:param frame: parent frame
		:type frame: tk.Frame
		:param table_settings: table settings
		:type table_settings: TableSettings
		:return: canvas and canvas frame for widget handling
		:rtype: Tuple[tk.Canvas, tk.Frame]
		"""
		header_frame = tk.Frame(frame, height=table_settings.HEADER_HEIGHT)
		header_frame.pack(anchor=tk.N, expand=False, fill=tk.X)

		# align scroller to blank frame vice last column
		blank_frame = tk.Frame(header_frame, 
			width=table_settings.SCROLLER_WIDTH, height=
			table_settings.HEADER_HEIGHT, bg=table_settings.colors.header)
		blank_frame.pack(side=tk.RIGHT, expand=False)

		# column names and weights
		columns_frame = tk.Frame(header_frame, bg=table_settings.colors.header)
		columns_frame.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
		columns_frame.grid_rowconfigure(0, weight=1, pad=0, uniform='row')
		# configure grid and place each label
		for i, w in enumerate(table_settings.column_weights):
			columns_frame.grid_columnconfigure(i, weight=int(w), \
				pad=0, uniform='column')
			tk.Label(columns_frame, text=table_settings.column_names[i], 
				bg=table_settings.colors.header, fg='white')\
				.grid(row=0, column=i)

		# table body (rows and scrollbar)
		frm_lower = tk.Frame(frame)
		frm_lower.pack(side=tk.BOTTOM, expand=True, fill=tk.BOTH)

		# scrollbar
		scrollbar = ttk.Scrollbar(frm_lower)
		scrollbar.pack(side=tk.RIGHT, fill=tk.Y, expand=False)
		canvas = tk.Canvas(frm_lower, bg='white')
		scrollbar.configure(command=canvas.yview)
		canvas.configure(yscrollcommand=scrollbar.set)
		#does not need to be packed
		canvas_frame = tk.Frame(canvas, bg='white')
		canvas.pack(fill=tk.BOTH, expand=True)

		return (canvas, canvas_frame) # return canvas objects for reference

	def _windowSized(self, event: tk.Event):
		""" update canvas size on window change event
		NOTE Width is only adjusted after users creates binding. event_generate
			does not report proper width so last width is saved. height of 
			canvas determined by sum of tallest row widgets.
		:param event: resize or move tkinter event called from Configure
		sequence binding.
		:type event: tk.Event
		"""
		# store in case no event width provided
		#	retrieved from canvas frame
		if event.width != 0:
			self.settings.geo.width = event.width
		self.settings.geo.height = self._table_rows.rowHeightSum()
		print(self.settings.geo.height)

		self.canvas.delete('all')
		self.canvas_frame.configure(height=self.settings.geo.height)
		
		self.canvas.create_window(0, 0, width=self.settings.geo.width,
			height=self.settings.geo.height, window=self.canvas_frame, 
			anchor=tk.NW)
		
		self._refresh()

	def addRow(self, *args, row_key: Optional[str]=None, **kwargs):
		""" Add a row to the table
		Args and Kwargs are passed to the implemented _addRow for any
		additional parameters.

		:param row_key: key to reference row by, defaults to None
		:type row_key: Optional[str], optional
		"""
		# setup row
		row_frame = tk.Frame(self.canvas_frame, bg='white'
			, pady=self.settings.ROW_PADDING/2)
		for i, weight in enumerate(self.settings.column_weights):
			row_frame.grid_columnconfigure(i, weight=int(weight*100), pad=0, \
				uniform='column') #minsize=
		row_frame.grid_rowconfigure(0, weight=1, pad=0, minsize=\
			self.settings.ROW_MIN_HEIGHT, uniform='row')
		row_frame.pack(expand=True, fill=tk.X, anchor=tk.N)
		# add widgets to row
		# returns widgets, function bindings, and determining height widget
		#TODO height widget should not override min height of row which it is currently
		widgets, bindings, height_widget = \
			self._addRow(row_frame, *args, row_key=row_key, **kwargs) #widgets defined in frame

		# reference row widgets
		self._table_rows.addRowReference(
			_DynamicRow(row_frame, self.settings.colors.current, widgets, bindings, height_widget),
			key=row_key
		)

		self.settings.colors.updateRowColor() # swap primary and alternate
		self._refresh()

	@abstractmethod
	def _addRow(self, row_frame: tk.Frame, *args, 
		row_key: Optional[RowKey]=None, **kwargs) \
		-> Tuple[Widgets, Bindings|None, AnyWidget]:
		"""ABSTRACT METHOD
		Implement to add any and all custom widgets within a concrete table
		row. Args and kwargs can be added for any additional parameters.

		:param row_frame: _description_
		:type row_frame: tk.Frame
		:param row_key: frame supplied for row widgets to reside in, 
		defaults to None
		:type row_key: Optional[RowKey], optional
		:return: widgets and event bindings, if any, to be added to row
		reference. Widget with heighest height for height update reference.
		:rtype: Tuple[Widgets, Bindings|None, AnyWidget]
		"""
		pass

	def deleterowsetup(func: function) -> Any:
		"""WRAPPER METHOD
		applied to abstract method deleteRow to complete all basic deletion
		tasks prior to custom deletion logic.

		:param func: deleteRow function
		:type func: function
		:return: args and kwargs of wrapping function
		:rtype: Any
		"""
		@wraps(func)
		def _callDelete(self, *args, **kwargs):
			row_key = kwargs['row_key']
			# delete row and redraw table
			self._table_rows.dropRowReference(row_key)
			self._refresh()
			#update height dimensions, would leave last row empty if not called
			self.canvas.event_generate('<Configure>', when='tail') 

			# call the wrapping function
			return func(self, *args, **kwargs)
		return _callDelete
	
	@abstractmethod
	@deleterowsetup
	def deleteRow(self, *args, row_key: RowKey = -1, **kwargs):
		"""ABSTRACT METHOD
		NOTE deleterowsetup must be applied as decorator in concrete class
		delete row by key

		:param row_key: supplied key to reference in _TableRows. -1 will be 
		last row by default, defaults to -1
		:type row_key: RowKey, optional
		"""
		pass

	def _refresh(self):
		""" will update scroll area based off canvas size """
		self.canvas.configure(scrollregion=self.canvas.bbox('all'))

	@property
	def current_bg(self) -> str:
		"""helper method for current background color assigned in table
		settings.

		:return: hex color string of current row color
		:rtype: str
		"""
		return self.settings.colors.current

# example usage of ScrollingTable
if __name__ == "__main__":
	from functools import partial
	import random, string

	class TestTable(ScrollingTable):
		def __init__(self, parent: tk.Frame, settings: TableSettings):
			super().__init__(parent, settings)

		def _addRow(self, row_frame: tk.Frame, *args, row_key: Optional[RowKey]=None, **kwarg):
			a1, a2, a3, a4, a5 = args
			l1 = tk.Label(row_frame, text=str(a1), bg=self.current_bg)
			l1.grid(row=0, column=0, sticky='nsew')
			l2 = tk.Label(row_frame, text=str(a2), bg=self.current_bg)
			l2.grid(row=0, column=1, sticky='nsew')
			l3 = tk.Label(row_frame, text=str(a3), bg=self.current_bg)
			l3.grid(row=0, column=2, sticky='nsew')
			l4 = tk.Label(row_frame, text=str(a4), bg=self.current_bg)
			l4.grid(row=0, column=3, sticky='nsew')
			l5 = tk.Label(row_frame, text=a5, bg=self.current_bg, wraplength=400)
			l5.grid(row=0, column=4, sticky='nsew')

			widgets = (l1, l2, l3, l4, l5)
			bindings = (
				#EventBinding('<Button-3>', partial(self.bindOne, 'chuck norris')),
				EventBinding('<Button-3>', lambda event: self.deleteRow(row_key=row_key)),
			   EventBinding('<Button-1>', lambda event: self.bindTwo()),
			   EventBinding('<ButtonRelease-1>', partial(self.bindThree, row_key))
			)
			return(widgets, bindings, l1)

		@ScrollingTable.deleterowsetup
		def deleteRow(self, row_key=-1):
			print('deleting row: ', str(row_key))

		def bindOne(self, a, event):
			print('binding 1: ' + a)

		def bindTwo(event):
			print('binding 2: ')
		
		def bindThree(self, key, event):
			print('binding 3 current key: '+str(key))

	# define table settings
	settings = TableSettings(
		('A', 'B', 'C', 'D', 'E'), # column names
		(10, 10, 10, 10, 60) # column weightings
	)
	
	root = tk.Tk()
	geo_string = "{}x{}+{}+{}".format(500, 500, 250, 250)
	root.geometry(geo_string)
	root.resizable(True, True) # set width or height resizable

	f = tk.Frame(root)
	f.pack(fill=tk.BOTH, expand=True)
	f.grid_rowconfigure(0, weight=1, pad=0, uniform='row')
	f.grid_columnconfigure(0, weight=1, pad=0, uniform='column')
	f.grid_propagate(False)
	table = TestTable(f, settings)

	rows = [
		[1, 2, 3, 4],
		[5, 4, 3, 2],
		[1, 2, 3, 4],
		[5, 4, 3, 2],
		[1, 2, 3, 4],
		[5, 4, 3, 2],
		[1, 2, 3, 4],
		[5, 4, 3, 2],
		[1, 2, 3, 4],
		[5, 4, 3, 2],
		[1, 2, 3, 4],
		[5, 4, 3, 2]
	]
	for i, r in enumerate(rows):
		rand_string = ''.join(random.choice(string.ascii_lowercase) \
			for i in range(random.randint(20, 300)))
		r.append(rand_string) #add the generated string to row args
		table.addRow(*r, row_key=i*10)

	root.mainloop()