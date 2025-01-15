"""
Provides pandas DataFrame for all planned assessments that will occurr in 
metrics master excel sheet. Pulls approved assessment types from 
file_access.ApprovedAssessments utility class. Inherits from ExcelDataFrame 
that handles primary DataFrame creation and additional processing logic.

Created on 15 Jan 2025

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations

import pandas as pd

from ._excel_df import ExcelDataFrame
from .approved_assessments import ApprovedAssessments

class Dodic5YearPlanSheet(ExcelDataFrame):
	SHEET: str = "5Year_Plan"
	COLUMNS: tuple = ("Year", "Test_Type", "Planned_DODICs", "Funded", 
		"Reporting_Year")
	SORT: list = ["Year", "Reporting_Year"]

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
		# create bool for is funded column
		with pd.option_context("future.no_silent_downcasting", True):
			df["Funded"] = df["Funded"].astype(str)\
				.replace({"YES": True, "NO": False}).astype(bool)
		# convert comma delimited DODIC string to list
		df["Planned_DODICs"] = df["Planned_DODICs"].apply(lambda x: 
			[item.strip() for item in x.split(",")])
		# swap Ro/SLP for non recognized test types
		df["Test_Type"] = ApprovedAssessments.\
			overwriteNotApprovedAssessments(df["Test_Type"])
		return df