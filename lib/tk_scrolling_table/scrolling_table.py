"""
Abstract base class for creating a resizeable table.

Created on  Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional, Tuple, Any
from functools import wraps

import tkinter as tk
from tkinter import ttk as ttk

from .settings import TableSettings
from ._table_rows import _TableRows, RowKey
from ._row import _DynamicRow
from .events import EventBinding
from .widgets import Widgets, AnyWidget
from .bindings import Bindings


class ScrollingTable(ABC):
	###########################################################################
	# abstract scroller objects allows extensions for table                   #
	# requires frame that scroller is being placed in                         #
	# only scrolls in Y direction                                             #
	###########################################################################
	__slots__ = ('settings', 'canvas', 'canvas_frame', '_table_rows')

	def __init__(self, parent: tk.Frame, settings: TableSettings):
		""" init scrolling table

		:param parent: frame table will be placed in
		:type parent: tk.Frame
		:param settings: all settings for the table
		:type settings: TableSettings
		"""
		self.settings = settings
		# all indexes of columns
		bg_update_indexes = [x for x in range(0, len(settings.column_names))]
		self._table_rows = _TableRows(self.settings.colors, bg_update_indexes)

		# keep canvas references for updates
		self.canvas, self.canvas_frame = \
			ScrollingTable._configureOuterTable(parent, settings)
		self.canvas.bind(sequence='<Configure>', func=self._windowSized)

	@staticmethod
	def _configureOuterTable(frame: tk.Frame, table_settings: TableSettings
		) -> Tuple[tk.Canvas, tk.Frame]:
		""" setup for table frames, scroller, column names, column weightings,
		and canvas/canvas_frame.

		:param frame: parent frame
		:type frame: tk.Frame
		:param table_settings: table settings
		:type table_settings: TableSettings
		:return: canvas and canvas frame for widget handling
		:rtype: Tuple[tk.Canvas, tk.Frame]
		"""
		header_frame = tk.Frame(frame, height=table_settings.HEADER_HEIGHT)
		header_frame.pack(anchor=tk.N, expand=False, fill=tk.X)

		# align scroller to blank frame vice last column
		blank_frame = tk.Frame(header_frame, 
			width=table_settings.SCROLLER_WIDTH, height=
			table_settings.HEADER_HEIGHT, bg=table_settings.colors.header)
		blank_frame.pack(side=tk.RIGHT, expand=False)

		# column names and weights
		columns_frame = tk.Frame(header_frame, bg=table_settings.colors.header)
		columns_frame.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)
		columns_frame.grid_rowconfigure(0, weight=1, pad=0, uniform='row')
		# configure grid and place each label
		for i, w in enumerate(table_settings.column_weights):
			columns_frame.grid_columnconfigure(i, weight=int(w), \
				pad=0, uniform='column')
			tk.Label(columns_frame, text=table_settings.column_names[i], 
				bg=table_settings.colors.header, fg='white')\
				.grid(row=0, column=i)

		# table body (rows and scrollbar)
		frm_lower = tk.Frame(frame)
		frm_lower.pack(side=tk.BOTTOM, expand=True, fill=tk.BOTH)

		# scrollbar
		scrollbar = ttk.Scrollbar(frm_lower)
		scrollbar.pack(side=tk.RIGHT, fill=tk.Y, expand=False)
		canvas = tk.Canvas(frm_lower, bg='white')
		scrollbar.configure(command=canvas.yview)
		canvas.configure(yscrollcommand=scrollbar.set)
		#does not need to be packed
		canvas_frame = tk.Frame(canvas, bg='white')
		canvas.pack(fill=tk.BOTH, expand=True)

		return (canvas, canvas_frame) # return canvas objects for reference

	def _windowSized(self, event: tk.Event):
		""" update canvas size on window change event
		NOTE Width is only adjusted after users creates binding. event_generate
			does not report proper width so last width is saved. height of 
			canvas determined by sum of tallest row widgets.
		:param event: resize or move tkinter event called from Configure
		sequence binding.
		:type event: tk.Event
		"""
		# store in case no event width provided
		#	retrieved from canvas frame
		if event.width != 0:
			self.settings.geo.width = event.width
		self.settings.geo.height = self._table_rows.rowHeightSum()

		self.canvas.delete('all')
		self.canvas_frame.configure(height=self.settings.geo.height)
		
		self.canvas.create_window(0, 0, width=self.settings.geo.width,
			height=self.settings.geo.height, window=self.canvas_frame, 
			anchor=tk.NW)
		
		self._refresh()

	def addRow(self, *args, row_key: Optional[str]=None, **kwargs):
		""" Add a row to the table
		Args and Kwargs are passed to the implemented _addRow for any
		additional parameters.

		:param row_key: key to reference row by, defaults to None
		:type row_key: Optional[str], optional
		"""
		# setup row
		row_frame = tk.Frame(self.canvas_frame, bg='white'
			, pady=self.settings.ROW_PADDING/2)
		for i, weight in enumerate(self.settings.column_weights):
			row_frame.grid_columnconfigure(i, weight=int(weight*100), pad=0, \
				uniform='column') #minsize=
		row_frame.grid_rowconfigure(0, weight=1, pad=0, minsize=\
			self.settings.ROW_MIN_HEIGHT, uniform='row')
		row_frame.pack(expand=True, fill=tk.X, anchor=tk.N)
		# add widgets to row
		# returns widgets, function bindings, and determining height widget
		#TODO height widget should not override min height of row which it is currently
		widgets, bindings, height_widget = \
			self._addRow(row_frame, *args, row_key=row_key, **kwargs) #widgets defined in frame

		# reference row widgets
		self._table_rows.addRowReference(
			_DynamicRow(row_frame, self.settings.colors.current, widgets, bindings, height_widget),
			key=row_key
		)

		self.settings.colors.updateRowColor() # swap primary and alternate
		self._refresh()

	@abstractmethod
	def _addRow(self, row_frame: tk.Frame, *args, 
		row_key: Optional[RowKey]=None, **kwargs) \
		-> Tuple[Widgets, Bindings|None, AnyWidget]:
		"""ABSTRACT METHOD
		Implement to add any and all custom widgets within a concrete table
		row. Args and kwargs can be added for any additional parameters.

		:param row_frame: the frame for the row to reside in
		:type row_frame: tk.Frame
		:param row_key: frame supplied for row widgets to reside in, 
		defaults to None
		:type row_key: Optional[RowKey], optional
		:return: widgets and event bindings, if any, to be added to row
		reference. Widget with heighest height for height update reference.
		:rtype: Tuple[Widgets, Bindings|None, AnyWidget]
		"""
		pass

	def deleterowsetup(func: function) -> Any:
		"""WRAPPER METHOD
		applied to abstract method deleteRow to complete all basic deletion
		tasks prior to custom deletion logic.

		:param func: deleteRow function
		:type func: function
		:return: args and kwargs of wrapping function
		:rtype: Any
		"""
		@wraps(func)
		def _callDelete(self, *args, **kwargs):
			# Default to -1 if not provided
			row_key = kwargs.get('row_key', -1)  
			# delete row and redraw table
			self._table_rows.dropRowReference(row_key)
			self._refresh()
			#update height dimensions, would leave last row empty if not called
			self.canvas.event_generate('<Configure>', when='tail') 

			# call the wrapping function
			return func(self, *args, **kwargs)
		return _callDelete
	
	@abstractmethod
	@deleterowsetup
	def deleteRow(self, *args, row_key: RowKey = -1, **kwargs):
		"""ABSTRACT METHOD
		NOTE deleterowsetup must be applied as decorator in concrete class
		delete row by key

		:param row_key: supplied key to reference in _TableRows. -1 will be 
		last row by default, defaults to -1
		:type row_key: RowKey, optional
		"""
		pass

	def _refresh(self):
		""" will update scroll area based off canvas size """
		self.canvas.configure(scrollregion=self.canvas.bbox('all'))

	@property
	def current_bg(self) -> str:
		"""helper method for current background color assigned in table
		settings.

		:return: hex color string of current row color
		:rtype: str
		"""
		return self.settings.colors.current
	


# 	===========



# class PyTableScroller(object):
#     ######################################################
#     # abstract scroller objects allows extensions for table
#     # only requires frame that scroller is being placed in
#     # only scrolls in Y direction
#     ######################################################


#     def __init__(self, main_frame, width, height, columns, weightings, widgets, alternates=list()):
#         ''' create scroller object
#         Param: 
#             main_frame - (tk.Frame) that scroller will be in
#             width - int
#             height - int
#             columns - (list) of column names
#             weightings - (list) of decimal weights summing to 1.0
#             widgets - (list) of tkinter widgets in order
#         '''
#         def createHeaderFrame(frame, width):
            
#             header_color = '#5f5e61' #'#595959'
#             myfont = font.Font(family='Helvetica',size=12, weight='bold')
#             border_space = 5
#             scroll_header_frame = tk.Frame(frame, width=width, height=PyTableScroller.HEADER_HEIGHT)
#             scroll_header_frame.pack_propagate(False)

#             #space in header before main columns
#             tk.Frame(scroll_header_frame, bg=header_color, width=border_space,\
#                 height=PyTableScroller.HEADER_HEIGHT).pack(side=tk.LEFT)

#             # main column frame adjusted for scroller to the right
#             adjusted_width = width - PyTableScroller.SCROLLER_WIDTH - (border_space*2)
#             columns_frame = tk.Frame(scroll_header_frame, bg=header_color, width=adjusted_width, \
#                 height=PyTableScroller.HEADER_HEIGHT)
#             columns_frame.pack_propagate(False)

#             for i, text in enumerate(self.columns):
#                 weight = self.weightings[i]
#                 col = tk.Frame(columns_frame, bg=header_color, width=int(adjusted_width*weight), \
#                     height=PyTableScroller.HEADER_HEIGHT)
#                 col.pack_propagate(False)
#                 col.pack(side=tk.LEFT)
#                 tk.Label(col, text=text, bg=header_color, fg='white', font=myfont) \
#                     .pack(pady=5) #standard label height is 20
#             columns_frame.pack(side=tk.LEFT)

#             #space in header after main columns
#             tk.Frame(scroll_header_frame, bg=header_color, width=PyTableScroller.SCROLLER_WIDTH+border_space+2,\
#                 height=PyTableScroller.HEADER_HEIGHT).pack(side=tk.LEFT)
            
#             return scroll_header_frame

#         if len(columns) != len(weightings) or len(columns) != len(widgets):
#             return
#         elif len(alternates) > 0:
#             if len(columns) != len(alternates):
#                 return

#         self.columns = columns
#         self.weightings = weightings
#         self.widgets = widgets
#         self.alternates = alternates
#         self.row_color = PyTableScroller.COLOR_1 #start out row on first color

#         # create table header
#         self.scroll_header_frame = createHeaderFrame(main_frame, width)

#         # create table body
#         height = height - PyTableScroller.HEADER_HEIGHT
#         self.scroll_body_frame = tk.Frame(main_frame, width=width, height=height)
#         self.scroll_body_frame.pack_propagate(False)

#         #frame to left of scrollbar
#         f = tk.Frame(self.scroll_body_frame, bg='white', width=width-PyTableScroller.SCROLLER_WIDTH, \
#             height=height, bd=1)
#         f.pack_propagate(False)
#         f.pack(side=tk.LEFT)
#         self.canvas = tk.Canvas(f, bg='white')
#         #scrollbar
#         self.scrollbar = ttk.Scrollbar(self.scroll_body_frame, command=self.canvas.yview)
#         #bind canvas to scrollbar
#         self.canvas.configure(yscrollcommand=self.scrollbar.set)#assign scrollbar
        
#         # put frame window in canvas
#         self.row_width = width - PyTableScroller.SCROLLER_WIDTH - 6 #offset for border and scroller to right
#         self.canvas_frame = tk.Frame(self.canvas, width=self.row_width) #no height since modify as rows added
#         # 2 offset for border
#         self.canvas.create_window((2,2), window=self.canvas_frame, anchor='nw') 
 
#     def pack(self):
#         self.scroll_header_frame.pack(side=tk.TOP, anchor=tk.W)
#         self.scroll_body_frame.pack(side=tk.TOP)
#         self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
#         self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

#     def addRow(self, *args, **kwargs):
#         ''' public method to add row
#         Param: args and kwargs depending on need
#         Returns: user object
#         '''
      
#         space_between_rows = 2
#         row_frame = tk.Frame(self.canvas_frame, bg='white', width=self.row_width, pady=space_between_rows)
#         for i, weight in enumerate(self.weightings):
#             row_frame.grid_columnconfigure(i, weight=int(weight*100), pad=0, \
#                 minsize=int(self.row_width*weight))
#         row_frame.grid_rowconfigure(0, weight=1, pad=0, minsize=45)
                
#         self._addRow(row_frame, *args, **kwargs)#add widget
#         row_frame.pack()
#         self._refresh()#refresh the main frame and scroll area


#     def _refresh(self):
#         ''' will update scroll area after widgets are added '''
#         #update as it would ordinarily only occur after the next refresh
#         self.scroll_body_frame.update()
#         self.scroll_body_frame.update_idletasks()
#         self.canvas.configure(scrollregion=self.canvas.bbox('all'))







# import tkinter as tk
# from tkinter import ttk as ttk
# from functools import partial

# from widgets.py_table_scroller import PyTableScroller
# from tally_reports import TallyReports
# from report_strategy.fy_cy import FYCYLabels

# class ReportsTableScroller(PyTableScroller):
# 	#############################################################################
# 	# extension of scroller table for selecting reports                         #
# 	#############################################################################

# 	def __init__(self, frame, width, height, columns, weightings, widgets):
# 		'''
# 		Param: 
# 			main_frame - (tk.Frame) that scroller will be in
# 			width - int
# 			height - int
# 			columns - (list) of column names
# 			weightings - (list) of decimal weights summing to 1.0
# 			widgets - (list) of tkinter widgets in order
# 		'''
# 		super().__init__(frame, width, height, columns, weightings, widgets)
# 		self.selections = dict() # selections for reports

# 		# start year up to five year plan in future
# 		self.standard_fy = FYCYLabels.allLabels()

# 	def populate(self):
# 		''' populate table with title, description, and fy ranges presets '''
# 		# add varying fy selections for different reports here..

# 		for report_id, headers in TallyReports.REPORTS.items():
# 			super().addRow(report_id, headers['title'], headers['description'], self.standard_fy)

# 	def _addRow(self, row_frame, *args, **kwargs):
# 		''' implemented abstract method to add a new table row 
# 		Args:
# 			id of report (int)
# 			title of report (str)
# 			description of report (str)
# 			fiscal year list (list) containing from 'FY14' current
# 				FY plus 4 years (5 year plan outlook)
# 		Kwargs: not implemented
# 		'''
# 		id_, title, description, fy_range = args[0], args[1], args[2], args[3]
# 		space_in_row = 5

# 		w = int(self.row_width*self.weightings[0])
# 		f1 = tk.Frame(row_frame, bg=self.row_color)
# 		f1.grid(row=0, column=0, padx=1, sticky='nsew')
# 		a = tk.Label(f1, text=title, bg=self.row_color, wraplength=w-2)
# 		a.pack(expand=True, fill=tk.BOTH, pady=space_in_row)

# 		w = int(self.row_width*self.weightings[1])
# 		f2 = tk.Frame(row_frame, bg=self.row_color)
# 		f2.grid(row=0, column=1, padx=1, sticky='nsew')
# 		b = tk.Label(f2, text=description, bg=self.row_color, wraplength=w-2)
# 		b.pack(expand=True, fill=tk.BOTH, pady=space_in_row)

# 		f3 = tk.Frame(row_frame, bg=self.row_color)
# 		f3.grid(row=0, column=2, padx=1, sticky='nsew')
# 		f3.grid_rowconfigure(0, weight=1, pad=0)
# 		f3.grid_columnconfigure(0, weight=1, pad=0)
# 		f3.grid_propagate(False)
# 		f3_1 = tk.Frame(f3, bg=self.row_color, height=15)
# 		f3_1.grid(row=0, column=0, sticky='ew', pady=space_in_row)
# 		start = tk.StringVar()
# 		ttk.OptionMenu(f3_1, start, fy_range[0], *fy_range, \
# 			command=partial(self.updateMenuEnd, id_)).\
# 			pack(fill=tk.X, padx=10)
		
# 		f4 = tk.Frame(row_frame, bg=self.row_color)
# 		f4.grid(row=0, column=3, padx=1, sticky='nsew')
# 		f4.grid_rowconfigure(0, weight=1, pad=0)
# 		f4.grid_columnconfigure(0, weight=1, pad=0)
# 		f4.grid_propagate(False)
# 		f4_1 = tk.Frame(f4, bg=self.row_color, height=15)
# 		f4_1.grid(row=0, column=0, sticky='ew', pady=space_in_row)
# 		adjusted = ['N/A',] + fy_range[1:] #dont include same FY
# 		end = tk.StringVar()
# 		end_menu = ttk.OptionMenu(f4_1, end, adjusted[0], *adjusted)
# 		end_menu.pack(fill=tk.X, padx=10)

# 		f5 = tk.Frame(row_frame, bg=self.row_color)
# 		f5.grid(row=0, column=4, padx=1, sticky='nsew')
# 		var1 = tk.BooleanVar(value=False)
# 		tk.Checkbutton(f5, text='', variable=var1, bg=self.row_color)\
# 			.pack(expand=True, fill=tk.Y)

# 		f6 = tk.Frame(row_frame, bg=self.row_color)
# 		f6.grid(row=0, column=5, padx=1, sticky='nsew')
# 		var2 = tk.BooleanVar(value=False)
# 		tk.Checkbutton(f6, text='', variable=var2, bg=self.row_color)\
# 			.pack(expand=True, fill=tk.Y)

# 		selection = [id_, start, end, end_menu, f4_1, var1, var2, \
# 			title, description]
# 		self.selections[id_] = selection

# 	def updateMenuEnd(self, report_id, selection):
# 		''' remove previous 'end' FY menu and update for ease of selection
# 		Param:
# 			report_id - (int)
# 			NOTE this seems to be passed by tkinter OptionMenu by default
# 			selection - tk.StringVar().get() value of menu
# 		'''
# 		# tuple of data at report id
# 		data = self.selections[report_id]
# 		start = data[1].get() # tk.StringVar val
# 		end = data[2].get() #tk.StringVar val
# 		menu = data[3]  #tk.OptionMenu
# 		frame = data[4] # tk.Frame

# 		# create updated end list
# 		for i, fy in enumerate(self.standard_fy):
# 			if fy == start:
# 				index = i
# 				break
# 		new_list = ['N/A',] + self.standard_fy[index+1:]

# 		# reselect the old selection in end if it is available
# 		new_selection = new_list[0] #default selection
# 		for i, sel in enumerate(new_list):
# 			if end == sel: #found selection
# 				new_selection = new_list[i]
# 				break
		
# 		menu.pack_forget()
# 		menu = ttk.OptionMenu(frame, data[2], new_selection, *new_list)
# 		menu.pack(fill=tk.X, padx=10)
# 		self.selections[report_id][3] = menu #overwrite menu