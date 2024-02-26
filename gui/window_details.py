"""
Tuple containing width and height for screen purposes.

Created on 26 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""

from typing import NamedTuple
from gui.geo import Geo
from gui.weights import Weights
from ttkthemes import ThemedTk

class WindowDetails(NamedTuple):
	root: ThemedTk
	geo: Geo
	weights: Weights