import openpyxl
import os
import datetime
from tkinter.filedialog import askopenfilename
from tkinter import messagebox as tkMessageBox
import tkinter as tk
from tkinter import ttk as ttk
import re

import pandas as pd
import numpy as np

from gui_customization import GuiColors, GuiFonts



	


class ProcurementHelpModal(object):
	#############################################################################
	# Calculated cost saved on assets whose slp decision on them resulted in an	#
	#	establish or extend. Requires excel file from CORP to be provided which	#
	# 	contains info on each lot. Serviceable assets will not be similiar to	#
	#	what is shown in age charts since this filters out results and age 		#
	#	charts do not.															#
	#																			#
	# SCENARIOS -------------------------------------------------------------	#
	# -----------------------------------------------------------------------	#
	# the following assets are determined by functionality, assume provided 	#
	# 	correctly for the calculation											#
	# assets are always serviceable (A,B,C,D,N)									#
	# 'specific_assets' = these are taken by DODIC one Lot/Activity/CC 			#
	# 	reporting at a time														#
	# 'all_assets' = these are all assets that existed at time as 'claimed' 	#
	# 	(issue here) by age charts												#
	#																			#
	# YOU HAVE ASSETS WITH NO PREVIOUS SLP (Establish)							#
	# for assets whose age < slp:												#
	# 	fake_prev_slp = establish_slp - (establish_slp*.2)						#
	# 	saved = (unit_cost / fake_prev_slp) * (slp - fake_prev_slp) 			# 
	# 		* specific_assets													#
	# for assets whose age >= slp:												#
	# 	no calculation # these assets will be lost								#
	#																			#
	#																			#
	#																			#
	# YOU HAVE ASSETS WITH PREVIOUS SLP (Extend)								#
	# for assets whose age is <= than previous slp:								#
	#	old slp used for cost per year 											#
	# 	saved = (unit_cost / old_slp) * (slp_new - slp_old) * specific_assets 	#
	# for assets whose age is > slp_old and <= slp_new: 						#
	# 	(assets would have dropped off had extend not occured)					#
	# 	saved = specific_assets * unit_cost										#
	# for assets whose age is > slp_new:										#
	# 	no calculation # these assets will be lost								#
	#																			#
	#############################################################################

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
	# columns for ESED age charts
	# after inital drop: Storage Activity, DODIC, NSN, Cog, Lot, Age (years), 
	# 		Condition Code, Quantity, DLS Cog 0T CondCode, Record Date
	COLUMNS_AGE_CHARTS = ["Storage Activity", "Reported DODIC", "DODIC", \
		"Reported NSN", "NSN", "Cog", "Reported Lot", "Lot", "SLP Date",\
		"Age (years)", "Condition Code", "Quantity", "DLS Cog 0T CondCode",	\
		"DLS Cog 0T Nar", "DLS Cog 0T Recm CondCode", "DLS Cog 0T Cleared For OF", \
		"DLS Cog 0T Recm Clear For OF", "DLS Cog 0T Remarks", "State", "PO", \
		"DODAAC", "RIC", "Region", "Record Source", "Record Date", \
		"Nomenclature", "UnitIssue", "Price", "Defect Code", "MCPD Load Date"]

	COLUMNS_ADC = ['DODIC', 'NSN/FRN', 'SHORT NOMENCLATURE', \
		'LOT NUMBER', 'NET QUANTITY', 'DATE COMPLETED'] # short nomenclautre, net quantity
		# ['Lot Number', 'DODIC', 'NSN/FRN', 'Noun', 'Model', 'LATR', 'Status', 'Weapon System', 'Serial Numbers'] 
	COLUMNS_MAIN = ['Published/Executed', 'ID', 'DODIC', 'Strata', 'Cost', 'SLP_Old', 'SLP_New']
	
	# month lot alpha codes
	ALPHA_CODE = {'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5, 'F': 6, 'G': 7, 'H': 8, \
		'J': 9, 'K': 10, 'L': 11, 'M': 12}
	# average expected increase to use with establish (no previous slp as reference)
	AVG_ESTABLISH_EXTENSION = .2 #.18694 calculated avg increase of all extensions

	def __init__(self, root):

		self.fonts = GuiFonts(root)

		self.top = tk.Toplevel(root)
		self.top.title('Procurement Calculator')
		geo_string = "{}x{}+{}+{}".format(700, 450, 200, 200)
		self.top.geometry(geo_string)
		self.top.resizable(False, False)
		self.top.attributes('-topmost', 'true')

		pd.set_option('display.max_rows', None)
		pd.set_option('display.max_columns', None)
		# file paths
		self._master_path = None
		self._archive_path = None #path to excel file
		self._agechart_path = None #path to age chart excel file
		self._adc_path = None # path to adc excel file
		# dataframes
		self.master_df = None
		self.calculating_df = None # dataframe either age chart or archive depending on selection
		self.archive_df = None #dataframe for archive
		self.agechart_df = None #dataframe for age chart
		self.adc_df = None #dataframe for adc
		# errors in determining age lots
		self.skipped_lots = list()
		
		self._makeGui()

	def _makeGui(self):
		''' populate gui '''

		f = tk.Frame(self.top, bg=GuiColors.DARK_GREY)
		f.pack(fill=tk.BOTH, expand=True)
		f00 = tk.Frame(f, bg=GuiColors.DARK_GREY)
		f00.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
		f00.grid_columnconfigure(0, weight=1, pad=0, uniform='column')
		f00.grid_rowconfigure(0, weight=10, pad=0, uniform='row')
		f00.grid_rowconfigure(1, weight=15, pad=0, uniform='row')
		f00.grid_rowconfigure(2, weight=30, pad=0, uniform='row')
		f00.grid_rowconfigure(3, weight=25, pad=0, uniform='row')
		f00.grid_rowconfigure(4, weight=20, pad=0, uniform='row')
		f00.grid_propagate(False)
		
		# current age charts or archive used?
		f_determine = tk.Frame(f00, bg=GuiColors.DARK_GREY, bd=5, pady=2, highlightbackground='white', highlightthickness=2)
		f_determine.grid(row=0, column=0, sticky='nsew')
		self.is_current_used = tk.BooleanVar(value=True) #using current age charts and not archive
		tk.Label(f_determine, text='Current (Age Charts)', font=self.fonts.FONT12B, fg=GuiColors.WHITE, bg=GuiColors.DARK_GREY).pack(side=tk.LEFT)
		tk.Radiobutton(f_determine, text='', variable=self.is_current_used, value=True, \
			command=self._currentOrArchiveHit, bg=GuiColors.DARK_GREY).pack(side=tk.LEFT)
		tk.Label(f_determine, text='Archive (CORP)', font=self.fonts.FONT12B, fg=GuiColors.WHITE, bg=GuiColors.DARK_GREY).pack(side=tk.LEFT)
		tk.Radiobutton(f_determine, text='', variable=self.is_current_used, value=False, \
			command=self._currentOrArchiveHit, bg=GuiColors.DARK_GREY).pack(side=tk.LEFT)

		# auto or manual entry for calculation
		f1 = tk.Frame(f00, bg=GuiColors.DARK_GREY, bd=5, pady=2, highlightbackground='white', highlightthickness=2)
		f1.grid(row=1, column=0, sticky='nsew')
		# upload of required files
		file_frame = tk.Frame(f1, bg=GuiColors.DARK_GREY)
		file_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
		file_frame.grid_rowconfigure(0, weight=50, pad=0, uniform='row')
		file_frame.grid_rowconfigure(1, weight=50, pad=0, uniform='row')
		file_frame.grid_columnconfigure(0, weight=33, pad=0, uniform='column')
		file_frame.grid_columnconfigure(1, weight=33, pad=0, uniform='column')
		file_frame.grid_columnconfigure(2, weight=33, pad=0, uniform='column')
		file_frame.grid_propagate(False)
		# buttons to select files
		self.agechart_button = tk.Button(file_frame, text='AgeChart', command=self.setAgeChart, \
			bg=GuiColors.AMBER, fg=GuiColors.WHITE, font=self.fonts.FONT12B)
		self.agechart_button.grid(row=0, column=0)
		self.archive_button = tk.Button(file_frame, text='Archive', command=self.setArchive, \
			bg=GuiColors.AMBER, fg=GuiColors.WHITE, font=self.fonts.FONT12B)
		self.archive_button.grid(row=0, column=1)
		self.archive_button.configure(state=tk.DISABLED)
		tk.Button(file_frame, text='ADC', command=self.setAdc, \
			bg=GuiColors.AMBER, fg=GuiColors.WHITE, font=self.fonts.FONT12B)\
			.grid(row=0, column=2)
		# display file names
		self.agechart_val = tk.StringVar(value='')
		self.archive_val = tk.StringVar(value='')
		self.adc_val = tk.StringVar(value='')
		tk.Label(file_frame, textvariable=self.agechart_val, bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT11B).grid(row=1, column=0)
		tk.Label(file_frame, textvariable=self.archive_val, bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT11B).grid(row=1, column=1)
		tk.Label(file_frame, textvariable=self.adc_val, bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT11B).grid(row=1, column=2)

		# automatic data pull entries
		auto_frame = tk.Frame(f00, bg=GuiColors.DARK_GREY, bd=5, pady=2, highlightbackground='white', highlightthickness=2)
		auto_frame.grid(row=2, column=0, sticky='nsew', pady=(15,0))
		auto_frame.grid_rowconfigure(0, weight=25, pad=0, uniform='row')
		auto_frame.grid_rowconfigure(1, weight=25, pad=0, uniform='row')
		auto_frame.grid_rowconfigure(2, weight=25, pad=0, uniform='row')
		auto_frame.grid_rowconfigure(3, weight=25, pad=0, uniform='row')
		auto_frame.grid_columnconfigure(0, weight=30, pad=0, uniform='column')
		auto_frame.grid_columnconfigure(1, weight=15, pad=0, uniform='column')
		auto_frame.grid_columnconfigure(2, weight=40, pad=0, uniform='column')
		auto_frame.grid_columnconfigure(3, weight=15, pad=0, uniform='column')
		auto_frame.grid_propagate(False)

		# select if using master to update parameters
		self.auto_man = tk.BooleanVar(value=True)
		auto_frame1 = tk.Frame(auto_frame, bg=GuiColors.DARK_GREY)
		auto_frame1.grid(row=0, column=0, sticky="nsew")
		tk.Label(auto_frame1, text='Auto', font=self.fonts.FONT12B, fg=GuiColors.WHITE, bg=GuiColors.DARK_GREY).pack(side=tk.LEFT)
		tk.Radiobutton(auto_frame1, text='', variable=self.auto_man, value=True, \
			command=self._autoHit, bg=GuiColors.DARK_GREY).pack(side=tk.LEFT)
		tk.Label(auto_frame1, text='Manual', font=self.fonts.FONT12B, fg=GuiColors.WHITE, bg=GuiColors.DARK_GREY).pack(side=tk.LEFT)
		tk.Radiobutton(auto_frame1, text='', variable=self.auto_man, value=False, \
			command=self._autoHit, bg=GuiColors.DARK_GREY).pack(side=tk.LEFT)

		# upload master
		self.m_val = tk.StringVar(value='')
		self.m_button = tk.Button(auto_frame, text='Master', command=self.setMaster, \
			bg=GuiColors.GREY_BLUE, fg=GuiColors.WHITE, font=self.fonts.FONT12B)
		self.m_button.grid(row=1, column=0)
		tk.Label(auto_frame, textvariable=self.m_val, bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT11B).grid(row=1, column=1, columnspan=3)

		# headers
		tk.Label(auto_frame, text='Report', bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT11B).grid(row=2, column=0)
		tk.Label(auto_frame, text='DODIC', bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT11B).grid(row=2, column=1)
		tk.Label(auto_frame, text='Strata', bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT11B).grid(row=2, column=2)
		# report id
		self._report = tk.StringVar(value='')
		self._report.trace('w', lambda var, blank, trace_mode: self._updateStrataOptions())
		self.report_entry = tk.Entry(auto_frame, relief=tk.SUNKEN, width=10, justify=tk.CENTER, \
			font=self.fonts.FONT14, textvariable=self._report, bg=GuiColors.WHITE)
		self.report_entry.grid(row=3, column=0)
		# dodic
		self._dodic = tk.StringVar(value='')
		self._dodic.trace('w', lambda var, blank, trace_mode: self._dodicModified())
		self.dodic_entry = tk.Entry(auto_frame, relief=tk.SUNKEN, width=10, justify=tk.CENTER, \
			font=self.fonts.FONT14, textvariable=self._dodic, \
			bg=GuiColors.WHITE)
		self.dodic_entry.grid(row=3, column=1)
		#strata
		self._strata = tk.StringVar(value='NA')
		self.strata_frame = tk.Frame(auto_frame, bg=GuiColors.DARK_GREY)
		self.strata_frame.grid(row=3, column=2, sticky='ew')
		default = ['NA',]
		self.strata_menu = ttk.OptionMenu(self.strata_frame, self._strata, self._strata.get(), *default)
		self.strata_menu.pack(anchor=tk.CENTER, fill=tk.BOTH, padx=10)
		# update options
		self.update_button = tk.Button(auto_frame, text='update', command=self._populateOptions, \
			bg=GuiColors.GREY_BLUE, fg=GuiColors.WHITE, font=self.fonts.FONT12B)
		self.update_button.grid(row=3, column=3)

		# all user entries
		options_frame = tk.Frame(f00, bg=GuiColors.DARK_GREY, bd=5, pady=2, highlightbackground='white', highlightthickness=2)
		options_frame.grid(row=3, column=0, sticky='nsew', pady=(15,0))
		options_frame.grid_rowconfigure(0, weight=50, pad=0, uniform='row')
		options_frame.grid_rowconfigure(1, weight=50, pad=0, uniform='row')
		options_frame.grid_columnconfigure(0, weight=1, pad=0, uniform='column')
		options_frame.grid_propagate(False)

		opts1_frame = tk.Frame(options_frame, bg=GuiColors.DARK_GREY)
		opts1_frame.grid(row=0, column=0, sticky='nsew')
		opts1_frame.grid_rowconfigure(0, weight=50, pad=0, uniform='row')
		opts1_frame.grid_rowconfigure(1, weight=50, pad=0, uniform='row')
		opts1_frame.grid_columnconfigure(0, weight=25, pad=0, uniform='column')
		opts1_frame.grid_columnconfigure(1, weight=25, pad=0, uniform='column')
		opts1_frame.grid_columnconfigure(2, weight=25, pad=0, uniform='column')
		opts1_frame.grid_columnconfigure(3, weight=25, pad=0, uniform='column')
		opts1_frame.grid_propagate(False)
		# headers
		tk.Label(opts1_frame, text='SLP Old', bg=GuiColors.DARK_GREY, fg=GuiColors.WHITE, \
			font=self.fonts.FONT11B).grid(row=0, column=0)
		tk.Label(opts1_frame, text='SLP New', bg=GuiColors.DARK_GREY, fg=GuiColors.WHITE, \
			font=self.fonts.FONT11B).grid(row=0, column=1)
		tk.Label(opts1_frame, text='Cost', bg=GuiColors.DARK_GREY, fg=GuiColors.WHITE, \
			font=self.fonts.FONT11B).grid(row=0, column=2, padx=(20,0))
		# values
		self.old = tk.StringVar(value='')
		tk.Entry(opts1_frame, textvariable=self.old, font=self.fonts.FONT11B)\
			.grid(row=1, column=0, padx=5)
		self.new = tk.StringVar(value='')
		tk.Entry(opts1_frame, textvariable=self.new, font=self.fonts.FONT11B)\
			.grid(row=1, column=1, padx=5)
		self.cost = tk.StringVar(value='')
		tk.Entry(opts1_frame, textvariable=self.cost, font=self.fonts.FONT11B)\
			.grid(row=1, column=2, padx=(20,0))

		# date
		date_frame = tk.Frame(options_frame, bg=GuiColors.DARK_GREY)
		date_frame.grid(row=1, column=0, sticky='nsew')
		date_frame.grid_rowconfigure(0, weight=50, pad=0, uniform='row')
		date_frame.grid_rowconfigure(1, weight=50, pad=0, uniform='row')
		date_frame.grid_columnconfigure(0, weight=15, pad=0, uniform='column')
		date_frame.grid_columnconfigure(1, weight=15, pad=0, uniform='column')
		date_frame.grid_columnconfigure(2, weight=15, pad=0, uniform='column')
		date_frame.grid_columnconfigure(3, weight=55, pad=0, uniform='column')
		date_frame.grid_propagate(False)
		#headers
		tk.Label(date_frame, text='Month', bg=GuiColors.DARK_GREY, fg=GuiColors.WHITE, \
			font=self.fonts.FONT11B).grid(row=0, column=0, padx=5)
		tk.Label(date_frame, text='Day', bg=GuiColors.DARK_GREY, fg=GuiColors.WHITE, \
			font=self.fonts.FONT11B).grid(row=0, column=1, padx=5)
		tk.Label(date_frame, text='Year', bg=GuiColors.DARK_GREY, fg=GuiColors.WHITE, \
			font=self.fonts.FONT11B).grid(row=0, column=2, padx=5)
		now = datetime.datetime.now()
		self.month, self.day, self.year = tk.IntVar(value=now.month), \
			tk.IntVar(value=now.day), tk.IntVar(value=now.year)
		tk.Entry(date_frame, textvariable=self.month, font=self.fonts.FONT11B).grid(row=1, column=0, padx=5)
		tk.Entry(date_frame, textvariable=self.day, font=self.fonts.FONT11B).grid(row=1, column=1, padx=5)
		tk.Entry(date_frame, textvariable=self.year, font=self.fonts.FONT11B).grid(row=1, column=2, padx=5)

		calc_frame = tk.Frame(f00, bg=GuiColors.DARK_GREY)
		calc_frame.grid(row=4, column=0, sticky='nsew', pady=(5,0))
		calc_frame.grid_rowconfigure(0, weight=20, pad=0, uniform='row')
		calc_frame.grid_rowconfigure(1, weight=20, pad=0, uniform='row')
		calc_frame.grid_rowconfigure(2, weight=20, pad=0, uniform='row')
		calc_frame.grid_rowconfigure(3, weight=20, pad=0, uniform='row')
		calc_frame.grid_rowconfigure(4, weight=20, pad=0, uniform='row')
		calc_frame.grid_columnconfigure(0, weight=30, pad=0, uniform='column')
		calc_frame.grid_columnconfigure(1, weight=70, pad=0, uniform='column')
		calc_frame.grid_propagate(False)
		tk.Button(calc_frame, text='Calculate', command=self._calculate, \
			bg=GuiColors.AMBER, fg=GuiColors.WHITE, font=self.fonts.FONT12B) \
			.grid(row=0, column=0, rowspan=2)
		f01 = tk.Frame(calc_frame, bg=GuiColors.DARK_GREY)
		f01.grid(row=0, column=1, sticky='nsew')
		tk.Label(f01, text='Serviceable CC: ', bg=GuiColors.DARK_GREY, fg=GuiColors.WHITE, \
			font=self.fonts.FONT11B).pack(side=tk.LEFT)
		self.serviceable = tk.IntVar(value=0)
		tk.Entry(f01, textvariable=self.serviceable, fg=GuiColors.WHITE, \
			bd=0, state='readonly', font=self.fonts.FONT11B, readonlybackground=GuiColors.DARK_GREY) \
			.pack(side=tk.LEFT)

		f04 = tk.Frame(calc_frame, bg=GuiColors.DARK_GREY)
		f04.grid(row=1, column=1, sticky='nsew')
		tk.Label(f04, text='Serviceable 0T: ', bg=GuiColors.DARK_GREY, fg=GuiColors.WHITE, \
			font=self.fonts.FONT11B).pack(side=tk.LEFT)
		self.serviceable_0t = tk.IntVar(value=0)
		tk.Entry(f04, textvariable=self.serviceable_0t, fg=GuiColors.WHITE, \
			bd=0, state='readonly', font=self.fonts.FONT11B, readonlybackground=GuiColors.DARK_GREY) \
			.pack(side=tk.LEFT)
		
		f02 = tk.Frame(calc_frame, bg=GuiColors.DARK_GREY)
		f02.grid(row=2, column=1, sticky='nsew')
		tk.Label(f02, text='Total: ', bg=GuiColors.DARK_GREY, fg=GuiColors.WHITE, \
			font=self.fonts.FONT11B).pack(side=tk.LEFT)
		self.total = tk.IntVar(value=0)
		tk.Entry(f02, textvariable=self.total, fg=GuiColors.WHITE, \
			bd=0, state='readonly', font=self.fonts.FONT11B, readonlybackground=GuiColors.DARK_GREY) \
			.pack(side=tk.LEFT)

		f03 = tk.Frame(calc_frame, bg=GuiColors.DARK_GREY)
		f03.grid(row=3, column=1, sticky='nsew')
		tk.Label(f03, text='Saved CC: ', bg=GuiColors.DARK_GREY, fg=GuiColors.WHITE, \
			font=self.fonts.FONT11B).pack(side=tk.LEFT)
		self.saved = tk.StringVar(value='0.00')
		tk.Entry(f03, textvariable=self.saved, fg=GuiColors.WHITE, \
			bd=0, state='readonly', font=self.fonts.FONT11B, readonlybackground=GuiColors.DARK_GREY) \
			.pack(side=tk.LEFT)

		f04 = tk.Frame(calc_frame, bg=GuiColors.DARK_GREY)
		f04.grid(row=4, column=1, sticky='nsew')
		tk.Label(f04, text='Saved 0T: ', bg=GuiColors.DARK_GREY, fg=GuiColors.WHITE, \
			font=self.fonts.FONT11B).pack(side=tk.LEFT)
		self.saved_0t = tk.StringVar(value='0.00')
		tk.Entry(f04, textvariable=self.saved_0t, fg=GuiColors.WHITE, \
			bd=0, state='readonly', font=self.fonts.FONT11B, readonlybackground=GuiColors.DARK_GREY) \
			.pack(side=tk.LEFT)

	def _currentOrArchiveHit(self):
		''' user will use current age charts or CORP archive for reference
		does not affect ADC upload as backup data
		disable and enable/ set read only for specific widgets
		NOTE: specifying age chart or archive df will be done during calculation
		'''
		if self.is_current_used.get():
			# disable archive
			self.archive_button.configure(state=tk.DISABLED)
			self.agechart_button.configure(state=tk.NORMAL)
		else:
			#disable age chart
			self.archive_button.configure(state=tk.NORMAL)
			self.agechart_button.configure(state=tk.DISABLED)

	def _autoHit(self):
		''' auto or manual toggled for calculation 
		disable and enable/ set read only for specific widgets
		'''
		is_auto = self.auto_man.get()
		if is_auto:
			self.m_button.configure(state=tk.NORMAL)
			self.report_entry.configure(state=tk.NORMAL)
			self.dodic_entry.configure(state=tk.NORMAL)
			self.strata_menu.configure(state=tk.NORMAL)
			self.update_button.configure(state=tk.NORMAL)
		else:
			self.m_button.configure(state=tk.DISABLED)
			self.report_entry.configure(state=tk.DISABLED)
			self.dodic_entry.configure(state=tk.DISABLED)
			self.strata_menu.configure(state=tk.DISABLED)
			self.update_button.configure(state=tk.DISABLED)

	def _populateOptions(self):
		''' When user is ready to check for data by provided
		report, dodic and strata the retrieved values for slp old/new, cost
		and published/executed date will be overwritten.
		When no values are found an alert is displayed.
		'''
		report = self._report.get()
		dodic = self._dodic.get()
		strata = self._strata.get()

		# not filled out no possible match
		if report == '' or len(dodic) != 4:
			return

		try:
			# get options from row
			if strata == 'NA': # Nonetype in Strata
				series = self.master_df[(self.master_df['ID']==report) & \
					(self.master_df['DODIC']==dodic) & \
					(self.master_df['Strata'].isnull())].iloc[0]
			else: #strata has value
				series = self.master_df[(self.master_df['ID']==report) & \
					(self.master_df['DODIC']==dodic) & \
					(self.master_df['Strata']==strata)].iloc[0]

			# populate options
			time_stamp = series['Published/Executed']
			self.month.set(time_stamp.month)
			self.year.set(time_stamp.year)
			self.day.set(time_stamp.day)
			self.old.set('' if series['SLP_Old'] is None else series['SLP_Old'])
			self.new.set(series['SLP_New'])
			self.cost.set(format(series['Cost'], '.2f'))

		except Exception:
			tkMessageBox.showerror(title='Missing data', \
				message='No data for parameter. Please check metrics master.', parent=self.top)

	def _updateStrataOptions(self):
		''' retrieve any strata that is available and select as first option
		or modify back to NA selection 
		'''
		r = self._report.get()
		d = self._dodic.get()

		# no data yet for possible strata
		if len(d) < 4 or r == '' or self.master_df is None:
			# strata values selected but should be NA
			if self._strata.get() != 'NA':
				self.strata_menu.pack_forget()
				stratas = ['NA', ]
				self._strata.set(stratas[0])
				self.strata_menu = ttk.OptionMenu(self.strata_frame, self._strata, self._strata.get(), *stratas)
				self.strata_menu.pack(fill=tk.X, padx=10)
				self.top.update()
				self.top.update_idletasks()
			return

		# set strata values
		df = self.master_df[(self.master_df['ID'] == r) & (self.master_df['DODIC'] == d)]
		if not df.empty:
			self.strata_menu.pack_forget()
			stratas = df['Strata'].tolist()
			stratas = [x for x in stratas if x != None]
			if len(stratas) == 0:
				stratas = ['NA',]
			self._strata.set(stratas[0])
			self.strata_menu = ttk.OptionMenu(self.strata_frame, self._strata, self._strata.get(), *stratas)
			self.strata_menu.pack(fill=tk.X, padx=10)
			self.top.update()
			self.top.update_idletasks()		

	def _dodicModified(self):
		def verifyDodic():
			''' ensure user is not incorrectly entering dodic '''

			dodic = self._dodic.get().upper()
			length = len(dodic)
			
			r1 = re.compile(r'[A-Z]')
			r2 = re.compile(r'[A-Z]\w')
			r3 = re.compile(r'[A-Z]\w\w')
			r4 = re.compile(r'[A-Z]\w\w\w')

			result = None
			if(length == 1):
				result = r1.match(dodic)	
			elif(length == 2):
				result = r2.match(dodic)
			elif(length == 3):
				result = r3.match(dodic)
			elif(length == 4):
				result = r4.match(dodic)
			elif(length > 4):
				result = None

			if result == None and length > 0:
				dodic = dodic[:-1] #subtract what user has typed
			self._dodic.set(dodic)
			
		# ensure proper dodic entry
		verifyDodic()
		# attempt populate strata based off provided report and dodic
		self._updateStrataOptions()
	
	def _getLotDateTimeFromAdc(self, lot):
		''' get manufacturer date from lot based off manufacture date in 
		Ammo Data Card
		Precondition:
			ADC file must be uploaded for dodic
		Args:
			lot - (str) may not be properly formatted
				format based off MIL-STD1168A but should exist in ADC
		Returns:
			(datetime.datetime) if lot formatted correctly
			(None) otherwise
		'''
		# need adc dataframe
		if self.adc_df is None:
			return None


		for _, row_series in self.adc_df.iterrows():
			try:
				if row_series['Lot Number'] == lot:
					#TODO there is no longer DATE completed column in ADC
					m, d, y =  row_series['DATE COMPLETED'].split('/')
					return datetime.datetime(year=int(y), month=int(m), day=int(d))
			except Exception: # any errors in excel format
				continue
		return None # no match found

	@staticmethod
	def getLotDateTimeFromLot(lot, date=None):
		''' get manufacturer date from lot
		lots do not come with which century the lot was created in so it will be
			either inferred based off the current date or the supplied date will be used
			to provide a reference
		Args:
			lot - (str) may not be properly formatted
				format based off MIL-STD1168A
		Kwargs:
			date - (datetime.datetime) or (None)
			reference lot datetime based off provided date
			if None supplied the current year will be used as a reference for the correct
				century
		Returns:
			(datetime.datetime) if lot formatted correctly
			(None) otherwise
		'''
		
		# set reference year to determine century it should be in
		if date is None:
			_year = str(datetime.datetime.now().year)
		else:
			_year = str(date.year)

		century = int(_year[0:2])
		base = int(_year[2:])	
		try:

			i = re.search(r'\d\d', lot).start()
			year = int(lot[i:i+2]) 
			month = ProcurementHelpModal.ALPHA_CODE[lot[i+2:i+3]]
			
			# assume in previous century if manufactured after current year
			if year > base:
				century -= 1
			
			# combine century and base year for date
			manf_year = int(str(century)+"{:02d}".format(year))

			# assume produced on first of month
			# manufacturer date
			return datetime.datetime(year=manf_year, month=month, \
				day=1)
			
		except Exception:
			return None #lot not formatted to retrieve datetime

	def setMaster(self):
		''' set master dataframe to allow for quick lookup values for specific report/dodic '''
		
		try:
			self._master_path = askopenfilename(parent=self.top, \
				title='Select metrics master.', multiple=True)[0]
			# raises value error if improper excel file
			self.master_df = pd.DataFrame(columns=ProcurementHelpModal.COLUMNS_MAIN)
			MAIN_COLUMNS = ["FY_main","ID_main","DODIC(s)","Description","Test_Plan_Published", \
				"Type","Phase","Test_Planned_FY","Test_Planned_Qtr","Test_Conducted_FY","Test_Conducted_Qtr","Due","Published/Executed","Officer","Lead"]
			INDV_COLUMNS = ["FY_indv","ID_indv","DODIC","Strata","Component", \
				"Serialized","Cost_indv","Serviceable_Assets","Total_Assets","Ro","Ro_Placement","SLP_Initial",\
				"SLP_Evaluation","SLP_Saved","Planned_0T_Samples","Tested_Samples","Sufficient_Samples"]

			main = pd.DataFrame(columns=MAIN_COLUMNS)
			indv = pd.DataFrame(columns=INDV_COLUMNS)

			main = pd.read_excel(self._master_path,sheet_name="Main")
			indv = pd.read_excel(self._master_path,sheet_name="Individual")
			indv = indv[(indv['ID_indv'] != "AAAAAA") & (indv['ID_indv'] != "ZZZZZZ")]

				# display excel file used
			self.m_val.set(os.path.basename(self._master_path))
		except (IndexError, ValueError): #any issue with file or data layout
			self._master_path = None
			self.master_df = None
			self.m_val.set('')
			return


		# combine data for report id lookup
		for _, row_series in indv.iterrows():
			try:
				slp_new = row_series['SLP']
				if not np.isnan(slp_new):
					_id = row_series['ID_indv']
					# establish if no previous slp
					if not np.isnan(row_series['SLP_Initial']):
						slp_old = row_series['SLP_Initial']
					else:
						slp_old = None

					# strata involved, data must be fed correctly
					if pd.notna(row_series['Strata']):
						s = row_series['Strata']
					else:
						s = None
					# publish date for id retrieved from main dataframe
					_dtime = main[main['ID_main'] == _id].iloc[0]['Published/Executed']

					cost = row_series['Cost_indv']

					# append new row to dataframe
					self.master_df.loc[len(self.master_df.index)] = [_dtime, \
						_id, row_series['DODIC'], s, cost, \
						slp_old, slp_new]
			except Exception:
				continue # dont allow in lookup

		self._updateStrataOptions() # check if any strata available

	def setAgeChart(self):
		''' set excel file path and dataframe for ESED age charts
		standard sorting and cleaning of pandas.DataFrame takes place here to
			ensure the user has selected a compatible excel file
		'''
		self._resetCalculatedValues()
		
		try:
			self._agechart_path = askopenfilename(parent=self.top, \
				title='Select the DODIC excel sheet from ESED age charts.', multiple=True)[0]
			# raises value error if improper excel file
			self._resetAgeChart()
			
			# no marine corp data to check
			if self.agechart_df.empty:
				s = 'There is no Cog 0T to process for the provided file'
				tkMessageBox.showwarning(title='Empty data', message=s, parent=self.top)
				return

			# display excel file used
			self.agechart_val.set(os.path.basename(self._agechart_path))

		except (IndexError, ValueError) as e: #any issue with file or data layout
			print('ERROR UPLOADING AGE CHART')
			print(e)
			self._agechart_path = None
			self.agechart_df = None
			self.agechart_val.set('')

	def setArchive(self):
		''' set excel file path and dataframe for CORP archive
		standard sorting and cleaning of pandas.DataFrame takes place here to
			ensure the user has selected a compatible excel file
		'''

		self._resetCalculatedValues()
		
		try:
			self._archive_path = askopenfilename(parent=self.top, \
				title='Select the DODIC excel sheet from CORP.', multiple=True)[0]
			# raises value error if improper excel file
			self._resetArchive()
			
			# no marine corp data to check
			if self.archive_df.empty:
				s = 'There is no Cog 0T to process for the provided file'
				tkMessageBox.showwarning(title='Empty data', message=s, parent=self.top)
				return

			# display excel file used
			self.archive_val.set(os.path.basename(self._archive_path))

		except (IndexError, ValueError) as e: #any issue with file or data layout
			print('ERROR UPLOADING ARCHIVE')
			print(e)
			self._archive_path = None
			self.archive_df = None
			self.archive_val.set('')

	def setAdc(self):
		''' set excel file path and dataframe 
		standard sorting and cleaning of pandas.DataFrame takes place here to
			ensure the user has selected a compatible excel file
		'''
		self._resetCalculatedValues()

		try:
			self._adc_path = askopenfilename(parent=self.top, \
				title='Select the ADC excel sheet for DODIC.', multiple=True)[0]
			# raises value error if improper excel file
			self._resetAdc()
			
			# display excel file used
			self.adc_val.set(os.path.basename(self._adc_path))
		except (IndexError, ValueError) as e: #any issue with file or data layout
			self._adc_path = None
			self.adc_df = None
			self.adc_val.set('')
			print(repr(e))

			s = 'Error uploading ADC'
			tkMessageBox.showwarning(title='ADC error', message=s, parent=self.top)
			return

	def _resetCalculatedValues(self):
		''' reset calculated values to zero assets and dollars saved '''
		self.serviceable.set(0)
		self.serviceable_0t.set(0)
		self.total.set(0)
		self.saved.set('0.00')
		self.saved_0t.set('0.00')

	def _resetAgeChart(self):
		''' reset dataframe for dodic assets based off provided excel file 
		if the user wants to do another calculation based off different
			slp ranges this will prep dataframe to do so
		ends with dataframe with columns: Activity, DODIC, NSN, Cog, Lot, 
			Age (years), CC, Qty, DLSCog0TCondCode, Rec Date, Cost_Saved, 
			Age, Age_Lot, Age_ADC
		'''
		
		if self._agechart_path is None:
			return
		try:
			self.agechart_df = pd.DataFrame(columns=ProcurementHelpModal.COLUMNS_AGE_CHARTS)
			# read in data, first row is not needed
			self.agechart_df = pd.read_excel(self._agechart_path, sheet_name="RawData")
			# remove unneeded columns
			self.agechart_df = self.agechart_df.drop(columns=['Reported DODIC', \
				'Reported NSN', 'Reported Lot', 'SLP Date', "DLS Cog 0T Nar", \
				"DLS Cog 0T Recm CondCode", "DLS Cog 0T Cleared For OF", \
				"DLS Cog 0T Recm Clear For OF", "DLS Cog 0T Remarks", "State", "PO", \
				"DODAAC", "RIC", "Region", "Record Source", "Nomenclature", "UnitIssue", \
				"Price", "Defect Code", "MCPD Load Date"])
			# prep columns for uniform naming with CORP
			self.agechart_df = self.agechart_df.rename({'Storage Activity':'Activity', \
				'Condition Code':'CC', 'Quantity':'Qty', \
				'DLS Cog 0T CondCode': 'DLSCog0TCondCode', 'Record Date':'Rec Date'}, \
				axis='columns', errors='raise')
			# only marine corp data
			self.agechart_df = self.agechart_df[self.agechart_df['Cog'] == '0T']
			
			# sort for iteration of dataframe to follow
			self.agechart_df = self.agechart_df.sort_values(by=['DODIC', 'Lot', 'Activity', 'CC'])

			# add cost saved column for later reference
			self.agechart_df['Cost_Saved'] = 0.0
			self.agechart_df['Age'] = 0 # Age (years) still present column
			self.agechart_df['Age_Lot'] = None #'Jan, 01 1900 00:00:00'
			self.agechart_df['Age_ADC'] = None

		except Exception as e: #any issue with file or data layout
			print('error reset')
			print(e)
			# print(type(e), e)
			raise ValueError

	def _resetArchive(self):
		''' reset dataframe for dodic assets based off provided excel file 
		if the user wants to do another calculation based off different
			slp ranges this will prep dataframe to do so
		ends with dataframe with columns: DODIC, NSN, Cog, Lot, CC, Qty, 
			DLSCog0TCondCode, Activity, Rec Date, Cost_Saved, 
			Age, Age_Lot, Age_ADC
		'''

		if self._archive_path is None:
			return
		try:
			self.archive_df = pd.DataFrame(columns=ProcurementHelpModal.COLUMNS)
			# read in data, first row is not needed
			self.archive_df = pd.read_excel(self._archive_path, sheet_name="Sheet1", skiprows=[0,])
			# remove unneeded columns
			self.archive_df = self.archive_df.drop(columns=['Rpt NSN', 'Rpt Lot', \
				'DODAAC', 'Rec Source', 'Defect Code', 'ESEDLoadDate'])
					# only marine corp data
			self.archive_df = self.archive_df[self.archive_df['Cog'] == '0T']
			
			# sort for iteration of dataframe to follow
			self.archive_df = self.archive_df.sort_values(by=['DODIC', 'Lot', 'Activity', 'CC'])

			# add cost saved column for later reference
			self.archive_df['Cost_Saved'] = 0.0
			self.archive_df['Age'] = 0
			self.archive_df['Age_Lot'] = None #'Jan, 01 1900 00:00:00'
			self.archive_df['Age_ADC'] = None

		except Exception as e: #any issue with file or data layout
			print('error reset')
			print(e)
			# print(type(e), e)
			raise ValueError

	def _resetAdc(self):
		''' reset dataframe for dodic adc based off provided excel file 
		if the user wants to do another calculation based off different
			slp ranges this will prep dataframe to do so
		'''
		if self._adc_path is None:
			return
		try:
			self.adc_df = pd.DataFrame(columns=ProcurementHelpModal.COLUMNS_ADC)
			# read in data, first row is not needed
			self.adc_df = pd.read_excel(self._adc_path, sheet_name="Query ADC", skiprows=[0,1,2,3])
			# remove unneeded columns
			self.adc_df = self.adc_df.drop(columns=['NSN/FRN', 'SHORT NOMENCLATURE', \
				'NET QUANTITY'])


			'''
			# remove pdf they attached to lot value
			self.adc_df['LOT NUMBER'] = self.adc_df['LOT NUMBER'].map(lambda x: x.lstrip().rstrip(' (PDF)'))
			# remove trailing space
			self.adc_df['LOT NUMBER'] = self.adc_df['LOT NUMBER'].map(lambda x: x.strip())
			'''

			# remove pdf they attached to lot value
			self.adc_df['Lot Number'] = self.adc_df['Lot Number'].map(lambda x: x.lstrip().rstrip(' (PDF)'))
			# remove trailing space
			self.adc_df['Lot Number'] = self.adc_df['Lot Number'].map(lambda x: x.strip())

		except Exception as e: #any issue with file or data layout
			print(e)
			raise ValueError

	def getUserEntries(self):
		''' get selections for calculation
		Returns:
			(dict) if proper entries containing...
				target date (datetime.datetime), slp old (int or None), slp new (int), cost (float), notEstablishExtend (bool)
			(None) if improper entries
		'''
		# ensure entries correct before proceeding
		try:
			
			# get new slp
			slp_new = int(self.new.get())

			# get old slp
			is_not_establishExtend = False
			slp_old = self.old.get() # know to not calculate cost saved but still provide assets
			if slp_old == '': # no previous slp, leave slp_old as None
				slp_old = None
			else: #value entered, attempt convert int
				slp_old = int(slp_old)

				# old slp cannot be greater than new
				if slp_old >= slp_new:
					is_not_establishExtend = True
					# raise ValueError do not raise error simply notify

			# excel files uploaded and dataframe correct
			# at least either age charts or archive should be uploaded
			if (self._agechart_path is None or self.agechart_df.empty) \
				and (self._archive_path is None or self.archive_df.empty):
				raise ValueError
			# if self._adc_path is None or self.adc_df.empty:
			# 	raise ValueError

			# raises ValueError if incorrect datetime
			comp_date = datetime.datetime(year=self.year.get(), month=self.month.get(), \
				day=self.day.get())

			# correct cost entered
			cost = self.cost.get()
			if re.fullmatch(r'[\d]*?\d[.]\d\d', cost) is None:
				raise ValueError
			cost = float(cost) #set cost as float

			return {'date': comp_date, 'old': slp_old, 'new': slp_new, 'cost': cost, 'notEstablishExtend':is_not_establishExtend}
		except ValueError as e:
			return None

	def _calculate(self):
		''' display procurement assets and cost saved '''

		def getAgeLot(lot, target_date, index=None):
			''' determine which date to use for lot and return its age
			age is either determined from the lot if formatted correctly or from ammunition data card if supplied
			if both return values the oldest of the two days will be used to calculate the age
			Args:
				lot - (str) 
				target_date - (datetime.datetime) for comparison to age at time target_date
			Kwargs:
				index - (int) updates dataframe at row
			Returns:
				(int) of age or (None)
			'''
			#TODO add in getting age just from columns in agechart
			#	None can be returned
			age_from_agechart = None
			if 'Age (years)' in self.calculating_df.columns:
				age_from_agechart = self.calculating_df.at[index, 'Age (years)']
			manf_date_adc = self._getLotDateTimeFromAdc(lot)
			manf_date_lot = ProcurementHelpModal.getLotDateTimeFromLot(lot, date=target_date)

			# no 'best' age calculation available
			if manf_date_adc is None and manf_date_lot is None and age_from_agechart is None:
				self.skipped_lots.append(lot)
				return None

			# calculate age from lots
			age_l, age_adc = None, None
			if manf_date_lot is not None:
				# target date always > manufacturer date
				delta_pos = target_date - manf_date_lot
				# age of the lot at time of reporting
				age_l = int(delta_pos.days / 365)
			if manf_date_adc is not None:
				# target date always > manufacturer date
				delta_pos = target_date -  manf_date_adc
				# age of the lot at time of reporting
				age_adc = int(delta_pos.days / 365)

			# get oldest age available
			comp = [age_from_agechart, age_l, age_adc] #assign list
			valid = [x for x in comp if x is not None] #remove None
			age_years = max(valid) #get oldest age


			# update dataframe values
			if index is not None:
				self.calculating_df.at[index, 'Age_Lot'] = age_l
				self.calculating_df.at[index, 'Age_ADC'] = age_adc
			
			return age_years


		def calculateEstablish(target_date, establish_slp, unit_cost):
			''' calculate cost saved for each lot/activity/cc row for establish slp only
			the oldest lot will be used as reference for cost per year since many assets will be young
				and age alone cannot be used as a reference.
			Cost saved are calculated as follows...
				for assets whose age <= slp:
					saved = (unit_cost / oldest_lot_age) * (slp - oldest_lot_age) * specific_assets
				for assets whose age > slp:
					no calculation # these assets will be lost
			Args:
				target_date - (datetime.datetime)
				establish_slp - (int)
				unit_cost - (float)
			Returns:
			
			'''
			
			# set the age of all lots
			for row_index, row_series in self.calculating_df.iterrows():
				age_years = getAgeLot(row_series['Lot'], target_date, index=row_index)
	
				if age_years is not None and not np.isnan(age_years):
					self.calculating_df.at[row_index, 'Age'] = age_years
			
			#PREVIOUS WAY OF CALCULATING DROP OFF AGE BASED OFF OLDEST ASSETS IN 0T
			# assume assets would have expired at oldest asset that are serviceable
			# serviceable_cc = self.archive_df[(self.archive_df['CC'] == 'A') | (self.archive_df['CC'] == 'B') \
			# 	| (self.archive_df['CC'] == 'C') | (self.archive_df['CC'] == 'D') | (self.archive_df['CC'] == 'N')]
			# fake_orig_slp = serviceable_cc['Age'].max() #oldest serviceable lot

			fake_orig_slp = establish_slp - (establish_slp*ProcurementHelpModal.AVG_ESTABLISH_EXTENSION)
			self.calculating_df['Fake_Orig_SLP'] = fake_orig_slp # add colummn to view selected
			
			for row_index, row_series in self.calculating_df.iterrows():
				if row_series['Age'] <= establish_slp:
					saved = (unit_cost/fake_orig_slp) * (establish_slp-fake_orig_slp)*row_series['Qty']
					self.calculating_df.at[row_index, 'Cost_Saved'] = saved

		def calculateExtend(target_date, original_slp, extend_slp, unit_cost):
			''' calculate cost saved for each lot/activity/cc row for extend slp only
			Cost saved are calculated as follows...
				for assets whose age is <= than previous slp:
					saved = (unit_cost / old_slp) * (slp_new - slp_old) * specific_assets 
				for assets whose age is > slp_old and <= slp_new:
					saved = specific_assets * unit_cost
				for assets whose age is > slp_new:
					no calculation
			Args:
				target_date - (datetime.datetime)
				original_slp - (int)
				extend_slp - (int)
				unit_cost - (float)
			'''

			for row_index, row_series in self.calculating_df.iterrows():

				manf_date = self._getLotDateTimeFromAdc(row_series['Lot'])
				# if no lookup adc check based off lot
				#	continue if no date for either
				if manf_date is None:
					manf_date = ProcurementHelpModal.\
						getLotDateTimeFromLot(row_series['Lot'], date=target_date)
					if manf_date is None:
						self.skipped_lots.append(row_series['Lot'])
						continue

				# target date always > manufacturer date
				# age of the lot at time of reporting
				age_years = int((target_date - manf_date).days / 365)
				self.calculating_df.at[row_index, 'Age'] = age_years

				if age_years <= original_slp and age_years > 0:
					saved = (unit_cost / original_slp) * \
						(extend_slp - original_slp) * row_series['Qty']
					self.calculating_df.at[row_index, 'Cost_Saved'] = saved
				elif age_years > original_slp and age_years <= extend_slp and age_years > 0:
					saved = row_series['Qty'] * unit_cost
					self.calculating_df.at[row_index, 'Cost_Saved'] = saved

		def calculateNotEstablishExtend():
			''' no cost saved however will still accurately allow for asset calculation
			'''
			for row_index, row_series in self.calculating_df.iterrows():
				self.calculating_df.at[row_index, 'Cost_Saved'] = 0.0 #can't save money on retain/inconclusive/etc

		# no excel file selected, will be reset after calculating
		selection_dict = self.getUserEntries()
		if selection_dict is None:
			print('FIX SELECTIONS')
			tkMessageBox.showwarning(title='Fix selections', message='incorrect entries provided', parent=self.top)
			return 'break' # incorrect value entered, reset button
		
		# entries required for calculation
		comp_date = selection_dict['date']
		slp_old = selection_dict['old']
		slp_new = selection_dict['new']
		cost = selection_dict['cost']
		not_establish_extend = selection_dict['notEstablishExtend']


		# set appropriate dataframe to be used
		if self.is_current_used.get():
			self.calculating_df = self.agechart_df
		else:
			self.calculating_df = self.archive_df

		# remove duplicate uploads for same assets, only those closest to 
		#	desired date will be saved
		# getLotDateDuplicateIndexes iterates calculating_df
		self.calculating_df = self.calculating_df.drop(self._getLotDateDuplicateIndexes(comp_date))

		if slp_old is None and not not_establish_extend: # establish
			calculateEstablish(comp_date, slp_new, cost)
		elif not not_establish_extend: #extend
			calculateExtend(comp_date, slp_old, slp_new, cost)
		else: #not establish or extend
			calculateNotEstablishExtend()

		# total assets, serviceable and unserviceable
		total_assets_count = self.calculating_df['Qty'].sum()
		self.total.set(total_assets_count)

		# serviceable based off CC dodic
		serviceable_cc = self.calculating_df[(self.calculating_df['CC'] == 'A') | (self.calculating_df['CC'] == 'B') \
			| (self.calculating_df['CC'] == 'C') | (self.calculating_df['CC'] == 'D') | (self.calculating_df['CC'] == 'N')]
		self.serviceable.set(serviceable_cc['Qty'].sum())
		self.saved.set('{:.2f}'.format(serviceable_cc['Cost_Saved'].sum()))

		# serviceable based off local CC
		ot = 'DLSCog0TCondCode'
		serviceable_ot = self.calculating_df[(self.calculating_df[ot] == 'A') | (self.calculating_df[ot] == 'B') \
			| (self.calculating_df[ot] == 'C') | (self.calculating_df[ot] == 'D') | (self.calculating_df[ot] == 'N')]
		self.serviceable_0t.set(serviceable_ot['Qty'].sum())
		self.saved_0t.set('{:.2f}'.format(serviceable_ot['Cost_Saved'].sum()))
		
		with pd.ExcelWriter('C:\\Users\\jonathan.s.norris1\\Desktop\\procurement_output.xlsx', engine='openpyxl', mode='w') as writer:
			self.calculating_df.to_excel(writer)
		

		# display missing lot data so that user can re-run if desired
		if len(self.skipped_lots) > 0:
			s = 'The following lots could not have an age calculated: \n'
			for i, l in enumerate(self.skipped_lots):
				if i == len(self.skipped_lots)-1:
					s += str(l)
				else:
					s += str(l) + ', '
			tkMessageBox.showwarning(title='Skipped Lots', message=s, parent=self.top)
		self.skipped_lots = list()

		self._resetAgeChart()
		self._resetArchive() #reset for next calculation
		self._resetAdc()
		self.calculating_df = None

	def _getLotDateDuplicateIndexes(self, comp_date):
		''' get all row indexes that will be dropped from dataframe due to
		repeat in asset data for the same lot/reporting agency/cc assets
		Precondition:
			pandas.DataFrame must be sorted by lot
		Args:
			comp_date - (datetime.datetime) for when the data is desired
				used here to compare which unique activity/cc for a given lot
				assets is closets to the provided date
		Returns:
			(list) of indexes to remove from pandas.DataFrame
		'''
		def getSplitActivityCCDict(row_index_to_series_dict):
			''' split list of pandas.Series into a dictionary
			split by reporting activity and unique condition code. An activity can report 
				multiple times for different condition codes. Each unique condition code
				will have multiple series depending on how many times the activity reported
				which will be where each unique activity and condition code hold multiple
				reporting dates for the same assets.
			Args:
				row_index_to_series_dict - (dict)
					key: (int) pandas.DataFrame row index
					value: (pandas.Series)
			Returns:
				(dict)
					Key: (str) 'Activity-CC'
					Value: (dict) 
						key: (int) pandas.DataFrame row index
						value: (pandas.Series)
			'''
			#key: 'Activity-CC', value: list of series
			grouped_dict = dict()
			for i, s in row_index_to_series_dict.items():
				key = str(s['Activity']) + '-' + str(s['CC'])
				# create key if not existing
				if key not in grouped_dict.keys():
					grouped_dict[key] = dict()

				grouped_dict[key][i] = s
			return grouped_dict

		def getIndividualLotRepeatIndexes(target_date, ac_dict):
			''' get all indexes for a given lot that are not needed
			Args:
				target_date
				ac_dict - (dict)
					Key: (str) 'Activity-CC'
					Value: (dict) 
						key: (int) pandas.DataFrame row index
						value: (pandas.Series)
			Returns:
				(list) of (int)
			'''
			all_row_indexes = list() # remove non selected items to know which are to be dropped
			keep_indexes = list() # all keep row indexes
			closest_days = float('inf') # find which series is closest to the desired date
			best_index_for_activity_cc = -1 # closest row index for a given activity/cc

			# Activiy-CC, 
			for _, ac_series_dict in ac_dict.items():
				# add row indexes to total
				all_row_indexes += list(ac_series_dict.keys())

				for row_index, series in ac_series_dict.items():
					
					# get recorded date of assets
					 # Rec date formated different for agechart vs archive
					unprocessed_date = series['Rec Date']

					#skip past row if blank since no reference data
					# this will ensure row is not added to keep_indexes and thus removed
					if str(unprocessed_date).strip() == '':
						continue

					if self.is_current_used.get():
						d = str(unprocessed_date).split(' ') #date in first index
						d2 = [int(x) for x in d[0].split('-')]
						rec_date = datetime.datetime(month=d2[1], day=d2[2], year=d2[0])
					else:
						#NOTE pandas may have changed interpretation and will need to be parsed to str
						d = unprocessed_date.split(' ') #array
						month = datetime.datetime.strptime(d[0].replace(',', ''), '%B').month
						day = int(d[1])
						year = int(d[2])
						rec_date = datetime.datetime(month=month, day=day, year=year)		

					# store closest index to desired date
					delta = abs((target_date - rec_date).days)
					if delta < closest_days:
						closest_days = delta
						best_index_for_activity_cc = row_index

				# closest index found
				keep_indexes.append(best_index_for_activity_cc)

				# reset for next activity/cc iteration
				closest_days = float('inf')
				best_index_for_activity_cc = -1

			# remove all rows that arent closest to the target date for a given
			#	lots activity and cc 
			return [x for x in all_row_indexes if x not in keep_indexes]
	
		# all indexes to remove from each lot group
		drop_indexes = list() 
		# key: (int) row index, value: pandas.Series
		lot_row_to_series_dict = dict()
		lot = '' # compare to know when on a new lot group
		for row_index, row_series in self.calculating_df.iterrows():

			# evaluating a new lot
			if row_series['Lot'] != lot:
				# get unneeded indexes from previous lot group
				if len(lot_row_to_series_dict) > 0:
					s = getSplitActivityCCDict(lot_row_to_series_dict)
					drop_indexes += getIndividualLotRepeatIndexes(comp_date, s)
					
				# reset for next lot
				lot = row_series['Lot']
				# start_index = row_index
				lot_row_to_series_dict = dict()

			# add series to dict for calculation
			lot_row_to_series_dict[row_index] = row_series

		# drop last lot group repeats
		s = getSplitActivityCCDict(lot_row_to_series_dict)
		drop_indexes += getIndividualLotRepeatIndexes(comp_date, s)

		return drop_indexes