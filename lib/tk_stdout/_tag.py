"""
Dataclass containing tag details for widget configuration

Created on 7 Oct 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from dataclasses import dataclass

@dataclass
class _Tag: 
	name: str # upper case tag
	color: str # color string (hex or tcl)
	
	def __post_init__(self):
		""" setup for dataclass after init """
		self.name = self.name.upper() # ensure upper case tags