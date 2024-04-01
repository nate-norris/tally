"""
Contains settings for the table. To be supplied on ScrollingTable
initialization.

Created on 25 Mar 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from gui.table.colors import TableColors
from gui.table.geo_table import GeoChanging

class TableSettings:
	""" all table settings for ScrollingTable """
	__slots__ = ('column_names', 'column_weights', 'bg_update_indexes', 'colors', 'geo')

	def __init__(self, names: tuple[str], weights: tuple[int],
		bg_indexes: tuple[int] = () ,
		colors: TableColors =
			TableColors('#5F5E61', '#DCDCDC', '#C0C0C0', '#0099cc')
		):
		"""confirm proper settings supplied

		:param names: column names
		:type names: tuple[str]
		:param weights: column weights summing to 100 percent
		:type weights: tuple[int]
		:param bg_indexes: which columnn indexes in a row require refresh for 
		bg updates, defaults to ()
		:type bg_indexes: tuple[int], optional
		:param colors: default colors for table, 
		defaults to TableColors('#5F5E61', '#DCDCDC', '#C0C0C0', '#0099cc')
		:type colors: TableColors, optional
		:raises ValueError: Incorrect table settings supplied.
		"""
		if not(sum(weights) == 100) or \
			not(len(names)==len(weights)) or \
			len(bg_indexes) > len(names):
			raise ValueError("Incorrect table settings supplied.")
		
		self.column_names = names
		self.column_weights = weights
		# not all widgets require bg update
		# indexes will be supplied by user
		self.bg_update_indexes = bg_indexes
		# default colors
		self.colors = colors
		self.geo = GeoChanging(0, 0) # internal reference to dimensions

	@property
	def current_bg(self) -> str:
		"""helper method for current background color assigned in table
		settings.

		:return: hex color string of current row color
		:rtype: str
		"""
		return self.colors.current