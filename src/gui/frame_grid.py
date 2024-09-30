"""
NamedTuple containing grid.

Created on 26 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""

from typing import NamedTuple

class FrameGrid(NamedTuple):
	row: int = 0
	column: int = 0
	row_span: int = 1
	column_span: int = 1