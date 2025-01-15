"""
Provides pandas DataFrame for reclassification of DODICs by individual 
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

class ReclassSheet(ExcelDataFrame):
	SHEET: str = "Reclass"
	COLUMNS: tuple = ("Year", "ID", "DODIC", "Cost", 
		"Cost_Manual", "Initial_CC", "Recommended_CC", "Assets_Affected", 
		"Description")
	DROP: list = ["Description", "FY2_rcl"] #TODO remove FY2_rcl from sheet
	SORT: list = ["Year", "ID"]
	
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
		df = df[(df['Year'].notna())]
		# in case assets were calculated from percentage and resulted in
		# 	a float convert to int
		df["Assets_Affected"] = df["Assets_Affected"].astype(int)

		return df