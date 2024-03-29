"""
Dataclass containing settings for the table. To be supplied on table
initialization.

Created on 25 Mar 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from dataclasses import dataclass

from gui.table.colors import TableColors
from gui.table.geo_table import GeoChanging

@dataclass
class TableSettings:
	""" all table settings """
	column_names: tuple[str]
	column_weights: tuple[int]
	# not all widgets require bg update
	# indexes will be supplied by user
	bg_update_indexes: tuple[int] = ()
	# default colors
	colors: TableColors = \
		TableColors('#5F5E61', '#DCDCDC', '#C0C0C0', '#0099cc') 
	geo: GeoChanging = GeoChanging(0, 0) # internal reference to dimensions

	def __post_init__(self):
		""" determine proper initialization

		:raises ValueError: _description_
		"""
		if not(sum(self.column_weights) == 100) or \
			not(len(self.column_names)==len(self.column_weights)) or \
			len(self.bg_update_indexes) > len(self.column_names):
			raise ValueError("Incorrect settings supplied. Check indexes.")