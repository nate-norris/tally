"""
Table inheriting from ScrollingTable and displaying all possible reports to
generate.

Created on 26 Mar 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from typing import TYPE_CHECKING, Optional, Tuple

import tkinter as tk
from tally.gui.table import ScrollingTable, TableSettings, RowKey, EventBinding, Widgets, Bindings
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
		self.standard_fy = FYCYLabels.allLabels()

		for report_id, headers in TallyReports.REPORTS.items():
			print(headers)
			#super().addRow(report_id, headers['title'], headers['description'], self.standard_fy)

	def _addRow(self, row_frame: tk.Frame, *args, 
		row_key: Optional[RowKey]=None, **kwargs) \
		-> Tuple[Widgets, Bindings|None]:
		"""ABSTRACT METHOD
		Implement to add any and all custom widgets within a concrete table
		row. Args and kwargs can be added for any additional parameters.

		:param row_frame: _description_
		:type row_frame: tk.Frame
		:param row_key: frame supplied for row widgets to reside in, 
		defaults to None
		:type row_key: Optional[RowKey], optional
		:return: widgets and event bindings, if any, to be added to row
		reference.
		:rtype: Tuple[Widgets, Bindings|None]
		"""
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
		#bindings = (
		#	#EventBinding('<Button-3>', partial(self.bindOne, 'chuck norris')),
		#	EventBinding('<Button-3>', lambda event: self.deleteRow(row_key=row_key)),
		#EventBinding('<Button-1>', lambda event: self.bindTwo()),
		#EventBinding('<ButtonRelease-1>', partial(self.bindThree, row_key))
		#)
		return(widgets, None)
	
	def deleteRow(self, *args, row_key: RowKey = -1, **kwargs):
		"""ABSTRACT METHOD
		NOTE deleterowsetup must be applied as decorator in concrete class
		delete row by key

		:param row_key: supplied key to reference in _TableRows. -1 will be 
		last row by default, defaults to -1
		:type row_key: RowKey, optional
		"""
		raise NotImplementedError