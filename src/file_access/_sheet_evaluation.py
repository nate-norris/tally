"""
Provides pandas DataFrame for individual DODIC evaluations within each
report in metrics master excel sheet. Inherits from ExcelDataFrame that 
handles primary DataFrame creation and additional processing logic.

Created on 15 Jan 2025

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations

from file_access._excel_df import ExcelDataFrame

from typing import TYPE_CHECKING
if TYPE_CHECKING:
	import pandas as pd

class EvaluationSheet(ExcelDataFrame):
	SHEET: str = "Evaluation"
	COLUMNS: tuple = ("Year_indv", "ID_indv", "DODIC", "Strata", 
		"Serialized", "Cost_indv", "Serviceable_Assets", "Total_Assets", 
		"Ro", "Ro_Placement", "SLP_Initial", "SLP_Evaluation", "SLP", 
		"SLP_Saved", "Planned_0T_Samples", "Tested_Samples", 
		"Sufficient_Samples")
	SORT: list = ["DODIC", "Year_indv"]
	DROP: list = ["FY_indv",] #TODO just get rid of column in the excel list
	
	@staticmethod
	def _cleanup(df: pd.DataFrame) -> pd.DataFrame:
		"""ABSTRACT METHOD
		internal to class method used to clean dataframes as needed for
		each excel sheet. Examples can include... data cleanup, column
		renaming, filtering data, or adding columns with default values.

		:param df: dataframe to be cleaned before providing to caller
		:type df: pd.DataFrame
		:return: cleaned dataframe
		:rtype: pd.DataFrame
		"""
		df = df[(df["Year_indv"].notna())]
		return df