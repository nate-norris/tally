"""
Event object for binding to widgets. Sequence will depend on which widget is
being binded and func will ordinarily be used with partial or lambda functions

Created on 25 Mar 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from dataclasses import dataclass

from ._type_sequence import TK_SEQUENCES

@dataclass
class EventBinding:
	""" bind widgets to events """
	sequence: 'str'
	func: function

	def __post_init__(self):
		if not self.sequence in TK_SEQUENCES:
			raise ValueError('Incorrect tkinter sequence supplied')