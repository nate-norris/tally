"""
Table inheriting from ScrollingTable and displaying all possible reports to
generate.

Created on 26 Mar 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from typing import Tuple, Dict
from functools import partial
from itertools import dropwhile
from dataclasses import dataclass

import tkinter as tk
from tkinter import ttk

from lib.tk_scrolling_table import ScrollingTable, TableSettings, RowKey, \
	Widgets, AnyWidget, Bindings
from report_strategy import YearLabels

@dataclass
class CurrentSelections:
	""" hold current selection information for reports table """
	start: tk.StringVar
	end: tk.StringVar
	# end year menu stored for update when start is modified
	menu: ttk.OptionMenu 
	frame: tk.Frame
	include: tk.BooleanVar

# declare type for attribute ReportSelectionTable.selections
SelectionsDict = Dict[RowKey, CurrentSelections]

class ReportSelectionTable(ScrollingTable):
	__slots__ = ["selections"]

	YEAR_SELECTIONS: tuple = YearLabels.allLabels()
	
	def __init__(self, parent: tk.Frame, settings: TableSettings):
		""" init scrolling table

		:param parent: frame table will be placed in
		:type parent: tk.Frame
		:param settings: all settings for the table
		:type settings: TableSettings
		"""
		super().__init__(parent, settings)
		# selections for reports
		self.selections: SelectionsDict = dict() 

	def _addRow(self, row_frame: tk.Frame, *args, row_key: RowKey, **kwarg) \
		-> Tuple[Widgets, Bindings|None, AnyWidget]:
		"""ABSTRACT METHOD
		Implement to add any and all custom widgets within a concrete table
		row. Args and kwargs can be added for any additional parameters.

		:param row_frame: the frame for the row to reside in
		:type row_frame: tk.Frame
		:param str args[0]: title of the report
		:param str args[1]: description of the report
		:param bool args[2]: whether to auto include report for selection
		:param row_key: unique id for this row, 
		will always be supplied by addRow
		:type row_key: RowKey
		:return: widgets and event bindings, if any, to be added to row
		reference. Widget with heighest height for height update reference.
		:rtype: Tuple[Widgets, Bindings|None, AnyWidget]
		"""
		title, description, default_inclusion = args[0], args[1], args[2]

		# title
		l1 = tk.Label(row_frame, text=title, bg=self.current_bg)
		l1.grid(row=0, column=0, sticky='nsew')

		# description
		l2 = tk.Label(row_frame, text=description, bg=self.current_bg)
		l2.grid(row=0, column=1, sticky='nsew')
		
		# start year selection
		f1 = tk.Frame(row_frame, bg=self.current_bg)
		f1.grid(row=0, column=2, sticky=tk.NSEW)
		f1.grid_rowconfigure(0, weight=1, pad=0)
		f1.grid_columnconfigure(0, weight=1, pad=0)
		f1.grid_propagate(False)
		f1_1 = tk.Frame(f1, bg=self.current_bg)
		f1_1.grid(row=0, column=0, sticky=tk.EW)
		start = tk.StringVar()
		optionStart = ttk.OptionMenu(f1_1, start, 
			ReportSelectionTable.YEAR_SELECTIONS[0], 
			*ReportSelectionTable.YEAR_SELECTIONS,
			command=partial(self._updateEndYearSelectionDropdown, row_key))
		optionStart.pack(fill=tk.X, padx=20)

		# end year selection
		f2 = tk.Frame(row_frame, bg=self.current_bg)
		f2.grid(row=0, column=3, padx=1, sticky=tk.NSEW)
		f2.grid_rowconfigure(0, weight=1, pad=0)
		f2.grid_columnconfigure(0, weight=1, pad=0)
		f2.grid_propagate(False)
		f2_1 = tk.Frame(f2, bg=self.current_bg)
		f2_1.grid(row=0, column=0, sticky='ew')
		#dont include start year
		adjusted = ['N/A',] + ReportSelectionTable.YEAR_SELECTIONS[1:] 
		end = tk.StringVar()
		optionEnd = ttk.OptionMenu(f2_1, end, adjusted[0], *adjusted)
		optionEnd.pack(fill=tk.X, padx=20)
		
		# include as part of report or not
		var1 = tk.BooleanVar(value=default_inclusion)
		include = tk.Checkbutton(row_frame, text='', variable=var1, 
			bg=self.current_bg)
		include.grid(row=0, column=4, sticky='nsew')

		self.selections[row_key] = CurrentSelections(start, end, optionEnd, 
			f2_1, var1)

		widgets = (l1, l2, optionStart, optionEnd, include)
		bindings = ()
		return(widgets, bindings, l2)
	
	@ScrollingTable.deleterowsetup
	def deleteRow(self, *args, row_key: RowKey = -1, **kwargs):
		"""ABSTRACT METHOD
		NOTE deleterowsetup must be applied as decorator in concrete class
		delete row by key

		:param row_key: supplied key to reference in _TableRows. -1 will be 
		last row by default, defaults to -1
		:type row_key: RowKey, optional
		"""
		raise NotImplementedError
	
	def _updateEndYearSelectionDropdown(self, report_id: int, _: str):
		""" Unpacks and repacks end year selections  with the new year ranges
		after start year has been selected.

		:param report_id: The id of the report. Can pull selection details in
		CurrentSelection object.
		:type report_id: int
		:param _: The selected value as passed from ttk.OptionMenu. Not used
		since selections are all stored in CurrentSelections.
		:type _: str
		"""
		current_selections: CurrentSelections = self.selections[report_id]

		# all items after and including current start selected year
		after_start_selections = ["N/A", ] + list(dropwhile(lambda x: x != 
			current_selections.start.get(), 
			ReportSelectionTable.YEAR_SELECTIONS))
		# reverts to NA if the previous end selection is no longer valid, 
		# 	otherwise keeps the current selection
		default_selection = current_selections.end.get() if \
			current_selections.end.get() in after_start_selections else "NA"

		# pack new tkinter menu
		current_selections.menu.pack_forget()
		menu = ttk.OptionMenu(current_selections.frame, 
			current_selections.end, default_selection, *after_start_selections)
		menu.pack(fill=tk.X, padx=20)
		self.selections[report_id].menu = menu # overwrite last menu

	def includedSelections(self) -> SelectionsDict:
		""" Retrieve all selections that have been selected for inclusion.

		:return: Dictionary of CurrentSelections selected by .include True
		:rtype: SelectionsDict
		"""
		return {key: value for key, value in self.selections.items() if value.include.get() == True}