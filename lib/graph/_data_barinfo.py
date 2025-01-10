# primary test imports
"""
Response for creating new BarContainers. The info contained will assist in
labeling the axes properly.

Created on 10 Jan 2025

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from typing import List
from dataclasses import dataclass
import numpy as np

@dataclass
class BarContainerInfo:
    bar_width: float
    column_sums:  np.ndarray
    column_indexes: List[np.float64]