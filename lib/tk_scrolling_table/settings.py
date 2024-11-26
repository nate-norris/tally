"""
Contains settings for the table. To be supplied on ScrollingTable
initialization.

Created on 25 Mar 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from ._data_colors import TableColors
from ._data_geotable import GeoChanging

class TableSettings:
	""" all table settings for ScrollingTable """
	__slots__ = ('column_names', 'column_weights', 'wrap_indexes', 'colors', 
		'geo')
	
	HEADER_HEIGHT = 30
	ROW_MIN_HEIGHT = 60 #NOTE override if min height differs TODO see if can dynamically set this
	ROW_PADDING = 2
	SCROLLER_WIDTH = 22

	def __init__(self, names: tuple[str], weights: tuple[int],
		colors: TableColors =
			TableColors('#5F5E61', '#DCDCDC', '#C0C0C0', '#0099cc'),
		wrap_indexes: tuple = ()
		):
		"""verify correct settings supplied.

		:param names: column names
		:type names: tuple[str]
		:param weights: column weights summing to 100 percent
		:type weights: tuple[int]
		:param colors: default colors for table, 
		defaults to TableColors('#5F5E61', '#DCDCDC', '#C0C0C0', '#0099cc')
		:type colors: TableColors, optional
		:param wrap_indexes: indexes expecting to apply wraplength to labels
			based off providing column weightings.
		:type wrap_indexes: tuple, optional
		:raises ValueError: Incorrect table settings supplied.
		"""

		if not(sum(weights) == 100) or \
			not(len(names)==len(weights)) or \
			any(index >= len(weights) or index < 0 for index in wrap_indexes):
			raise ValueError("Incorrect table settings supplied.")
		
		self.column_names = names
		self.column_weights = weights
		self.wrap_indexes = wrap_indexes
		# default colors
		self.colors = colors
		self.geo = GeoChanging(0, 0) # internal reference to dimensions