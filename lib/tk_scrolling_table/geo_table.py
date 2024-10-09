"""
Dataclass containing width and height for changing screen purposes.

Created on 25 Mar 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from dataclasses import dataclass

@dataclass
class GeoChanging:
	""" changng window geo """
	width: int
	height: int