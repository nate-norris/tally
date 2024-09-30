"""
Collection of excel sheet layout constants used for metrics calculations.
All inherit from abstract class ExcelDataFrame that handles dataframe creation
See file_access.excel_df for handling of the files

Created on 16 Jan 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from typing import TYPE_CHECKING
from file_access.excel_df import ExcelDataFrame

if TYPE_CHECKING:
	pass

import pandas as pd

class Report(ExcelDataFrame):
	###########################################################################
	# Excel sheet displaying each unique report, DODICs covered (may be 	  #
	#		listed but not evaluated), and designated year label based off	  #
	#		due date.														  #
	###########################################################################
	SHEET: str = 'Report'
	COLUMNS: tuple = ('Year','ID_report','DODIC(s)','Description', \
			'Type', 'Phase', 'Due', 'Published/Executed')
	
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
		#remove first and last not needed rows and empty rows (identify by FY nan)
		df = df[
			(df['ID_report' != ExcelDataFrame.FIRST_ID]) & \
			(df['ID_report'] != ExcelDataFrame.LAST_ID) & \
			(df['Year'].notna())
		]
		#df['FY_main'] = df['FY_main'].astype(int)
		#TODO remove FY2_main
		return df

class Evaluation(ExcelDataFrame):
	###########################################################################
	# Excel sheet displaying evaluations with data for the purpose of metrics #
	#	on Ro, SLP decisions, asset evaluations, and cost savings.		 	  #
	###########################################################################
	SHEET: str = 'Evaluation'
	COLUMNS: tuple = ('Year_indv', 'ID_indv', 'DODIC', 'Strata', \
			'Serialized', 'Cost_indv', 'Serviceable_Assets', 'Total_Assets', \
			'Ro', 'Ro_Placement', 'SLP_Initial', 'SLP_Evaluation', 'SLP', \
			'SLP_Saved','Planned_0T_Samples', 'Tested_Samples', \
			'Sufficient_Samples')
	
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
		#remove first and last not needed rows and empty rows (identify by FY nan)
		df = df[
			(df['ID_indv' != ExcelDataFrame.FIRST_ID]) & \
			(df['ID_indv'] != ExcelDataFrame.LAST_ID) & \
			(df['Year_indv'].notna())
		]
		#df['FY_indv'] = df['FY_indv'].astype(int)
		#TODO remove FY2_indv
		return df
	
class Reclass(ExcelDataFrame):
	###########################################################################
	# Excel sheet displaying reclass decisions that have been specified as an #
	#	effect of AS decisions.												  #
	###########################################################################
	SHEET: str = 'Reclass'
	COLUMNS: tuple = ('Year_rcl', 'ID_rcl', 'DODIC_rcl', 'Cost_rcl', \
		'Cost2_rcl', 'Initial_CC', 'Recommended_CC', 'Assets_Affected', \
		'Description')
	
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
		#remove first and last not needed rows and empty rows (identify by FY nan)
		df = df[
			(df['ID_rcl' != ExcelDataFrame.FIRST_ID]) & \
			(df['ID_rcl'] != ExcelDataFrame.LAST_ID) & \
			(df['Year_rcl'].notna())
		]

		#self._reclass['FY_rcl'] = self._reclass['FY_rcl'].astype(int)
		#TODO remove FY2_rcl
		return df

class YearBreakout(ExcelDataFrame):
	###########################################################################
	# Excel sheet constants for funding and year 'label' for specific date    #
	#	ranges.	  															  #
	# Transition from FY to combined FY/CY made this sheet a requirement for  #
	#    report, eval, reclass, and outlook alignment by year.				  #
	###########################################################################
	SHEET: str = 'Year_Breakout'
	COLUMNS: tuple = ('Label', 'Origin_Date', 'End_Date', 'Funding')

class DodicsRequired(ExcelDataFrame):
	###########################################################################
	# Excel sheet containing DODICs as required by 0T. Metrics compare		  #
	#	evaluated dodics against total goal for the USMC.					  #
	###########################################################################
	SHEET: str = 'DODICs_Required'
	COLUMNS: tuple = ('DODIC',)

class CorpADC(ExcelDataFrame):
	###########################################################################
	# Excel sheet containing Ammunition Data Cards for any given DODIC as	  #
	#	hosted by CORP. MHP does not align correctly to this structure.		  #
	###########################################################################
	SHEET: str = 'EndItemLots'
	COLUMNS: tuple = ('DODIC', 'NSN/FRN', 'SHORT NOMENCLATURE', \
		'LOT NUMBER', 'NET QUANTITY', 'DATE COMPLETED')
	
class CorpArchive(ExcelDataFrame):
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

class ESEDAgeChart(ExcelDataFrame):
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