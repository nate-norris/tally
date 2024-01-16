"""
Collection of excel sheet layout constants used for metrics calculations.
Use of Enum for immutable sheet and column data.
See TODO for extending for use of handling sheet data.

Created on 16 Jan 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from enum import Enum

class Report(Enum):
	###########################################################################
	# Excel sheet displaying each unique report, DODICs covered (may be 	  #
	#		listed but not evaluated), and designated year label based off	  #
	#		due date.														  #
	###########################################################################
	SHEET: str = "Report"
	COLUMNS: list = ["Year","ID_report","DODIC(s)","Description", \
            "Type","Phase","Due","Published/Executed"]

class Evaluation(Enum):
	###########################################################################
	# Excel sheet displaying evaluations with data for the purpose of metrics #
	#	on Ro, SLP decisions, asset evaluations, and cost savings.		 	  #
	###########################################################################
	SHEET: str = "Evaluation"
	COLUMNS: list = ['Label', 'Origin_Date', 'End_Date', 'Funding']

class YearBreakout(Enum):
	###########################################################################
	# Excel sheet constants for funding and year "label" for specific date    #
	#	ranges.	  															  #
	# Transition from FY to combined FY/CY made this sheet a requirement for  #
	#    report, eval, reclass, and outlook alignment by year.				  #
	###########################################################################
	SHEET: str = "Year_Breakout"
	COLUMNS: list = ['Label', 'Origin_Date', 'End_Date', 'Funding']


#TODO proc help corp excel sheet descriptions
'''
    INDV_COLUMNS = ["FY_indv","ID_indv","DODIC","Strata","Component", \
            "Serialized","Cost_indv","Serviceable_Assets","Total_Assets","Ro","Ro_Placement","SLP_Initial",\
            "SLP_Evaluation","SLP_Saved","Planned_0T_Samples","Tested_Samples","Sufficient_Samples"]
    RECLASS_COLUMNS = ["ID_rcl","DODIC_rcl","Cost_rcl","Cost2_rcl", \
            "Initial_CC","Recommended_CC","Assets_Affected","Description"]

REPORT_PRESET_COLUMNS = ["ID", "Report_Title", "Report_Description", "Start_FY", "End_FY", "Include"]


# column labels for corp archive
	# after initial drop: DODIC, NSN, Cog, Lot, CC, Qty, DLSCog0TCondCode, 
	# 		Activity, Rec Date
	COLUMNS = ['DODIC', 'Rpt NSN', 'NSN', 'Cog', 'Rpt Lot',	\
		'Lot', 'CC', 'Qty', 'DLSCog0TCondCode', 'Activity', \
		'DODAAC', 'Rec Source', 'Rec Date', 'Defect Code', \
		'ESEDLoadDate']
	# columns for corp WWI
	# NOTE NOT IMPLEMENTED
	COLUMNS2 = ["ReportedDODIC", "DODIC", "Rpt NSN", "NSN", \
		"Cog", "Rpt Lot", "Lot", "Serialized", "Manufacture Year", \
		"Start Date", "CC",	"Qty", "DLS CC", "DLSCog0TNar", \
		"DLSCog0TRecmCondCode", "DLSCog0TClearedForOF", "DLSCog0TRecmClearForOF", \
		"DLSCog0TRemarks", "State", "PO", "Activity", "DODAAC", \
		"RIC", "Region", "Rec Source", "Rec Date", "Nomenclature", \
		"Unit Issue	Price", "Defect Code", "WWILoadDate"]
'''