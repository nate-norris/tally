"""
Builder object inheritting from AbsFrameBuilder.
Generates main GUI portion of Tally.

Created on 7 Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
import tkinter as tk
from tkinter import ttk as ttk
from tkinter.filedialog import askopenfilename

from gui import iconPilImageTk, placeCanvasIconInParent, MessageBox, GuiColors
from builders.builder_abstract import AbsFrameBuilder
from widgets.reports_table import ReportsTableScroller
from generator import ReportGenerator

from tally_reports import TallyReports
from report_strategy.fy_cy import FYCYLabels
from gui.table import TableSettings
from widgets.selection_table import ReportSelectionTable

class MainBuilder(AbsFrameBuilder):
	###########################################################################
	# builder pattern implemented for Tally                                   #
	###########################################################################
	__slots__ = ('frame', 'table', 'master_path', 'generator', 'img')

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
		self.table = None # instantiated in frameWidgets
		self.master_path = tk.StringVar(value="")
		self.generator = ReportGenerator(self.root, self.refreshModal, 
			self.fonts)

	def frameWidgets(self):
		"""ABSTRACT METHOD
		Widgets initialized in parent frame.
		"""
		def placeReportTable(parent):
			fys = FYCYLabels.allLabels()
			settings = TableSettings(
				("Title", "Description", "Start Year", "End Year", "Include", "Split Year"), \
				(20, 40, 10, 10, 10, 10))
			self.table =ReportSelectionTable(frm1_1, settings)
			for report_id, headers in TallyReports.REPORTS.items():
				self.table.addRow(report_id, headers['title'], headers['description'], fys)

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
			font=self.fonts.FONT12B,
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
		self.img = iconPilImageTk(tally_height, tally_height)
		placeCanvasIconInParent(frm0_2_1, self.img, self.BG, tally_height, 
			tally_height)

		# tally text
		frm0_2_2 = tk.Frame(frm0_2_base, bg=self.BG)
		frm0_2_2.pack(side=tk.RIGHT, fill=tk.Y)
		tk.Label(
			frm0_2_2,
			text="Tally",
			font=self.fonts.FONTXB,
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

		#TODO working below to replace old table
		placeReportTable(frm1_1)
		

		#cols = ["Title", "Description", "Start FY", "End FY", "Include", "Split Year"]
		#wts = [0.2, 0.4, 0.1, 0.1, 0.1, 0.1]
		#widgets = [
		#	tk.Label,
		#	tk.Label,
		#	tk.OptionMenu,
		#	tk.OptionMenu,
		#	tk.Checkbutton,
		#	tk.Checkbutton,
		#]
		#self.table = ReportsTableScroller(
		#	frm1_1, self.geo.width - 20 - 40, self.geo.height, cols, wts, widgets
		#)
		#self.table.populate()
		#self.table.pack()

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
			font=self.fonts.FONT10B,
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
			font=self.fonts.FONT14,
		)
		generate_button.configure(command=self.generateReports)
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

	def refreshModal(self):
		self.generator.destroy()
		self.generator = ReportGenerator(self.root, self.refreshModal, self.fonts)

	def generateReports(self):
		"""setup for user selections in generating reports
		will pass a directory path to master and a dictionary of report ids
				to fy lists when completed
		calls generator.ReportGenerator to complete execution
		"""

		def getAlteredTitle(t):
			"""remove all characters not allowed in pdf title, jpegs, excel sheets
			Param:
					t - (str) title
			Returns:
					(str) with all problematic characters removed
			"""

			# replace all characters not allowed
			bad_chars = ["*", "?", "/", "\\", "[", "]"]
			for char in bad_chars:
				t = t.replace(char, "")
			t = t.replace(":", "\uA789")  # replace with printable colon

			return t

		out = list()  # all info for creating reports and supporting data
		# data = [id_, start, end, end_menu, f4_1, var1, var2, title, description]
		for report_id, data in self.table.selections.items():
			if data[5].get() == True:  # include report
				# create list of fys for report
				start = int(data[1].get()[2:4])
				end_sel = data[2].get()
				if end_sel != "N/A":
					end = int(end_sel[2:4])  # going span of fy
				else:
					end = start  # only covering single year

				fy_list = list()
				for i in range(start, end + 1):  # include last FY
					fy_list.append("FY" + str(i))

				# [id, title, description]
				header = [report_id, getAlteredTitle(data[7]), data[8]]

				# split up reports if desired
				if data[6].get() == True:
					for fy in fy_list:
						fl = [
							fy,
						]  # list of single fy
						out.append({"id": report_id, "fys": fl, "header": header})
				else:
					out.append({"id": report_id, "fys": fy_list, "header": header})

		if self.master_path.get() == "":
			message = "Please select the most recent metrics master file."
			MessageBox(self.root).display('Error', message, 'warning')
			return
		elif len(out) == 0:
			message = 'Please make a report selection in the "Include" column.'
			MessageBox(self.root).display('Error', message, 'warning')
			return
		else:
			self.generator.unhide()
			self.generator.generate(self.master_path.get(), out)

	def cleanup(self):
		"""ABSTRACT METHOD
		implement if any memory or file deletion, etc is needed upon program
		exit
		"""
		self.generator.destroy()
