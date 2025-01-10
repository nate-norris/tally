"""
Response type for generating a new matplotlib plot. Contains common objects
when handling a new plot.

Created on 11 Dec 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import TYPE_CHECKING, List
if TYPE_CHECKING:
	from matplotlib.figure import Figure
	from matplotlib.axes import Axes

@dataclass
class PlotResponse:
	figure: Figure
	axes: Axes
	x_list: List[int] # list of column axes labels