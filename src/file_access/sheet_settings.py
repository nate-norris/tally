"""
Collection of excel sheet layout constants used for metrics calculations.
All inherit from abstract class ExcelDataFrame that handles dataframe creation.
Individual sheets have specific DataFrame handling for report handling.
See ExcelDataFrame for handling of the files

Created on 16 Jan 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations

import pandas as pd
from file_access._excel_df import ExcelDataFrame

"""
TODO
see if year needs to be cast as int
no need to create FY/CY since already have. may need to generate a 2014 column
getSplitFyMain should not be needed since I can already filter by label
getTestsAndDodicsByFy will probably need to be implemented. Will be shared info between two sheets. May add a column to primary sheet for this
"""

class ReportSheet(ExcelDataFrame):
	""" Primary report information under metrics_master under "Report" tab. """
	SHEET: str = "Report"
	COLUMNS: tuple = ("Year", "ID_report", "DODIC(s)", "Description", 
				  "Type", "Phase", "Due", "Published/Executed")
	DROP: list = ["FY_main",] #TODO just get rid of column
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
		#df['FY2_main'] = df['FY_main'].astype(int)
		#TODO find a way to access without this alternate int column
		return df

class EvaluationSheet(ExcelDataFrame):
	""" Individual SLP/Ro evaluations under metrics_master under "Evaluation" 
	tab. 
	"""
	SHEET: str = "Evaluation"
	COLUMNS: tuple = ("Year_indv", "ID_indv", "DODIC", "Strata", 
		"Serialized", "Cost_indv", "Serviceable_Assets", "Total_Assets", 
		"Ro", "Ro_Placement", "SLP_Initial", "SLP_Evaluation", "SLP", 
		"SLP_Saved", "Planned_0T_Samples", "Tested_Samples", 
		"Sufficient_Samples")
	SORT: list = ["DODIC", "Year_indv"]
	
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
		#df['FY_indv'] = df['FY_indv'].astype(int)
		#TODO remove FY2_indv
		return df
	
class ReclassSheet(ExcelDataFrame):
	""" Individual Reclassifications evaluations under metrics_master under
	"Reclass" tab.
	"""
	SHEET: str = "Reclass"
	COLUMNS: tuple = ("Year", "ID", "DODIC", "Cost", 
		"Cost_Manual", "Initial_CC", "Recommended_CC", "Assets_Affected", 
		"Description")
	DROP: list = ["Description", ] #TODO ensure works
	# SORT: list = ["Year", "DODIC"]
	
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
		#self._reclass['FY_rcl'] = self._reclass['FY_rcl'].astype(int)
		#TODO remove FY2_rcl
		return df

class YearBreakoutSheet(ExcelDataFrame):
	""" Start and end dates for FY/CY years and funding applied. """
	SHEET: str = "Year_Breakout"
	COLUMNS: tuple = ("Label", "Origin_Date", "End_Date", "Funding")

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
		return df

class DodicsRequiredSheet(ExcelDataFrame):
	""" 0T required DODICs to compare evaluated DODICs against total goal for
	the USMC.
	"""
	SHEET: str = "DODICs_Required"
	COLUMNS: tuple = ("DODIC",)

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
		return df

class Dodic5YearPlanSheet(ExcelDataFrame):
	""" Planned assessments from originating year and the year the assessment
	should finish execution.
	"""
	SHEET: str = "5Year_Plan"
	COLUMNS: tuple = ("Year", "Test_Type", "Planned_DODICs", "Funded", 
		"Reporting_Year")
	TEST_TYPES_APPROVED = ("JST", "IST", "DM", "FMI", "SI", "AAT", "SAR", "HS", 
		"IA", "SSRA", "CO")
	OVERWRITE_TEST = "Ro/SLP"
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
		df["Test_Type"] = df["Test_Type"].apply(lambda x: 
			x if x in Dodic5YearPlanSheet.TEST_TYPES_APPROVED 
			else Dodic5YearPlanSheet.OVERWRITE_TEST)
		return df
	
class DodicCostsSheet(ExcelDataFrame):
	"""Last saved costs as defined by 0T """
	SHEET: str = "DODIC_Costs"
	COLUMNS: tuple = ("DODIC", "Price")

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
		return df

class CorpADCSheet(ExcelDataFrame):
	###########################################################################
	# Excel sheet containing Ammunition Data Cards for any given DODIC as	  #
	#	hosted by CORP. MHP does not align correctly to this structure.		  #
	###########################################################################
	SHEET: str = 'EndItemLots'
	COLUMNS: tuple = ('DODIC', 'NSN/FRN', 'SHORT NOMENCLATURE', \
		'LOT NUMBER', 'NET QUANTITY', 'DATE COMPLETED')
	
class CorpArchiveSheet(ExcelDataFrame):
	###########################################################################
	# Excel sheet containing data similar to ESED age charts:	  			  #
	#	- data on age and quantity of a DODIC by storage activity and lot.	  #
	# Used when searching DODIC assets at a specific point in time.			  #
	###########################################################################
	SHEET: str = 'Sheet1'
	COLUMNS: tuple = ('DODIC', 'Rpt NSN', 'NSN', 'Cog', 'Rpt Lot',	\
		'Lot', 'CC', 'Qty', 'DLSCog0TCondCode', 'Activity', \
		'DODAAC', 'Rec Source', 'Rec Date', 'Defect Code', \
		'ESEDLoadDate')
	
	''' NOTE NOT IMPLEMENTED: columns for corp WWI
	COLUMNS = ('ReportedDODIC', 'DODIC', 'Rpt NSN', 'NSN', \
		'Cog', 'Rpt Lot', 'Lot', 'Serialized', 'Manufacture Year', \
		'Start Date', 'CC',	'Qty', 'DLS CC', 'DLSCog0TNar', \
		'DLSCog0TRecmCondCode', 'DLSCog0TClearedForOF', \
		'DLSCog0TRecmClearForOF', \
		'DLSCog0TRemarks', 'State', 'PO', 'Activity', 'DODAAC', \
		'RIC', 'Region', 'Rec Source', 'Rec Date', 'Nomenclature', \
		'Unit Issue	Price', 'Defect Code', 'WWILoadDate')
	'''

class ESEDAgeChartSheet(ExcelDataFrame):
	###########################################################################
	# Excel sheet containing data on age and quantity of a DODIC by storage	  #
	#	activity and lot.													  #
	###########################################################################
	SHEET: str = 'RawData'
	COLUMNS: tuple = ('Storage Activity', 'Reported DODIC', 'DODIC', \
		'Reported NSN', 'NSN', 'Cog', 'Reported Lot', 'Lot', 'SLP Date',\
		'Age (years)', 'Condition Code', 'Quantity', 'DLS Cog 0T CondCode',	\
		'DLS Cog 0T Nar', 'DLS Cog 0T Recm CondCode', 
		'DLS Cog 0T Cleared For OF', 'DLS Cog 0T Recm Clear For OF', \
		'DLS Cog 0T Remarks', 'State', 'PO', 'DODAAC', 'RIC', 'Region', \
		'Record Source', 'Record Date', 'Nomenclature', 'UnitIssue', \
		'Price', 'Defect Code', 'MCPD Load Date')