"""
Dataclass containing row references of the table and handling of their actions.
This includes adding/deleting rows, syncing background colors for add/delete
actions, and binding row events.

Created on 25 Mar 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from dataclasses import dataclass, field
from typing import Optional, Dict

try:
	from gui.table._colors import TableColors
	from gui.table._row import _DynamicRow
	from gui.table.widgets import Widgets
	from gui.table.bindings import Bindings
except ModuleNotFoundError:
	from table._colors import TableColors
	from table._row import _DynamicRow
	from table.widgets import Widgets
	from table.bindings import Bindings

# Key for row automatically uses row index by order of adding
#	starting at 0 and going to len(self._rows)-1. Any new rows are added at
#	len(self._rows).
# Alternate key can be supplied by the caller as a string.
RowKey = int | str
RowDict = Dict[RowKey, _DynamicRow]

@dataclass
class _TableRows:
	""" handle row widgets inside of table """

	_color_ref: TableColors # color settings reference for bg updates
	_bg_mod_ref: tuple[int]  # column indexes for bg update
	_rows: RowDict = field(init=False) # all rows

	def __post_init__(self):
		""" initialize empty table rows """
		self._rows = dict()

	def addRowReference(self, table_row: _DynamicRow, 
		key: Optional[RowKey]=None):
		""" track row at supplied key for future access and updates.

		:param table_row: row object
		:type table_row: _DynamicRow
		:param key: key to reference row, defaults to None
		:type key: Optional[RowKey], optional
		"""
		if key is None:
			key = len(self) # defaults to last index if none supplied
		self._rows[key] = table_row

		# verify bindings supplied
		if table_row.bindings is not None: 
			_TableRows._bindEvents(table_row.widgets, table_row.bindings)

	def dropRowReference(self, row_key: RowKey = -1):
		""" delete row based off provided row key

		:param row_key: index of key or -1 for last index, defaults to -1
		:type row_key: RowKey, optional
		:raises IndexError: index does not exist
		"""
		# assign key for deleting row and verify any errors
		#   -1 defaults to retrieving last key in dictionary
		#	supplied key is verified for existence.
		try:
			if len(self) == 0: # confirm rows
				raise IndexError('No rows to delete.')
			elif row_key != -1: # confirm correct key supplied
				_ = self._rows[row_key] #assign to confirm KeyError

			# assign proper key at end of dict
			key = list(self._rows.keys())[row_key] if row_key==-1 \
				else row_key
		except (IndexError, KeyError) as e:
			raise IndexError('Incorrect row key supplied.')
		
		# unpack row frame
		self._rows[key].frame.pack_forget()
		# delete from memory
		del self._rows[key]
		self.redrawRowBackgrounds()

	def redrawRowBackgrounds(self):
		"""
		Called in the event of row widgets needing refresh of background color.
		Will only update columns that have been specified for modification
		"""
		# reset first color back to primary
		self._color_ref.resetCurrent()

		for _, row_widget in self._rows.items():
			# color mod index widgets
			[row_widget.widgets[i].configure(bg=self._color_ref.current)  
				for i in self._bg_mod_ref]
			row_widget.bg = self._color_ref.current # store color reference

			self._color_ref.updateRowColor() # next row color

	@staticmethod
	def _bindEvents(widgets: Widgets, bindings: Bindings):
		""" Iterate through all widgets and apply each bindings sequence and
		functions. Use of lambda and partial can be used for function 
		assignment.

		:param widgets: tuple of widgets
		:type widgets: Widgets
		:param bindings: tuple of EventBinding containing sequence and func
		:type bindings: Bindings
		"""
		for widget in widgets:
			for b in bindings:
				widget.bind(sequence=b.sequence, func=b.func)

	def __len__(self) -> int:
		""" override of len function for current count of table rows

		:return: length (in row keys) of the table
		:rtype: int
		"""
		return len(self._rows.keys())
	
	def rowHeightSum(self) -> int:
		""" combined height of all table rows

		:return: integer sum of all row heights
		:rtype: int
		"""
		return sum([x.frame.winfo_height() for x in self._rows.values()])
			