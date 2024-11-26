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

from .settings import TableSettings
from ._data_tablerows import _TableRows, RowKey
from ._data_row import _DynamicRow
from ._type_widgets import Widgets, AnyWidget
from ._type_bindings import Bindings

class ScrollingTable(ABC):
	###########################################################################
	# abstract scroller objects allows extensions for table                   #
	# requires frame that scroller is being placed in                         #
	# only scrolls in Y direction                                             #
	# NOTE this table has displayed issues on MacOS							  #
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

		self.canvas.delete("all")
		self.canvas_frame.configure(height=self.settings.geo.height)
		
		self.canvas.create_window(0, 0, width=self.settings.geo.width,
			height=self.settings.geo.height, window=self.canvas_frame, 
			anchor=tk.NW)
		
		self._updateAllWrapLengths()# update any rows needing label wrapping
		
		self._refresh()

	def addRow(self, *args, row_key: Optional[str]=None, **kwargs):
		""" Add a row to the table
		Args and Kwargs are passed to the implemented _addRow for any
		additional parameters.

		:param row_key: key to reference row by, defaults to None
		:type row_key: Optional[str], optional
		"""
		# get next key availalbe if non supplied
		if not row_key:
			row_key = self._table_rows.generateNextRowKey()
			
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
			self._addRow(row_frame, *args, row_key=row_key, **kwargs) 
		# reference row widgets
		self._table_rows.addRowReference(
			_DynamicRow(row_frame, self.settings.colors.current, widgets, 
			   bindings, height_widget),
			key=row_key
		)

		self.settings.colors.updateRowColor() # swap primary and alternate
		self._updateRowWrapLengths(row_key) # wrap individual row widgets
		self._refresh()

	def _updateAllWrapLengths(self):
		""" Update all row wraplengths for widgets specified in
		settings.wrap_indexes
		"""
		# no need to update rows that dont exist
		#	or no wrap indexes specified
		if not self._table_rows._rows or not self.settings.wrap_indexes: 
			return
		
		# update all rows
		for k in self._table_rows._rows.keys():
			self._updateRowWrapLengths(k)
			
	def _updateRowWrapLengths(self, row_key: RowKey):
		""" Update an individual row widget wrap length for columns specified
		in settings.wrap_indexes.

		:param row_key: key to reference _DynamicRow
		:type row_key: RowKey
		"""
		row: _DynamicRow = self._table_rows._rows[row_key]
		w = row.frame.winfo_width() #width of row

		#configure new wraplength for all wrap_indexes
		[x.config(wraplength=round(w*self.settings.column_weights[i]/100)) \
				for i, x in enumerate(row.widgets) \
				if i in self.settings.wrap_indexes]
			
	@abstractmethod
	def _addRow(self, row_frame: tk.Frame, *args, 
		row_key: Optional[RowKey]=None, **kwargs) \
		-> Tuple[Widgets, Bindings|None, AnyWidget]:
		"""ABSTRACT METHOD
		Implement to add any and all custom widgets within a concrete table
		row. Args and kwargs can be added for any additional parameters.

		:param row_frame: the frame for the row to reside in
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
			# Default to -1 if not provided
			row_key = kwargs.get('row_key', -1)  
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
		self.canvas_frame.update()
		self.canvas_frame.update_idletasks()

		# works with add only but not without an update
		self.canvas.configure(scrollregion=self.canvas.bbox('all'))

	@property
	def current_bg(self) -> str:
		"""helper method for current background color assigned in table
		settings.

		:return: hex color string of current row color
		:rtype: str
		"""
		return self.settings.colors.current