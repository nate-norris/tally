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