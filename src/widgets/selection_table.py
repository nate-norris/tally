"""
Table inheriting from ScrollingTable and displaying all possible reports to
generate.

Created on 26 Mar 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from typing import TYPE_CHECKING, Optional, Tuple
from functools import partial

import tkinter as tk
from tkinter import ttk

from lib.tk_scrolling_table import ScrollingTable, TableSettings, RowKey, EventBinding, \
	Widgets, AnyWidget, Bindings
from report_strategy.fy_cy import FYCYLabels
from tally_reports import TallyReports

if TYPE_CHECKING:
	pass

class ReportSelectionTable(ScrollingTable):
	
	def __init__(self, parent: tk.Frame, settings: TableSettings):
		""" init scrolling table

		:param parent: frame table will be placed in
		:type parent: tk.Frame
		:param settings: all settings for the table
		:type settings: TableSettings
		"""
		super().__init__(parent, settings)
		self.selections = dict() # selections for reports

	def updateMenuEnd(self, _id):
		pass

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
		id_, title, description, fy_range = args[0], args[1], args[2], args[3]

		l1 = tk.Label(row_frame, text=title, bg=self.current_bg, wraplength=300)
		l1.grid(row=0, column=0, sticky='nsew')

		l2 = tk.Label(row_frame, text=description, bg=self.current_bg, wraplength=500)
		l2.grid(row=0, column=1, sticky='nsew')
		
		f1 = tk.Frame(row_frame, bg=self.current_bg)
		f1.grid(row=0, column=2, sticky=tk.NSEW)
		f1.grid_rowconfigure(0, weight=1, pad=0)
		f1.grid_columnconfigure(0, weight=1, pad=0)
		f1.grid_propagate(False)
		f1_1 = tk.Frame(f1, bg=self.current_bg)
		f1_1.grid(row=0, column=0, sticky=tk.EW)
		start = tk.StringVar()
		optionStart = ttk.OptionMenu(f1_1, start, fy_range[0], *fy_range, \
			command=partial(self.updateMenuEnd, id_))
		optionStart.pack(fill=tk.X, padx=20)

		f2 = tk.Frame(row_frame, bg=self.current_bg)
		f2.grid(row=0, column=3, padx=1, sticky=tk.NSEW)
		f2.grid_rowconfigure(0, weight=1, pad=0)
		f2.grid_columnconfigure(0, weight=1, pad=0)
		f2.grid_propagate(False)
		f2_1 = tk.Frame(f2, bg=self.current_bg)
		f2_1.grid(row=0, column=0, sticky='ew')
		adjusted = ['N/A',] + fy_range[1:] #dont include same FY
		end = tk.StringVar()
		optionEnd = ttk.OptionMenu(f2_1, end, adjusted[0], *adjusted)
		optionEnd.pack(fill=tk.X, padx=20)
		
		var1 = tk.BooleanVar(value=False)
		tk.Checkbutton(row_frame, text='', variable=var1, bg=self.current_bg)\
			.grid(row=0, column=4, sticky='nsew')
		
		var2 = tk.BooleanVar(value=False)
		tk.Checkbutton(row_frame, text='', variable=var2, bg=self.current_bg)\
			.grid(row=0, column=5, sticky='nsew')

		#selection = [id_, start, end, end_menu, f4_1, var1, var2, \
		#	title, description]
		#self.selections[id_] = selection

		"""
		widgets = (l1, l2, l3, l4, l5)
		#bindings = (
		#	#EventBinding('<Button-3>', partial(self.bindOne, 'chuck norris')),
		#	EventBinding('<Button-3>', lambda event: self.deleteRow(row_key=row_key)),
		#EventBinding('<Button-1>', lambda event: self.bindTwo()),
		#EventBinding('<ButtonRelease-1>', partial(self.bindThree, row_key))
		#)


		"""

		
		return((), None, l2)
	
	def deleteRow(self, *args, row_key: RowKey = -1, **kwargs):
		"""ABSTRACT METHOD
		NOTE deleterowsetup must be applied as decorator in concrete class
		delete row by key

		:param row_key: supplied key to reference in _TableRows. -1 will be 
		last row by default, defaults to -1
		:type row_key: RowKey, optional
		"""
		raise NotImplementedError