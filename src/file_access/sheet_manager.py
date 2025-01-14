"""
Access to specific sheet dataframes. Will return appropriate dataframes
based off the calling AbsReportStrategy.

Created on 3 Dec 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations

from .sheet_settings import ReportSheet, EvaluationSheet, ReclassSheet, \
	YearBreakoutSheet, DodicsRequiredSheet, Dodic5YearPlanSheet, DodicCostsSheet
# comparison to caller in order to return proper dataframes
from report_strategy.cost import *
from report_strategy.dodics import *
from report_strategy.reclass import *
from report_strategy.report import *
from report_strategy.slp import *

from typing import TYPE_CHECKING
if TYPE_CHECKING:
	import pandas as pd
	from report_strategy import AbsReportStrategy

class StrategyToSheetManager:
	
	def __init__(self, master_path: str):
		""" initiate all dataframes that will be accessed by each strategy

		:param master_path: file path to metrics master
		:type master_path: str
		"""
		self._report_df: pd.DataFrame = ReportSheet(master_path).dataframe
		self._eval_df: pd.DataFrame = EvaluationSheet(master_path).dataframe
		self._reclass_df: pd.DataFrame = ReclassSheet(master_path).dataframe
		self._year_df: pd.DataFrame = YearBreakoutSheet(master_path).dataframe
		self._dodics0T_df: pd.DataFrame = \
			DodicsRequiredSheet(master_path).dataframe
		self._fiveyear_df: pd.DataFrame = \
			Dodic5YearPlanSheet(master_path).dataframe
		self._cost_df: pd.DataFrame = DodicCostsSheet(master_path).dataframe

	def getDataFramesByStrategy(self, strategy: AbsReportStrategy) -> \
		tuple[pd.DataFrame]:
		""" Returns tuple of pandas DataFrames depending on the arguments
		needed for the provided strategy.

		:param strategy: Specific strategy needing DataFrames
		:type strategy: AbsReportStrategy
		:return: all DataFrames for strategy arguments
		:rtype: tuple[pd.DataFrame]
		"""
		# strategy_type = type(strategy)
		#TODO once built out see if you want this or dict or other implementation
		#	possibly enum with strategy mapping
		if strategy is CostComparisonStrategy:
			return (self._eval_df, self._cost_df)
		elif strategy is ReclassServiceableStrategy or \
			strategy is ReclassMaintenanceStrategy or \
			strategy is ReclassServiceableMaintenanceStrategy or \
			strategy is ReclassAllStrategy:
			return (self._reclass_df, )	
		elif strategy is ReportNumberStrategy:
			return (self._report_df, self._fiveyear_df)
		else:
			return ()