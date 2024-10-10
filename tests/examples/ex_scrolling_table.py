"""
Example usage of ScrollingTable

Created on 30 Sep 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from functools import partial
import random, string
from typing import Optional
from tkinter import ttk as ttk
import tkinter as tk

from lib.tk_scrolling_table import ScrollingTable, EventBinding, \
	TableSettings, RowKey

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

# example usage of ScrollingTable
if __name__ == "__main__":

	# define table settings
	settings = TableSettings(
		('A', 'B', 'C', 'D', 'E'), # column names
		(10, 10, 10, 10, 60) # column weightings
	)
	#TODO add column, delete column
	root = tk.Tk()
	geo_string = "{}x{}+{}+{}".format(500, 500, 250, 250)
	root.geometry(geo_string)
	root.resizable(True, True) # set width or height resizable

	f_header = tk.Frame(root)
	f_header.pack(fill=tk.X, expand=False)
	tk.Button(f_header, text="Hello").pack()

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