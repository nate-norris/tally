"""
Utility class for overwriting and ordering pandas DataFrames with the 
approved assessments list.

Created on 15 Jan 2025

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations

import pandas as pd

from typing import TYPE_CHECKING
if TYPE_CHECKING:
	import numpy as np

class ApprovedAssessments:
	TYPES_APPROVED = ("JST", "IST", "DM", "FMI", "SI", "AAT", "SAR", "HS", 
		"IA", "SSRA", "CO")
	OVERWRITE = "Ro/SLP"

	@staticmethod
	def overwriteNotApprovedAssessments(series: pd.Series) -> pd.Series:
		"""Given a pandas DataFrame Series iterate and overwrite any 
		assessments that are not recognized with the default 'Ro/SLP'

		:param series: The Series with strings of assessments
		:type series: pd.Series
		:return: The modified Series with any non recognized assessments
		containing the default value.
		:rtype: pd.Series a
		"""
		return series.apply(lambda x: x if x in 
			ApprovedAssessments.TYPES_APPROVED else 
			ApprovedAssessments.OVERWRITE)
	
	@staticmethod
	def getOrderedUniqueAssessments(search_series: tuple[pd.Series]) -> list:
		""" For all series passed the expected assessment types will be 
		properly ordered.

		:param search_series: All series where the values are assessment strings
		:type search_series: tuple[pd.Series]
		:return: Unique list of assessments in order
		:rtype: list
		"""

		all_ordered_assessments = (ApprovedAssessments.OVERWRITE,) + \
			ApprovedAssessments.TYPES_APPROVED
		unique_values: np.ndarray = pd.concat(search_series).unique()
		sorted_unique_values = [val for val in all_ordered_assessments \
			if val in unique_values]

		return sorted_unique_values