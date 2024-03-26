"""
User defined colors that are applied to the table. This includes the table
head, primary/alternate row colors, highlight selection, as well as the current
background color that the last row has been added as.

Created on 25 Mar 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from dataclasses import dataclass, field

@dataclass
class TableColors:
	header: str
	primary: str
	alternate: str
	highlight: str
	current: str = field(init=False) # current row color

	def __post_init__(self):
		""" initialize current row color """
		self.resetCurrent()

	def resetCurrent(self):
		""" set current to primary row color """
		self.current = self.primary

	def updateRowColor(self):
		""" update the current row color to either primary or alternate """
		if self.current == self.primary:
			self.current = self.alternate
		else:
			self.current = self.primary