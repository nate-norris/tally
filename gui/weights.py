"""
Tuples containing row and column weightings as well as a helper method to
determine if valid weightings supplied.

Created on 26 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""

from typing import NamedTuple

class Weights(NamedTuple):
	""" row and column weightings sum to 100 """
	row: tuple # weights for rows
	column: tuple # weights for columns

	def isValid(self) -> bool:
		"""self is the member of enumeration

		:return: True if values sum to 100, False otherwise
		:rtype: bool
		"""
		return sum(self.row) == 100 and sum(self.column) == 100
	

class TableColumnWeights(NamedTuple):
	""" names and columns for table """
	names: tuple # names for each column
	column: tuple # weights for column

	def isValid(self) -> bool:
		"""self is the member of enumeration

		:return: True if values sum to 100 and column names align,
		False otherwise
		:rtype: bool
		"""
		return sum(self.column) == 100 and len(self.names)==len(self.column)