"""
Builder object inheritting from AbsFrameBuilder.
Generates main GUI portion of Tally.
Displays table of report selections, sets path to master_path for data access,
and assists in initiating generation of reports.

Created on 7 Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
import tkinter as tk
from tkinter import ttk as ttk
from tkinter.filedialog import askopenfilename

from ._abstract_builder import AbsFrameBuilder
from lib.gui import MessageBox, GuiColors, ImageUtil
from widgets import ReportSelectionTable
from modals import ReportGeneratorModal
from report_strategy import Report
from lib.tk_scrolling_table import TableSettings

from typing import TYPE_CHECKING
if TYPE_CHECKING:
	from lib.tk_scrolling_table import ScrollingTable
	from widgets import SelectionsDict

class MainBuilder(AbsFrameBuilder):
	__slots__ = ("generator", "master_path", "frame", "table")

	def frameGridLayout(self):
		"""ABSTRACT METHOD
		Create grid layout for primary frame.
		"""
		self.frame.grid_columnconfigure(0, weight=1, pad=0, uniform="column")
		self.frame.grid_rowconfigure(0, weight=12, pad=0, uniform="row")
		self.frame.grid_rowconfigure(1, weight=80, pad=0, uniform="row")
		self.frame.grid_rowconfigure(2, weight=8, pad=0, uniform="row")
		
	def frameLogic(self):
		"""ABSTRACT METHOD
		Create any additional class parameters, traced vars, method calls
		"""
		self.table: ScrollingTable = None # instantiated in frameWidgets
		self.master_path: tk.StringVar = tk.StringVar(value="")
		self.generator: ReportGeneratorModal = ReportGeneratorModal(self.root, 
			self._refreshGenerator, self.fonts)

	def frameWidgets(self):
		"""ABSTRACT METHOD
		Widgets initialized in parent frame.
		"""
		def placeReportTable(parent: tk.Frame):
			"""Inner function to handle ReportSelectionTable placement.

			:param parent: Frame table will be placed in
			:type parent: tk.Frame
			"""
			settings: TableSettings = TableSettings(
				("Title", "Description", "Start Year", "End Year", "Include"), \
				(20, 55, 10, 10, 5),
				wrap_indexes=(0, 1,))
			self.table = ReportSelectionTable(parent, settings)
			i = 0
			start = 7
			for report_member in Report.allReports():
				if i <= start:
					i +=1
					continue
				self.table.addRow(report_member.title, 
					report_member.description, report_member.default_include, 
					row_key=report_member.report_num)
				
				if i == 15:
					break #TODO working dont need to constantly rerender gui
				i += 1
				
				

		# tally icon vars
		tal_p = 10
		tal_ratio = 0.12

		frm0 = tk.Frame(self.frame, bg=self.BG)
		frm0.grid(row=0, column=0, sticky="nsew", padx=10, pady=(tal_p, 0))
		frm0.grid_rowconfigure(0, weight=1, pad=0, uniform="row")
		frm0.grid_columnconfigure(0, weight=30, pad=0, uniform="column")
		frm0.grid_columnconfigure(1, weight=50, pad=0, uniform="column")
		frm0.grid_columnconfigure(2, weight=30, pad=0, uniform="column")
		frm0.grid_propagate(False)

		# title
		frm0_1 = tk.Frame(frm0, bg=self.BG)
		frm0_1.grid(row=0, column=0, sticky="nsew")
		tk.Label(
			frm0_1,
			text="Select one or more reports to generate:",
			font=self.fonts.get("FONT12B"),
			fg=self.FG,
			bg=self.BG,
		).pack(side=tk.BOTTOM, anchor=tk.W, padx=(30, 0))

		# icon
		tally_height = int(self.geo.height * tal_ratio) - tal_p - 2
		frm0_2 = tk.Frame(frm0, bg=self.BG)
		frm0_2.grid(row=0, column=1, sticky="nsew")
		# ratio of height and padding accounted for
		
		frm0_2 = tk.Frame(frm0, bg=self.BG)
		frm0_2.grid(row=0, column=1, sticky="nsew")
		frm0_2_base = tk.Frame(frm0_2)
		frm0_2_base.pack(fill=tk.Y)
		frm0_2_1 = tk.Frame(frm0_2_base)
		frm0_2_1.pack(side=tk.LEFT)
		img = ImageUtil.iconPilImageTk(tally_height, tally_height)
		ImageUtil.placeCanvasIconInParent(frm0_2_1, img, self.BG, tally_height, 
			tally_height)

		# tally text
		frm0_2_2 = tk.Frame(frm0_2_base, bg=self.BG)
		frm0_2_2.pack(side=tk.RIGHT, fill=tk.Y)
		tk.Label(
			frm0_2_2,
			text="Tally",
			font=self.fonts.get("FONTXB"),
			fg=self.FG,
			bg=self.BG,
			pady=0,
			height=0,
			bd=0,
		).pack(anchor="s", side=tk.BOTTOM, padx=(8, 0))

		# table frame
		frm1 = tk.Frame(self.frame, bg=self.BG)
		frm1.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
		frm1.pack_propagate(False)
		frm1_1 = tk.Frame(frm1)
		frm1_1.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True, pady=5, padx=20)

		# report table
		placeReportTable(frm1_1)

		# lower frame
		frm2 = tk.Frame(self.frame, bg=self.BG)
		frm2.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))
		frm2.grid_propagate(False)
		frm2.grid_rowconfigure(0, weight=1, pad=0, uniform="row")
		frm2.grid_columnconfigure(0, weight=80, pad=0, uniform="column")
		frm2.grid_columnconfigure(1, weight=20, pad=0, uniform="column")
		# select master file
		frm2_1 = tk.Frame(frm2, bg=self.BG)
		frm2_1.pack_propagate(False)
		frm2_1.grid(row=0, column=0, sticky="nsew")
		ttk.Button(
			frm2_1, text="Upload Metrics Master", command=self._setMasterFile
		).pack(side=tk.LEFT, anchor="n", padx=(30, 0))
		tk.Label(
			frm2_1,
			textvariable=self.master_path,
			font=self.fonts.get("FONT10B"),
			fg=self.FG,
			bg=self.BG,
			anchor="e",
		).pack(side=tk.LEFT, anchor="n", pady=5, padx=(20, 0))
		# run report generator
		frm2_2 = tk.Frame(frm2, bg=self.BG)
		frm2_2.pack_propagate(False)
		frm2_2.grid(row=0, column=1, sticky="nsew")
		generate_button = tk.Button(
			frm2_2,
			text="Generate Reports",
			bg=GuiColors.AMBER,
			relief="flat",
			bd=0,
			borderwidth=0,
			padx=10,
			pady=5,
			height=1,
			font=self.fonts.get("FONT14"),
		)
		generate_button.configure(command=self._initiateGenerator)
		generate_button.pack(side=tk.RIGHT, anchor="s", padx=(0, 20))

	def _setMasterFile(self):
		"""overwrite metrics master path 
		if user makes no selection the previous selection is left unaffected
		"""
		# string path to excel file
		master = askopenfilename(
			parent=self.root, title="Select the most recent metrics master file."
		)
		if master != "":
			self.master_path.set(master)

	def _refreshGenerator(self):
		""" Creates new ReportGenerator object so that it can be hidden/shown
		as needed after completion.
		"""
		self.generator.destroy()
		self.generator = ReportGeneratorModal(self.root, 
			self._refreshGenerator, self.fonts)

	def _initiateGenerator(self):
		current_selection_dict: SelectionsDict = self.table.includedSelections()

		if not current_selection_dict:
			MessageBox(self.root).display("Error", "Please make a report selection.", "warning")
			return

		if self.master_path.get() == "":
			MessageBox(self.root).display("Error", "Please select the most recent metrics master file.", "warning")
			return

		# Proceed with the generation
		selected_reports: list[Report] = \
			Report.getReportsByIDs(current_selection_dict.keys())
		selected_reports = Report.getReportsByIDs((8,)) #TODO remove after testing
		print('selected reports: ', selected_reports)
		self.generator.produceOutputs(self.master_path.get(), selected_reports,\
			current_selection_dict)
		

	# def generateReports(self):
	# TODO remove once implement title cleanup
	# 	"""setup for user selections in generating reports
	# 	will pass a directory path to master and a dictionary of report ids
	# 			to fy lists when completed
	# 	calls generator.ReportGenerator to complete execution
	# 	"""

	# 	def getAlteredTitle(t):
	# 		"""remove all characters not allowed in pdf title, jpegs, excel sheets
	# 		Param:
	# 				t - (str) title
	# 		Returns:
	# 				(str) with all problematic characters removed
	# 		"""

	# 		# replace all characters not allowed
	# 		bad_chars = ["*", "?", "/", "\\", "[", "]"]
	# 		for char in bad_chars:
	# 			t = t.replace(char, "")
	# 		t = t.replace(":", "\uA789")  # replace with printable colon

	# 		return t

	# 	out = list()  # all info for creating reports and supporting data
	# 	# data = [id_, start, end, end_menu, f4_1, var1, var2, title, description]
	# 	for report_id, data in self.table.selections.items():
	# 		if data[5].get() == True:  # include report
	# 			# create list of fys for report
	# 			start = int(data[1].get()[2:4])
	# 			end_sel = data[2].get()
	# 			if end_sel != "N/A":
	# 				end = int(end_sel[2:4])  # going span of fy
	# 			else:
	# 				end = start  # only covering single year

	# 			fy_list = list()
	# 			for i in range(start, end + 1):  # include last FY
	# 				fy_list.append("FY" + str(i))

	# 			# [id, title, description]
	# 			header = [report_id, getAlteredTitle(data[7]), data[8]]

	# 			# split up reports if desired
	# 			if data[6].get() == True:
	# 				for fy in fy_list:
	# 					fl = [
	# 						fy,
	# 					]  # list of single fy
	# 					out.append({"id": report_id, "fys": fl, "header": header})
	# 			else:
	# 				out.append({"id": report_id, "fys": fy_list, "header": header})

	# 	if self.master_path.get() == "":
	# 		message = "Please select the most recent metrics master file."
	# 		MessageBox(self.root).display('Error', message, 'warning')
	# 		return
	# 	elif len(out) == 0:
	# 		message = 'Please make a report selection in the "Include" column.'
	# 		MessageBox(self.root).display('Error', message, 'warning')
	# 		return
	# 	else:
	# 		self.generator.unhide()
	# 		self.generator.generate(self.master_path.get(), out)

	def cleanup(self):
		"""ABSTRACT METHOD
		implement if any memory or file deletion, etc is needed upon program
		exit
		"""
		self.generator.destroy()
