"""
Provides pandas DataFrame for primary report breakout in metrics master
excel sheet. Inherits from ExcelDataFrame that handles primary DataFrame
creation and additional processing logic.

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

class ReportSheet(ExcelDataFrame):
	SHEET: str = "Report"
	COLUMNS: tuple = ("Year", "ID_report", "DODIC(s)", "Description", 
				  "Type", "Phase", "Due", "Published/Executed")
	DROP: list = ["FY_main",] #TODO just get rid of column in the excel list
	SORT: list = ["Year", "Type"]
	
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
		#remove empty rows (identify by FY nan)
		df = df[(df["Year"].notna())]

		return df