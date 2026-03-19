"""
Popup handling the call of report selections and the generation of the metric
outputs.

Created on 26 Nov 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from functools import wraps

import tkinter as tk
from tkinter.ttk import Progressbar as ttkProgressbar
from tkinter.filedialog import askdirectory

from lib import FileUtils
from lib.gui import GuiColors, MessageBox
from report_strategy import Report, ReportContext, MetricOutputs, \
	YearLabels
from file_access import StrategyToSheetManager

from typing import TYPE_CHECKING
if TYPE_CHECKING:
	import pandas as pd
	from lib.gui import Root, TkFonts
	from widgets import SelectionsDict, CurrentSelections
	from report_strategy import StrategyOutput

class ReportGeneratorModal:

	#TODO will need to verify master, get the proper year range, swap title names within generator
	__slots__ = ["root", "top", "_status", "_p_val"]

	def __init__(self, root: Root, refresh_method: function, fonts: TkFonts):
		""" Initialize the modal and hide from view until produceOutputs is
		called.

		:param root: Parent root to revert to on error.
		:type root: Root
		:param refresh_method: Resets this class from caller
		:type refresh_method: function
		:param fonts: global fonts
		:type fonts: TkFonts
		"""
		self.root = root
		self.top = tk.Toplevel(root)
		self._status = tk.StringVar(value="") # Updated status string
		self._p_val = tk.IntVar(value=0) # current progress percentage

		#create top window
		self.top.title("Tally at work on your metrics...")
		# parent width/height
		w, h = root.winfo_screenwidth(), root.winfo_screenheight()
		width, hgt = 800, 150 # modal width/height
		plus_x, plus_y = int(w/2-width/2), int(h/2-hgt/2) # centering
		#set new dimensions
		geo_string = "{}x{}+{}+{}".format(width, hgt, plus_x, plus_y)
		self.top.geometry(geo_string)
		self.top.resizable(False, False) #lock in width and height
		self.top.protocol("WM_DELETE_WINDOW", refresh_method)

		# primary frame
		frm = tk.Frame(self.top, bg=GuiColors.DARK_GREY)
		frm.grid_columnconfigure(0, weight=1, pad=0, uniform='column')
		frm.grid_rowconfigure(0, weight=40, pad=0, uniform='row')
		frm.grid_rowconfigure(1, weight=60, pad=0, uniform='row')
		frm.grid_propagate(False)
		frm.pack(fill=tk.BOTH, expand=True)

		# centered status label
		frm0 = tk.Frame(frm, bg=GuiColors.DARK_GREY)
		frm0.grid(row=0, column=0, sticky='nsew', padx=15)
		frm0_1 = tk.Frame(frm0, bg=GuiColors.DARK_GREY)
		frm0_1.pack(expand=True, fill=tk.X)
		tk.Label(frm0_1, bg=GuiColors.DARK_GREY, fg=GuiColors.WHITE, \
			font=fonts.get("FONT12B"), textvariable=self._status)\
			.pack(side=tk.LEFT, padx=(30,0))

		# progress percentage
		frm1 = tk.Frame(frm, bg=GuiColors.DARK_GREY)
		frm1.grid(row=1, column=0, sticky='nsew', padx=15)
		frm1_0 = tk.Frame(frm1, bg=GuiColors.DARK_GREY)
		frm1_0.pack(expand=True, fill=tk.X)		
		ttkProgressbar(frm1_0, orient=tk.HORIZONTAL, maximum=100, \
			mode='determinate', value=self._p_val.get(), variable=self._p_val)\
			.pack(fill=tk.X, padx=30, pady=(0, 15))

		self._hide() # only display when generating

	def gaurd_outputs(func: function):
		"""WRAPPER METHOD
		Wraps produceOutputs in try/except and displays error if any issue
		occurs.

		:param func: function to wrap as decorator
		:type func: function
		"""
		@wraps(func)
		def _callOutputProduce(self, *args, **kwargs):
			try:
				print('9')
				return func(self, *args, **kwargs)
			except Exception as e:
				import traceback
				traceback.print_stack()
				print(e)
				details = ("There appears to be an issue with the uploaded "
					"file. It's possible there are missing columns or "
					"data. Please verify all entries and try again."
				)
				MessageBox(self.root).display("Error", details, 'error')
				self._hide()
		return _callOutputProduce

	@gaurd_outputs
	def produceOutputs(self, master_path: str, reports: list[Report],
		selections: SelectionsDict):
		""" Iterate through all reports and produce outputs. Metric outputs
		will be based off metrics master at master_path.

		:param master_path: Metrics Master path to data excel file.
		:type master_path: str
		:param reports: All reports that user selection for inclusion. Each
			Report contains report_num, strategy, default_include, title, and
			description
		:type reports: list[Report]
		:param selections: selections made by user. Each CurrentSelections
			contains start (tk.StringVar), end (tk.StringVar), menu, frame, 
			and include (tk.BooleanVar)
		:type selections: SelectionsDict [RowKey, CurrentSelections]
		"""
		###--------------- TODO reimplement once prompt user for save path
		# save_to: str = self._savePathPrompt()
		# if not save_to:
		# 	return
		
		# start the modal progression
		self._updateProgressBar(0, message="Creating your reports...")
		self._unhide()

		# references to sheet dataframes by strategy
		sheet_manager = StrategyToSheetManager(master_path)

		# set progress iteration for reports
		start_progress, tot_progress = 25, 70
		self._updateProgressBar(start_progress)
		percentage_increase = int(tot_progress/len(reports))

		try:

			# Iterate all Reports that have been selected
			for report in reports: 
				# current gui selections for this report
				current_selection: CurrentSelections = selections[report.report_num]
				# generate x axis labels (year labels)
				labels: tuple[str] = YearLabels.fromRangeLabels(
					current_selection.start.get(), current_selection.end.get()
				)
				# get needed excel sheet dataframes for this strategy
				df_args: tuple[pd.DataFrame] = sheet_manager.getDataFramesByStrategy(report.strategy)
				# call the render of the strategy
				#	output contains dataframe and figure if available
				output: StrategyOutput = ReportContext(report.strategy).render(labels, df_args, report.title)
				print('6')
				# update progress bar to new percentage
				start_progress += percentage_increase
				self._updateProgressBar(start_progress)
		except Exception as e:
			print("failed", e)

			# sheet (header, the dataframe), the image figure
			# what is count in dict outputs['count']
	
		# for i, d in enumerate(report_data):
		# 	outputs = {'count':list(), 'figs':list(), 'headers':list(), 'dfs':list()}
		# 	fig, header, df_dict = ReportContext(Report.getReportByID(d['id'])).render(\
		# 		d['id'], master, presets, d['header'], d['fys'])

		# 	outputs['count'].append(i+1)
		# 	outputs['figs'].append(fig)
		# 	outputs['headers'].append(header)
		# 	outputs['dfs'].append(df_dict)
		# 	metric_outputs.produceMetricOutputs(outputs)
		# metric_outputs.finalizeOutputs()


		self._updateProgressBar(100, "Tally is finished.")

	def _savePathPrompt(self) -> str:
		""" Get the path from user to save outputs.

		:return: string path or empty string if no selection made.
		:rtype: str
		"""
		savepath = askdirectory(parent=self.top, 
			title="Save metric outputs to...", mustexist=True, 
			initialdir=FileUtils.getDesktopPath())
		if not savepath:
			return ""
		else:
			return savepath

	def destroy(self):
		""" Destroy the modal and ReportGeneratorModal class. """
		self.top.destroy()
		del self

	def _hide(self):
		""" Hide and do not destroy the modal. """
		self.top.withdraw()

	def _unhide(self):
		""" Reveal the modal """
		self.top.deiconify()
		self.top.update()
		self.top.update_idletasks()

	def _updateProgressBar(self, percent: int, message: str = ""):
		""" Helper method to update progress bar accessed by the 

		:param percent: _description_
		:type percent: int
		:param message: _description_, defaults to ""
		:type message: str, optional
		"""
		self._p_val.set(percent)
		if message:
			self._status.set(message)
		self.top.update_idletasks()

	# TODO remove once new implemented
	# def generate(self, master_path, report_data):
	# 	''' run execution of reports
	# 	Param:
	# 		root - ttk.ThemedTk()
	# 		master_path - (str) path to master file
	# 		report_data - (list) containing (dict)
	# 			contained dict has the following:
	# 				keys: 'id', 'fys', 'header'
	# 				values: (int), (list), (list) [id, title, description]
	# 	'''

	# 	def setup(m_p):
	# 		''' initial setup of dataframe objects and gathering what strategies 
	# 			will be executed
	# 		Args:
	# 			m_p - (str) path to master file
	# 		Returns:
	# 			(tuple) [pandas.Dataframe, pandas.Dataframe, list[report_strategy.AbsReportStrategy]]

	# 		'''
	# 		mm = MetricsMaster(m_p) #metrics master dataframe
	# 		mp = MetricsPresets(m_p) #metrics presets dataframe

	# 		return (mm, mp)

	# 	# def costComparison(mm, mp):
	# 	# 	'''
	# 	# 	Returns:
	# 	# 		(dict)
	# 	# 	'''
	# 	# 	# output items associated to each report
	# 	# 	# report will add 
	# 	# 	outputs = {'count':list(), 'figs':list(), 'headers':list(), 'dfs':list()} #all output items associated to each report
			
	# 	# 	# first sheet of cost comparison
	# 	# 	none, header, df_dict = ReportContext(CostComparisonStrategy()).render(None, mm, mp, None, None) # no report id
	# 	# 	outputs['count'].append(0)
	# 	# 	outputs['figs'].append(none) # will be None and will not create a pdf or jpegs
	# 	# 	outputs['headers'].append(header)
	# 	# 	outputs['dfs'].append(df_dict)

	# 	# 	return outputs
	# 	raise NotImplementedError

	# 	# verify no issues running Tally
	# 	try:
	# 		self._updateProgressBar(0, message="Creating your reports...")

	# 		#master/presets dataframes, id to strategies dict
	# 		# master, presets, id_strategies = setup(master_path, report_data)
	# 		master, presets = setup(master_path)
	# 		# display pop up to ask for file save location
	# 		#   default save will be user dekstop
	# 		#   clicking cancel will return empty string and this process is aborted
	# 		savepath = askdirectory(parent=self.top, 
	# 			title='Save metric outputs to?', 
	# 			mustexist=True, 
	# 			initialdir=FileUtils.getDesktopPath())
	# 		if savepath == '': # abort generating outputs
	# 			#self.destroy() TODO determine what is best
	# 			self.hide() #hide the modal for next selection
	# 			return
	# 		metric_outputs = MetricOutputs(savepath) #handle pdf/jpegs/other reports

	# 		# create cost comparison in excel file
	# 		# outs = costComparison(master, presets)
	# 		# metric_outputs.produceMetricOutputs(outs) #cost comparison metric
			
	# 		# create rest of plots
	# 		#   handled individually to allow for multiple FY selections
	# 		#   70 percent left in load bar so divide by number of reports to output
	# 		start_progress = 25
	# 		self._updateProgressBar(start_progress)
	# 		percentage_increase = int(70/len(report_data))
	# 		for i, d in enumerate(report_data):
	# 			outputs = {'count':list(), 'figs':list(), 'headers':list(), 'dfs':list()}
	# 			fig, header, df_dict = ReportContext(Report.getReportByID(d['id'])).render(\
	# 				d['id'], master, presets, d['header'], d['fys'])

	# 			outputs['count'].append(i+1)
	# 			outputs['figs'].append(fig)
	# 			outputs['headers'].append(header)
	# 			outputs['dfs'].append(df_dict)
	# 			metric_outputs.produceMetricOutputs(outputs)

	# 			start_progress += percentage_increase
	# 			self._updateProgressBar(start_progress)
			
	# 		metric_outputs.finalizeOutputs()
	# 		self._updateProgressBar(100, "Tally is finished.")

	# 	except Exception as e:
	# 		print('ERROR')
	# 		import traceback
	# 		traceback.print_stack()
	# 		details = ("There appears to be an issue with the uploaded "
	# 			"file. It's possible there are missing columns or "
	# 			"data. Please verify all entries and try again."
	# 		)
	# 		MessageBox(self.root).display("Error", details, 'error')

	# 		self.hide()
	# 		return