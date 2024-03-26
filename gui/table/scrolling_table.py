"""
Abstract base class for creating a resizeable table.

Created on  Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause

TODO

"""
from __future__ import annotations
from abc import ABC, abstractmethod
from functools import wraps
from typing import Optional

import tkinter as tk
from tkinter import ttk as ttk
#NOTE no idea why this isnt creating an issue with root
from tkinter import font

from settings import TableSettings
from geo_table import GeoChanging
from colors import TableColors
from _table_rows import _TableRows
from _row import _DynamicRow
from _events import _EventBinding

class ScrollingTable(ABC):
	###########################################################################
	# abstract scroller objects allows extensions for table                   #
	# requires frame that scroller is being placed in                         #
	# only scrolls in Y direction                                             #
	###########################################################################
	__slots__ = ('settings', '_font', 'canvas', 
		'canvas_frame', '_table_rows')

	HEADER_HEIGHT = 30
	ROW_HEIGHT = 30
	ROW_PADDING = 2
	SCROLLER_WIDTH = 22

	def __init__(self, parent: tk.Frame, settings: TableSettings):
		""" init scrolling table

		:param parent: frame table will be placed in
		:type parent: tk.Frame
		:param settings: all settings for the table
		:type settings: TableSettings
		"""
		self.settings = settings
		# header font
		self._font = font.Font(family='Helvetica',size=12, weight='bold')
		self._table_rows = _TableRows(self.settings.colors, 
			self.settings.bg_update_indexes)

		# keep canvas references for updates
		self.canvas, self.canvas_frame = ScrollingTable._configureOuterTable(
			parent, settings)
		self.canvas.bind(sequence='<Configure>', func=self._windowSized)

	@staticmethod
	def _configureOuterTable(frame: tk.Frame, table_settings: 
		TableSettings) -> tuple:
		""" setup for table frames, scroller, column names, column weightings,
		and canvas/canvas_frame.

		:param frame: parent frame
		:type frame: tk.Frame
		:param table_settings: table settings
		:type table_settings: TableSettings
		:return: canvas and canvas frame for widget handling
		:rtype: tuple
		"""
		header_frame = tk.Frame(frame, height=ScrollingTable.HEADER_HEIGHT)
		header_frame.pack(anchor=tk.N, expand=False, fill=tk.X)

		# align scroller to blank frame vice last column
		blank_frame = tk.Frame(header_frame, 
			width=ScrollingTable.SCROLLER_WIDTH, height=
			ScrollingTable.HEADER_HEIGHT, bg=table_settings.colors.header)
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
		TODO ensure called upon every row add, can implement func decorator
		NOTE must be called upon every row add but width is only adjusted
			after users creates binding. event_generate does not report 
			proper width so last width is saved. height of canvas is dependent
			on the number of rows added
		:param event: resize or move tkinter event called from Configure
		sequence binding.
		:type event: tk.Event
		"""
		# store in case no event width provided
		if event.width != 0:
			self.settings.geo.width = event.width
		self.settings.geo.height = (ScrollingTable.ROW_HEIGHT + \
			ScrollingTable.ROW_PADDING) * len(self._table_rows)
		
		self.canvas.delete('all')
		self.canvas_frame.configure(height=self.settings.geo.height)
		
		self.canvas.create_window(0, 0, width=self.settings.geo.width, \
			height=self.settings.geo.height, window= self.canvas_frame, anchor=tk.NW)
		
		self._refresh()

	def _refresh(self):
		''' will update scroll area based off canvas size '''
		self.canvas.configure(scrollregion=self.canvas.bbox('all'))

	def addRow(self, *args, row_key: Optional[str]=None, **kwargs):
		''' public method to add row
		Args: args and kwargs depending on need
		'''
		# setup row
		row_frame = tk.Frame(self.canvas_frame, bg=self.settings.colors.current
			, pady=ScrollingTable.ROW_PADDING/2)
		for i, weight in enumerate(self.settings.column_weights):
			row_frame.grid_columnconfigure(i, weight=int(weight*100), pad=0, \
				uniform='column') #minsize=
		row_frame.grid_rowconfigure(0, weight=1, pad=0, minsize=\
			ScrollingTable.ROW_HEIGHT, uniform='row')
		row_frame.pack(expand=True, fill=tk.X, anchor=tk.N)

		# add widgets to row
		widgets = self._addRow(row_frame, *args, row_key=row_key, **kwargs) #widgets defined in frame
		# reference row widgets
		self._table_rows.addRowReference(
			_DynamicRow(row_frame, self.settings.colors.current, widgets),
			key=row_key
		)

		self.settings.colors.updateRowColor() # swap primary and alternate
		
		# note works great for delete, wont add if off after deleting though
		#update height dimensions
		self.canvas.event_generate('<Configure>', when='tail') 
		self._refresh()

	def eventBindWidgets(self, widgets: tuple, bindings: tuple[_EventBinding]):
		""" To implement call in _addRow with specific functions

		:param widgets: _description_
		:type widgets: tuple
		:param bindings: _description_
		:type bindings: tuple[_EventBinding]
		"""
		self._table_rows.bindEvents(widgets, bindings)

	@abstractmethod
	def _addRow(self, row_frame: tk.Frame, *args, row_key: Optional[str]=None, **kwargs) -> tuple:
		"""_summary_

		:return: widgets for tracking
		:rtype: tuple
		"""
		''' ABSTRACT METHOD
		implement to add custom widget.
		NOTE: by default self._row_control_dict at given key will store widgets
			in ['widgets'] with tk.Frame for row stored in the last index of
			the array in ['widgets']. 
			Ex: self._row_control_dict[key]['widgets'] = [tk.Label, tk.Button, 
				tk.Frame (row frame)]
		*Args:
			row_frame (tk.Frame) - frame created for the row
		'''
		pass

	def deleterowsetup(func: function):
		@wraps(func)
		def _callDelete(self, *args, **kwargs):
			row_key = args[1]
			# delete row and redraw table
			self._table_rows.dropRowWidgets(row_key)
			self._refresh()
			#update height dimensions
			self.canvas.event_generate('<Configure>', when='tail') 

			# call the wrapping function
			return func(*args, **kwargs)
		return _callDelete
	
	@abstractmethod
	@deleterowsetup
	def deleteRow(self, row_key: int = -1):
		pass


		
if __name__ == "__main__":
	from functools import partial
	#TODO table needs to expand with parent frame
	class TestTable(ScrollingTable):
		def __init__(self, parent: tk.Frame, settings: TableSettings):
			super().__init__(parent, settings)

		def _addRow(self, row_frame: tk.Frame, *args, row_key: Optional[str]=None, **kwarg):
			a1, a2, a3, a4, a5 = args
			l1 = tk.Label(row_frame, text=str(a1), bg=self.settings.colors.current)
			l1.grid(row=0, column=0, sticky='nsew')
			l2 = tk.Label(row_frame, text=str(a2), bg=self.settings.colors.current)
			l2.grid(row=0, column=1, sticky='nsew')
			l3 = tk.Label(row_frame, text=str(a3), bg=self.settings.colors.current)
			l3.grid(row=0, column=2, sticky='nsew')
			l4 = tk.Label(row_frame, text=str(a4), bg=self.settings.colors.current)
			l4.grid(row=0, column=3, sticky='nsew')
			l5 = tk.Label(row_frame, text=str(a5), bg=self.settings.colors.current)
			l5.grid(row=0, column=4, sticky='nsew')

			widgets = (l1, l2, l3, l4, l5)
			bindings = (
				_EventBinding('<Button-3>', partial(self.bindOne, 'chuck norris')),
			   _EventBinding('<Button-1>', lambda event: self.bindTwo()),
			   _EventBinding('<ButtonRelease-1>', partial(self.bindThree, row_key))
			)
			self.eventBindWidgets(widgets, bindings)

		def deleteRow(self):
			pass

		def bindOne(self, a, event):
			print('binding 1: ' + a)

		def bindTwo(event):
			print('binding 2: ')
		
		def bindThree(self, key, event):
			print('binding 3 current key: '+str(key))

	tc = TableColors('#5F5E61', '#DCDCDC', '#C0C0C0', '#0099cc')
	settings = TableSettings(
		('A', 'B', 'C', 'D', 'E'),
		(20, 20, 20, 20, 20),
		(0, 2, 4), # alternating background  update
		tc, 
		GeoChanging(0, 0)
	)
	rows = [
		[1, 2, 3, 4, 5],
		[5, 4, 3, 2, 1],
		[1, 2, 3, 4, 5],
		[5, 4, 3, 2, 1],
		[1, 2, 3, 4, 5],
		[5, 4, 3, 2, 1],
		[1, 2, 3, 4, 5],
		[5, 4, 3, 2, 1],
		[1, 2, 3, 4, 5],
		[5, 4, 3, 2, 1],
		[1, 2, 3, 4, 5],
		[5, 4, 3, 2, 1]
	]
	
	root = tk.Tk()
	f = tk.Frame(root, bg='red', width=400, height=400)
	f.pack(expand=True)
	table = TestTable(f, settings)
	for i, r in enumerate(rows):
		table.addRow(*r, row_key=i*10)
	root.mainloop()