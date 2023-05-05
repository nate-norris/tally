import os
import copy
from tkinter.filedialog import askopenfilename
from tkinter import messagebox as tkMessageBox
import tkinter as tk
from tkinter import ttk as ttk
import pandas as pd

from gui_customization import GuiColors, GuiFonts
from file_access.presets import MetricsPresets
import report_strategy._utils as ReportUtils

class PlannedErrorsModal(object):
	#############################################################################
	# Display possible issues with planned assessments from metrics master      #
	#																			#
	#############################################################################
	START_FY = 14 # most recent data in metrics master Funded_Test_DODICs sheet

	def __init__(self, root):
		'''initialize variables and creates modal GUI '''
		def setFYVariables():
			''' set GUI variables for fiscal year selections and options 
			setting an initial selection ensures methods can be run on startup
				assuming metrics master has been uploaded
			'''
			current_fy = int(ReportUtils.getCurrentFiscalYear()[2:4]) #the current fiscal year number only
			
			#include current year and another four for 5 year plan outlook
			for i in range(PlannedErrorsModal.START_FY, current_fy+1+4): 
				self._fy_options.append('FY'+str(i))
				
			# initial selection range calculation
			#       current year to prior 5 years
			for i in range(current_fy-4, current_fy+1):
				self._fy_range_selection.append('FY'+str(i))
			self._range_var.set('FY'+str(current_fy-4)+' - FY'+str(current_fy)) # GUI display
			
			# intial consecutive selection
			#   current FY up to least year
			for i in range(PlannedErrorsModal.START_FY, current_fy+1):
				self._fy_consec_selection.append('FY'+str(i))
			self._consec_var.set('FY'+str(current_fy)+' - FY'+str(PlannedErrorsModal.START_FY)) #GUI display
			
			
			
		self.fonts = GuiFonts(root)
		self.top = tk.Toplevel(root)
		self.top.title('Planned Assessments Analyzer')
		geo_string = "{}x{}+{}+{}".format(900, 700, 200, 200)
		self.top.geometry(geo_string)
		self.top.resizable(False, False)
		self.top.attributes('-topmost', 'true')

		# file paths
		self._master_path = None
		self._m_val = tk.StringVar(value='') # displays master selection if provided correctly
		
		# all possible fys applies to both repeats and consective fys
		self._fy_options = list() #total fys capable of selecting
		
		# variables for calculating repeats in a given range
		self._assessmentsRange = None # dict: possible repeat assessments in FY range
		self._fy_range_selection = list() # current range from least to greatest
		self.__start_range_var = tk.StringVar() #track start fy selection
		self.__end_range_var = tk.StringVar() # track end fy selection
		self._range_var = tk.StringVar() # displays proper selection to user
		self._error_range_var = tk.StringVar() # display error in FY range
		self._isrepeats_range_var = tk.IntVar() # yes or no to output repeats in range
		
		
		# variables for calcualting repeats from a base fy up to a number of previous years
		self._assessmentsConsecutive = None # dict: assessments to compare in prior FYs from base FY for possible repeats
		self._fy_consec_selection = list() # current range from least to greatest
		self.__start_consec_var = tk.StringVar() #track start fy selection
		self.__end_consec_var = tk.StringVar() # track end fy selection
		self._consec_var = tk.StringVar() # displays proper selection to user
		self._error_consec_var = tk.StringVar() # display error in FY range


		setFYVariables() # update GUI vars
		self._makeGui()


	def _makeGui(self):
		''' populate gui '''

		f = tk.Frame(self.top, bg=GuiColors.DARK_GREY)
		f.pack(fill=tk.BOTH, expand=True)
		f00 = tk.Frame(f, bg=GuiColors.DARK_GREY)
		f00.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
		f00.grid_columnconfigure(0, weight=50, pad=0, uniform='column')
		f00.grid_columnconfigure(1, weight=50, pad=0, uniform='column')
		f00.grid_rowconfigure(0, weight=10, pad=0, uniform='row')
		f00.grid_rowconfigure(1, weight=40, pad=0, uniform='row')
		f00.grid_rowconfigure(2, weight=5, pad=0, uniform='row')
		f00.grid_rowconfigure(3, weight=50, pad=0, uniform='row')
		f00.grid_rowconfigure(4, weight=10, pad=0, uniform='row')
		f00.grid_propagate(False)
		
		# metrics master frame
		master_frame = tk.Frame(f00, bg=GuiColors.DARK_GREY)
		master_frame.grid(row=0, column=0, columnspan=2, sticky="nsew")
		# upload master
		tk.Button(master_frame, text='Upload Metrics Master', command=self._setMaster, \
			bg=GuiColors.AMBER, fg=GuiColors.WHITE, font=self.fonts.FONT11B)\
			.pack(side=tk.LEFT, pady=(0,20), padx=(40,0))
		tk.Label(master_frame, textvariable=self._m_val, bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT11B).pack(side=tk.LEFT, padx=(20,0), pady=(0,20))
		
		# calculate issues by range
		#   displays on left side of screen
		#   other main calculation will be on right side of screen
		fy_frame = tk.Frame(f00, bg=GuiColors.DARK_GREY, bd=5, pady=2, highlightbackground='white', highlightthickness=2)
		fy_frame.grid(row=1, column=0, sticky="nsew")
		fy_frame.grid_rowconfigure(0, weight=10, pad=0, uniform='row')
		fy_frame.grid_rowconfigure(1, weight=22, pad=0, uniform='row')
		fy_frame.grid_rowconfigure(2, weight=13, pad=0, uniform='row')
		fy_frame.grid_rowconfigure(3, weight=20, pad=0, uniform='row')
		fy_frame.grid_rowconfigure(4, weight=15, pad=0, uniform='row')
		fy_frame.grid_rowconfigure(5, weight=20, pad=0, uniform='row')
		fy_frame.grid_columnconfigure(0, weight=1, pad=0, uniform='column')
		fy_frame.grid_propagate(False)
		# title
		tk.Label(fy_frame, text='Assessment Analyzed By Range.', bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT12B).grid(row=0, column=0, sticky='nsew')
		# description
		fy_frame.update() # wraplength requires parent refresh otherwise returns 0
		desc_range = 'Display any assessments that have same assessment type, reporting FY and shared DODICs.'
		tk.Label(fy_frame, text=desc_range, bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT10, wraplength=fy_frame.winfo_width()-25).grid(row=1, column=0, sticky='nsew')
		# outputs should or should not include repeats
		fy_frame1 = tk.Frame(fy_frame, bg=GuiColors.DARK_GREY)
		fy_frame1.grid(row=2, column=0, sticky="nsew")
		tk.Checkbutton(fy_frame1, variable=self._isrepeats_range_var, \
			bg=GuiColors.DARK_GREY, activebackground=GuiColors.DARK_GREY)\
			.pack(side=tk.LEFT)
		tk.Label(fy_frame1, text='Include Repeat References?', bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT11B).pack(side=tk.LEFT)
		# fy range selection	
		fy_frame2 = tk.Frame(fy_frame, bg=GuiColors.DARK_GREY)
		fy_frame2.grid(row=3, column=0, sticky="nsew")
		tk.Label(fy_frame2, text='Start', bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT11B).pack(side=tk.LEFT)
		ttk.OptionMenu(fy_frame2, self.__start_range_var, self._fy_range_selection[0], *self._fy_options)\
			.pack(side=tk.LEFT, padx=(5,0))
		tk.Label(fy_frame2, text='End', bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT11B).pack(side=tk.LEFT, padx=(10,0))
		ttk.OptionMenu(fy_frame2, self.__end_range_var, self._fy_range_selection[len(self._fy_range_selection)-1], *self._fy_options)\
			.pack(side=tk.LEFT, padx=(5,0))
		tk.Button(fy_frame2, text='Update Range', command=self._confirmFYsRange, \
			bg=GuiColors.GREY_BLUE, fg=GuiColors.WHITE, font=self.fonts.FONT11B)\
			.pack(side=tk.LEFT, padx=(15,0))
		# error in range
		tk.Label(fy_frame, textvariable=self._error_range_var, bg=GuiColors.DARK_GREY, \
			fg=GuiColors.RED, font=self.fonts.FONT11B).grid(row=4, column=0)
		# run calculation and fy range
		fy_frame4 = tk.Frame(fy_frame, bg=GuiColors.DARK_GREY)
		fy_frame4.grid(row=5, column=0, sticky="nsew")
		fy_frame4.grid_rowconfigure(0, weight=1, pad=0, uniform='row')
		fy_frame4.grid_columnconfigure(0, weight=40, pad=0, uniform='column')
		fy_frame4.grid_columnconfigure(1, weight=60, pad=0, uniform='column')
		fy_frame4.grid_propagate(False)
		tk.Label(fy_frame4, textvariable=self._range_var, bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT11B).grid(row=0, column=0, sticky='nse')
		self._r_button = tk.Button(fy_frame4, text='Run Diagnostics', command=self._displayPossibleRepeatsByReportingFY, \
			bg=GuiColors.AMBER, fg=GuiColors.WHITE, font=self.fonts.FONT11B)
		self._r_button.grid(row=0, column=1)
		self._r_button.configure(state=tk.DISABLED) #store button to disable and enable
		
		# calculate issues by consecutive years to base fy
		#   displays on right side of screen
		#   other main calculation will be on left side of screen
		back_frame = tk.Frame(f00, bg=GuiColors.DARK_GREY, bd=5, pady=2, highlightbackground='white', highlightthickness=2)
		back_frame.grid(row=1, column=1, sticky="nsew")
		back_frame.grid_rowconfigure(0, weight=10, pad=0, uniform='row')
		back_frame.grid_rowconfigure(1, weight=22, pad=0, uniform='row')
		back_frame.grid_rowconfigure(2, weight=13, pad=0, uniform='row')
		back_frame.grid_rowconfigure(3, weight=20, pad=0, uniform='row')
		back_frame.grid_rowconfigure(4, weight=15, pad=0, uniform='row')
		back_frame.grid_rowconfigure(5, weight=20, pad=0, uniform='row')
		back_frame.grid_columnconfigure(0, weight=1, pad=0, uniform='column')
		back_frame.grid_propagate(False)
		# title
		tk.Label(back_frame, text='Assessments Consecutive To Base Selection.', bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT12B).grid(row=0, column=0, sticky='nsew')
		# description
		back_frame.update() # wraplength requires parent refresh otherwise returns 0
		desc_cons = 'Display assessments that have same assessment type and shared DODICs from base FY to prior FYs. '+\
			'Reporting FY is not considered in the repeated assessments.'
		tk.Label(back_frame, text=desc_cons, bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT10, wraplength=fy_frame.winfo_width()-25).grid(row=1, column=0, sticky='nsew')
		# fy range selection	
		back_frame2 = tk.Frame(back_frame, bg=GuiColors.DARK_GREY)
		back_frame2.grid(row=3, column=0, sticky="nsew")
		tk.Label(back_frame2, text='Base FY', bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT11B).pack(side=tk.LEFT)
		ttk.OptionMenu(back_frame2, self.__start_consec_var, self._fy_consec_selection[len(self._fy_consec_selection)-1], *self._fy_options)\
			.pack(side=tk.LEFT, padx=(5,0))
		tk.Label(back_frame2, text='Prior FY', bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT11B).pack(side=tk.LEFT, padx=(10,0))
		ttk.OptionMenu(back_frame2, self.__end_consec_var, self._fy_consec_selection[0], *self._fy_options)\
			.pack(side=tk.LEFT, padx=(5,0))
		tk.Button(back_frame2, text='Update Range', command=self._confirmFYsConsec, \
			bg=GuiColors.GREY_BLUE, fg=GuiColors.WHITE, font=self.fonts.FONT11B)\
			.pack(side=tk.LEFT, padx=(15,0))
		# error in range
		tk.Label(back_frame, textvariable=self._error_consec_var, bg=GuiColors.DARK_GREY, \
			fg=GuiColors.RED, font=self.fonts.FONT11B).grid(row=4, column=0)
		# run calculation and fy range
		back_frame4 = tk.Frame(back_frame, bg=GuiColors.DARK_GREY)
		back_frame4.grid(row=5, column=0, sticky="nsew")
		back_frame4.grid_rowconfigure(0, weight=1, pad=0, uniform='row')
		back_frame4.grid_columnconfigure(0, weight=40, pad=0, uniform='column')
		back_frame4.grid_columnconfigure(1, weight=60, pad=0, uniform='column')
		back_frame4.grid_propagate(False)
		tk.Label(back_frame4, textvariable=self._consec_var, bg=GuiColors.DARK_GREY, \
			fg=GuiColors.WHITE, font=self.fonts.FONT11B).grid(row=0, column=0, sticky='nse')
		self._c_button = tk.Button(back_frame4, text='Run Diagnostics', command=self._displayConsecutiveGroupsBasedOffFY, \
			bg=GuiColors.AMBER, fg=GuiColors.WHITE, font=self.fonts.FONT11B)
		self._c_button.grid(row=0, column=1)
		self._c_button.configure(state=tk.DISABLED)
		
		# outputs for running methods
		#   will display current outputs from function logs
		#   clears upon next function run
		output_frame = tk.Frame(f00, bg=GuiColors.BLUE)
		output_frame.grid(row=3, column=0, columnspan=2, sticky="nsew")
		self._logger = PyLogger(output_frame, self.fonts)
		self._logger.pack(expand=True, fill=tk.BOTH)
		
		# reset logger
		tk.Button(f00, text='Clear', command=self._logger.reset, \
			bg=GuiColors.GREY_BLUE, fg=GuiColors.WHITE, font=self.fonts.FONT11B).grid(row=4, column=1, sticky='e')
		
	def _setMaster(self):
		''' upload master file and store planned assements dictionaries
		sets dicts based off current fy selections for both range and consective
		calculations.
		'''

		try:
			self._master_path = askopenfilename(parent=self.top, \
				title='Select metrics master.', multiple=True)[0]
			# display excel file used
			self._m_val.set(os.path.basename(self._master_path))
			
			# fy_range_selection will always be provided correctly
			self._mp = MetricsPresets(self._master_path)
			self._assessmentsRange = self._mp.getTestsAndDodicsByFY(self._fy_range_selection)
			self._assessmentsConsecutive = self._mp.getTestsAndDodicsByFY(self._fy_consec_selection)
			
			# allow for function calculation
			self._r_button.config(state=tk.NORMAL)
			self._c_button.config(state=tk.NORMAL)
			
		except (IndexError, ValueError) as e: #any issue with file or data layout
			self._master_path = None
			self._m_val.set('')
			self._assessmentsRange = None
			self._assessmentsConsecutive = None
			self._r_button.config(state=tk.DISABLED)
			self._c_button.config(state=tk.DISABLED)
	
	def _confirmFYsConsec(self):
		''' set the fiscal year for consecutive calculation 
		if FYs are the same or not in the proper order the function will not update the FY range
		'''
		base = int(self.__start_consec_var.get()[2:4])
		up_to = int(self.__end_consec_var.get()[2:4])
		
		if up_to >= base:
			self._error_consec_var.set('Please ensure prior FY is preceding base FY')
			return
		else:
			self._error_consec_var.set('')

		self._fy_consec_selection = list()
		for fy in range(up_to, base+1):
			self._fy_consec_selection.append('FY'+str(fy))
		# display new selections to user
		self._consec_var.set(self._fy_consec_selection[len(self._fy_consec_selection)-1]+\
			' - '+self._fy_consec_selection[0])
		# update dict from presets
		self._assessmentsConsecutive = self._mp.getTestsAndDodicsByFY(self._fy_consec_selection)
			
		
	def _confirmFYsRange(self):
		'''set the fiscal year range for checking
		if FYs are the same or not in the proper order the function will not update the FY range
		'''
		start = int(self.__start_range_var.get()[2:4])
		end = int(self.__end_range_var.get()[2:4])
		
		if start >= end:
			# display error and do not allow user to calculate
			self._error_range_var.set('Please ensure start FY is preceding end FY.')
			return # incorrect selection
		else:
			self._error_range_var.set('')
			
		# reset range of FYs that will be iterated	
		self._fy_range_selection = list() # reset list
		for fy in range(start, end+1):
			self._fy_range_selection.append('FY'+str(fy))
		# display new selections to user
		self._range_var.set(self._fy_range_selection[0]+' - '+self._fy_range_selection[len(self._fy_range_selection)-1])
		# update dict from metrics presets
		self._assessmentsRange = self._mp.getTestsAndDodicsByFY(self._fy_range_selection)

	def _displayPossibleRepeatsByReportingFY(self):
		''' 
		This is a comparison of Metrics Master "Funded_Test_DODICs" excel sheet.
		This will analyze all assessments that are logged in each FY for possible repeats in either the same logged FY or another FY.
		Repeats are determined by at least one of the DODICs that are planned for analyzing, the reporting FY, and the test type to all be the same.
		Repeats are only selected within the FY range provided by the user in the GUI.
		There are two output types in this function. One displays all possible errors while the other removes those that have already been previously logged
			so that they are not cross referenced again. Example is if (DODIC AB12 IST in FY23 reporting FY24) had a possible repeat 
			with (DODIC AB12 IST in FY24 reporting FY24) the latter would not be displayed.
		Args:
			None
		'''
		
		# go from last FY range to first to limit cross findings by reporting FY
		fys = copy.deepcopy(self._fy_range_selection)
		fys.reverse() #reverse in place
	
		# create reporting dict
		_dictAssessmentsByReportingFY = dict()
		for fy in fys:
			_dictAssessmentsByReportingFY[fy] = {'Types':[], 'DODICs':[], 'OnRadarFY':[]}

		# populate reporting dict with funded reports by reporting FY
		for fy in fys:
			fy_dict = self._assessmentsRange[fy]
			for i in range(len(fy_dict['Types'])): # iterate length of FY items
				if fy_dict['Funded'][i]:
					r = fy_dict['Reporting'][i] #str
					try:
						_dictAssessmentsByReportingFY[r]['Types'].append(fy_dict['Types'][i])
						_dictAssessmentsByReportingFY[r]['DODICs'].append(fy_dict['DODICs'][i])
						_dictAssessmentsByReportingFY[r]['OnRadarFY'].append(fy) #fy supposed to first be stated
					except KeyError:
						# reporting fy outside bounds of fy range
						#   create the key and assign values
						_dictAssessmentsByReportingFY[r] = {'Types':[], 'DODICs':[], 'OnRadarFY':[]}
						_dictAssessmentsByReportingFY[r]['Types'].append(fy_dict['Types'][i])
						_dictAssessmentsByReportingFY[r]['DODICs'].append(fy_dict['DODICs'][i])
						_dictAssessmentsByReportingFY[r]['OnRadarFY'].append(fy) #fy supposed to first be stated
	
		problems_executed_in_same_fy = list() #string showing possible errors
		problems_executed_in_same_fy_shortened = list()
		problem_assessments = list()
	
		for reporting_fy, _d in _dictAssessmentsByReportingFY.items():
	
			for i in range(len(_d['Types'])):
	
				# copy at reporting fy to compare all possible flags
				copy_dict = copy.deepcopy(_dictAssessmentsByReportingFY)
				d2 = copy_dict[reporting_fy]
				for k in range(len(d2['Types'])):
					if _d['Types'][i] == d2['Types'][k] and i != k: #same test type
						error_this_dodic_comparison = False
						for dodic in _d['DODICs'][i]: #check all dodics in list for similar
							if dodic in d2['DODICs'][k] and not error_this_dodic_comparison: # same dodic dont check same k index
	
								error_this_dodic_comparison = True # no longer check other dodics in comparison
								s = ','
								d1s = s.join(_d['DODICs'][i])
								d2s = s.join(d2['DODICs'][k])
								
								#- A254 DM Reporting-FY23: Source [] FY23: Duplicate [] FY23
								error_string2 = '- '+dodic+' '+_d['Types'][i]+' Reporting-'+reporting_fy+': '
								error_string2 += 'Source ['+d1s+'] '+_d['OnRadarFY'][i]+': '
								error_string2 += 'Duplicate ['+d2s+'] '+d2['OnRadarFY'][k]
					
								error_string = 'Assessment in '+_d['OnRadarFY'][i]+ \
									' contains DODIC '+ dodic+ \
									' in set ('+d1s+') similar to ('+ d2s+ ') in '+ d2['OnRadarFY'][k]+\
									' both reporting in '+reporting_fy+' with type '+ _d['Types'][i]
								#problems_executed_in_same_fy.append(error_string)
								problems_executed_in_same_fy.append(error_string2)
	
								# show shortened version
								pa = ProblemAssessment(dodic, _d['Types'][i], reporting_fy, _d['DODICs'][i], \
									_d['OnRadarFY'][i], d2['DODICs'][k], d2['OnRadarFY'][k])
								if pa not in problem_assessments:
									problem_assessments.append(pa)
									problems_executed_in_same_fy_shortened.append(error_string2)
		
		self._logger.appendMessage('')					
		if(self._isrepeats_range_var.get()):
			self._logger.appendMessage('SIMILAR ASSESSMENT TYPE AND DODICS FALLING IN THE SAME REPORTING FY', tag='clear')
			for l in problems_executed_in_same_fy:
				self._logger.appendMessage(l)
		else:
			self._logger.appendMessage('DUPLICATE SIMILAR ASSESSMENTS REMOVED', tag='clear')            
			for l in problems_executed_in_same_fy_shortened:
				self._logger.appendMessage(l)
				
	def _displayConsecutiveGroupsBasedOffFY(self):
		''' reporting fy does not matter
		check from base fy to previous fy selections for any possible repeats
		repeats are determined by the same assessment type (ex IST) and at least one shared DODIC
		only the base fy assessments are compared to prior fys
		Args:
			None
		'''
		
		fy_checks = copy.deepcopy(self._fy_consec_selection)
		base_fy = fy_checks[len(fy_checks)-1]
		fy_checks.reverse()
		
		# create a dict of lists containing fy: list of assessment keys
		assessment_key_dict = dict()
		for fy in fy_checks:
			assessment_key_dict[fy] = list() #add a list for each new fy
			# add all keys for the assessments in this fy
			for i in range(len(self._assessmentsConsecutive[fy]['Types'])):
				tt = self._assessmentsConsecutive[fy]['Types'][i]
				s = ','
				dodics = s.join(self._assessmentsConsecutive[fy]['DODICs'][i])
				key = tt+':'+fy+':'+dodics
				assessment_key_dict[fy].append(key)
	
		comp_list_keys = assessment_key_dict[base_fy]
		base_keys_to_repeats = dict()
		for i, key in enumerate(comp_list_keys):
			base_keys_to_repeats[key] = list()
			tt, fy, dodics = key.split(':') #test type, fy, dodic in key
			dodic_list1 = dodics.split(',')
	
			# find same test type and similar dodics in any other keys including this fy
			#fy to list of keys
			# for k, v in enumerate(assessment_key_dict.items()):
			for fy2, keys_list2 in assessment_key_dict.items():
				
	
				for k, key2 in enumerate(keys_list2):
					if i == k and fy == fy2: #comparing same index in base fy
						continue
	
					tt2, fy2, dodics2 = key2.split(':')
					dodics_list2 = dodics2.split(',')
					
					
					if (tt == tt2): #same test type
						is_dodic_found = False
						for d in dodic_list1:
							if d in dodics_list2 and not is_dodic_found:
								base_keys_to_repeats[key].append(key2)
								is_dodic_found = True #dont check next dodics
								
		self._logger.appendMessage('')
		title_string = "ASSESSMENTS IN BASE " + base_fy +" HAVE IDENTIFIED" + \
			" SIMILIAR ASSESSMENTS DOWN TO " + fy_checks[-1] + "."
		self._logger.appendMessage(title_string, tag='clear')
		for key, keys in base_keys_to_repeats.items():
			if len(keys) > 0:
				self._logger.appendMessage(key)
				for k in keys:
					self._logger.appendMessage('\t'+k)

