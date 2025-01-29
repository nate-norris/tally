
"""
Utility class for ordering of service life projection (SLP) evaluations. 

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

class EvaluationDecisions:

	ORDERED_EVALS: tuple = ("Establish", "Extend", "Retain", "Reduce", "Revoke"
		, "Inconclusive")
	PRIORITY: tuple = ("Establish", "Extend")

	@staticmethod
	def getOrderedUniqueEvaluations(search_series: tuple[pd.Series]) -> list:
		""" For all series passed the expected assessment types will be 
		properly ordered.

		:param search_series: All series where the values are evaluation 
			strings
		:type search_series: tuple[pd.Series]
		:return: Unique list of evaluations in order
		:rtype: list
		"""
		# all unique SLP decisions that have occured
		unique_values: np.ndarray = pd.concat(search_series).unique()
		# SLP decisions placed in proper order
		sorted_unique_values = [val for val in \
			EvaluationDecisions.ORDERED_EVALS if val in unique_values]

		return sorted_unique_values
	
	@staticmethod
	def getPrioritizedEvaluationIndexes(evaluation_series: pd.Series) -> list[bool]:
		"""Get a list corresponding to the same length and indexes as the
		passed Series that states whether each evaluation is prioritized or not.

		:param evaluations: All evaluations that are being confirmed if priority
		:type evaluation_series: pd.Series
		:return: List containing if each evaluatoin is prioritized or not.
		:rtype: list[bool]
		"""
		evaluations: list = evaluation_series.to_list()
		priority: list = [x in EvaluationDecisions.PRIORITY for x in evaluations]
		return priority