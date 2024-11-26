"""
Example usage of ScrollingTable

Created on 30 Sep 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from functools import partial
from tkinter import ttk as ttk
import tkinter as tk
from typing import Optional, Tuple

from lib.tk_scrolling_table import ScrollingTable, EventBinding, \
	TableSettings, RowKey, Widgets, Bindings, AnyWidget

class TestTable(ScrollingTable):

	def __init__(self, parent: tk.Frame, settings: TableSettings):
		""" init scrolling table

		:param parent: frame table will be placed in
		:type parent: tk.Frame
		:param settings: all settings for the table
		:type settings: TableSettings
		"""
		super().__init__(parent, settings)

	def _addRow(self, row_frame: tk.Frame, *args, row_key: 
		Optional[RowKey]=None, **kwarg) \
		-> Tuple[Widgets, Bindings|None, AnyWidget]:
		"""ABSTRACT METHOD
		Implement to add any and all custom widgets within a concrete table
		row. Args and kwargs can be added for any additional parameters.

		:param row_frame: the frame for the row to reside in
		:type row_frame: tk.Frame
		:param int args[0]: first column text
		:param int args[1]: second column text
		:param int args[2]: third column text
		:param int args[3]: fourth column text
		:param int args[4]: fifth column text
		:param row_key: frame supplied for row widgets to reside in, 
		defaults to None
		:type row_key: Optional[RowKey], optional
		:return: widgets and event bindings, if any, to be added to row
		reference. Widget with heighest height for height update reference.
		:rtype: Tuple[Widgets, Bindings|None, AnyWidget]
		"""
		# print('add row private')
		a1, a2, a3, a4, a5 = args 
		l1 = tk.Label(row_frame, text=str(a1), bg=self.current_bg)
		l1.grid(row=0, column=0, sticky='nsew')
		l2 = tk.Label(row_frame, text=str(a2), bg=self.current_bg)
		l2.grid(row=0, column=1, sticky='nsew')
		l3 = tk.Label(row_frame, text=str(a3), bg=self.current_bg)
		l3.grid(row=0, column=2, sticky='nsew')
		l4 = tk.Label(row_frame, text=str(a4), bg=self.current_bg)
		l4.grid(row=0, column=3, sticky='nsew')
		l5 = tk.Label(row_frame, text=a5, bg=self.current_bg)
		l5.grid(row=0, column=4, sticky='nsew')

		widgets = (l1, l2, l3, l4, l5)
		bindings = (
			EventBinding('<Button-2>', lambda event: self.deleteRow(row_key=row_key)), # mac specific
			EventBinding('<Button-1>', lambda event: self.bindTwo()),
			EventBinding('<ButtonRelease-1>', partial(self.bindThree, row_key))
			# EventBinding('<Button-3>', lambda event: self.deleteRow(row_key=row_key)), #windows specific
		)
		return(widgets, bindings, l5)

	@ScrollingTable.deleterowsetup
	def deleteRow(self, *args, row_key: RowKey = -1, **kwargs):
		"""ABSTRACT METHOD
		NOTE deleterowsetup must be applied as decorator in concrete class
		delete row by key

		:param row_key: supplied key to reference in _TableRows. -1 will be 
		last row by default, defaults to -1
		:type row_key: RowKey, optional
		"""
		pass # no additional actions needed

	def bindTwo(event):
		print('binding 2: ')
	
	def bindThree(self, key, event):
		print('binding 3 current key: '+str(key))

# example usage of ScrollingTable
if __name__ == "__main__":
	import random, string

	def randomizerRow(scroll_table: ScrollingTable):
		"""simulate an example of adding a row with random text

		:param table: table object to add the row to
		:type table: ScrollingTable
		"""
		# new row key internally tracked
		if not hasattr(randomizerRow, 'row_key'):
			randomizerRow.row_key = 0  # Initialize the call count
		randomizerRow.row_key += 1  # Increment the call count

		# generate text for all columns
		# columns 1-4
		column_text = [str(random.randint(1,9)) for x in range(0,4)] # columns 1 - 4
		# column 5 larger text
		rand_string = ''.join(random.choice(string.ascii_lowercase) \
			for i in range(random.randint(20, 300)))
		column_text.append(rand_string)
		
		scroll_table.addRow(*column_text, row_key=randomizerRow.row_key)


	# define table settings
	settings = TableSettings(
		('A', 'B', 'C', 'D', 'E'), # column names
		(10, 10, 10, 10, 60), # column weightings
		wrap_indexes=(4,) # which columns contain a label to be wrapped
	)
	root = tk.Tk()
	geo_string = "{}x{}+{}+{}".format(500, 500, 250, 250)
	root.geometry(geo_string)
	root.resizable(True, True) # set width or height resizable

	f_header = tk.Frame(root)
	f_header.pack(fill=tk.X, expand=False)
	add_button = tk.Button(f_header, text="Add Row")
	add_button.pack()

	f = tk.Frame(root)
	f.pack(fill=tk.BOTH, expand=True)
	f.grid_rowconfigure(0, weight=1, pad=0, uniform='row')
	f.grid_columnconfigure(0, weight=1, pad=0, uniform='column')
	f.grid_propagate(False)
	table = TestTable(f, settings)
	add_button.configure(command=partial(randomizerRow, table))

	root.mainloop()