class PyLogger(object):
	#############################################################################
	# widget to outputs of assessment logs			                            #
	# messages are simply appended and colored by tags							#
	# scroller constantly goes to end of logger except for when scrolling		#
	#############################################################################

	EMPTY_TEXT = 'It sure is quiet around here....'
	SCROLLER_WIDTH = 22

	def __init__(self, frame, fonts):
		self._frame = tk.Frame(frame)
		self._frame.pack(fill=tk.BOTH, expand=True)
		fscroller = tk.Frame(self._frame, width=PyLogger.SCROLLER_WIDTH)
		fscroller.pack(side=tk.RIGHT, fill=tk.Y, expand=False)
		fbody = tk.Frame(self._frame)
		fbody.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

		self.is_scrolling = False

		self._widget = tk.Text(fbody, relief='flat', \
			background=GuiColors.BLACK, fg=GuiColors.WHITE, font=fonts.FONT11)
		self._widget.pack(fill=tk.BOTH, expand=True)
		self._widget.bind(sequence="<Key>", func=lambda event: "break") #readonly

		scroller = ttk.Scrollbar(fscroller, command=self._widget.yview)
		scroller.pack(fill=tk.Y, expand=True)
		scroller.configure(command=self._widget.yview)
		scroller.bind(sequence='<Button-1>', func=lambda event, s=True: self._setScrolling(s))
		scroller.bind(sequence='<ButtonRelease-1>', func=lambda event, s=False: self._setScrolling(s))

		self._widget['yscrollcommand'] = scroller.set

		self.reset()

		# tags for font coloring
		self._widget.tag_configure('alert', foreground=GuiColors.RED)
		self._widget.tag_configure('clear', foreground=GuiColors.MATRIX_GREEN)
		self._widget.tag_configure('warn', foreground=GuiColors.AMBER)
		self._widget.tag_configure('default', foreground=GuiColors.WHITE)
		self._widget.tag_configure('cal', foreground=GuiColors.ORANGE)

	def _setScrolling(self, yesno):
		self.is_scrolling = yesno
	
	def reset(self):
		self._logger_empty = True
		self._widget.delete('1.0', tk.END)
		self._widget.insert(tk.END, PyLogger.EMPTY_TEXT)

	def appendMessage(self, message, tag='default'):
		''' add a row of text to the end of the logger
		Args:
			message - (str)
		Kwargs:
			tag - (str) associates to text styling
				options include alert, clear, warn, default for coloring of
				red, green, yellow or white
		'''
		if self._logger_empty:
			self._logger_empty = False
			self._widget.delete('1.0', tk.END)

		self._widget.insert(tk.END, message+'\n', (tag, ))
		if not self.is_scrolling:
			self._widget.see(tk.END)

	def grid(self, **kwargs):
		self._frame.grid(**kwargs)

	def pack(self, **kwargs):
		self._frame.pack(**kwargs)
		

