"""
Accepted returned output object from strategy generate method.
The dataframe and figure will be used for excel and graph generation.

Created on 4 Dec 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from dataclasses import dataclass

from typing import TYPE_CHECKING, Optional, Union, List
if TYPE_CHECKING:
	import pandas as pd
	from matplotlib.figure import Figure

DataFrameOrDataFrames = Union[pd.DataFrame, List[pd.DataFrame]]
@dataclass
class StrategyOutput:
	dataframe: DataFrameOrDataFrames
	figure: Optional[Figure] = None