class ProblemAssessment(object):
	#############################################################################
	# comparison for metrics master assessments		                            #
	# overrides equals function to compare objects      						#
	# used when user does not want to include repeat assessment references		#
	#############################################################################

	def __init__(self, d, tt, fy, d1, fys1, d2, fys2):
		# standard for either object
		self.problem_dodic = d
		self.test_type = tt
		self.reporting_fy = fy

		# swappable components
		self.set1_dodic = d1
		self.set1_fy = fys1
		self.set2_dodic = d2
		self.set2_fy = fys2

	def __eq__(self, obj):

		instance_same = isinstance(obj, ProblemAssessment)
		standards_same =  (self.problem_dodic == obj.problem_dodic) and \
			(self.test_type == obj.test_type) and (self.reporting_fy == obj.reporting_fy)
		assessed_fys_same = (self.set1_fy == obj.set1_fy or self.set1_fy == obj.set2_fy) and \
			(self.set2_fy == obj.set1_fy or self.set2_fy == obj.set2_fy)
		assessed_dodics_same =  (self.set1_dodic == obj.set1_dodic or self.set1_dodic == obj.set2_dodic) and \
			(self.set2_dodic == obj.set1_dodic or self.set2_dodic == obj.set2_dodic)

		if instance_same and standards_same and assessed_fys_same and assessed_dodics_same:
			return True
		else:
			return False






		

		
