import tkinter as tk
from tkinter import ttk as ttk
from functools import partial

from py_table_scroller import PyTableScroller
from gui_customization import GuiColors
from tally_reports import TallyReports
import report_strategy._utils as Utils

class ReportsTableScroller(PyTableScroller):
    #############################################################################
    # extension of scroller table for selecting reports                         #
    #############################################################################

    def __init__(self, frame, width, height, columns, weightings, widgets):
        '''
        Param: 
            main_frame - (tk.Frame) that scroller will be in
            width - int
            height - int
            columns - (list) of column names
            weightings - (list) of decimal weights summing to 1.0
            widgets - (list) of tkinter widgets in order
        '''
        super().__init__(frame, width, height, columns, weightings, widgets)
        self.selections = dict() # selections for reports

        self.standard_fy = list()
        start = 14 #beginning FY
        end = int(Utils.getCurrentFiscalYear()[2:4]) #year after 'FY'
        for i in range(start, end+1+4): #include current year and another four for 5 year plan
            self.standard_fy.append('FY'+str(i))

    def populate(self):
        ''' populate table with title, description, and fy ranges presets '''
        # add varying fy selections for different reports here..

        for report_id, headers in TallyReports.REPORTS.items():
            super().addRow(report_id, headers['title'], headers['description'], self.standard_fy)

    def _addRow(self, row_frame, *args, **kwargs):
        ''' implemented abstract method to add a new table row 
        Args:
            id of report (int)
            title of report (str)
            description of report (str)
            fiscal year list (list) containing from 'FY14' current
                FY plus 4 years (5 year plan outlook)
        Kwargs: not implemented
        '''
        id_, title, description, fy_range = args[0], args[1], args[2], args[3]
        space_in_row = 5

        w = int(self.row_width*self.weightings[0])
        f1 = tk.Frame(row_frame, bg=self.row_color)
        f1.grid(row=0, column=0, padx=1, sticky='nsew')
        a = tk.Label(f1, text=title, bg=self.row_color, wraplength=w-2)
        a.pack(expand=True, fill=tk.BOTH, pady=space_in_row)

        w = int(self.row_width*self.weightings[1])
        f2 = tk.Frame(row_frame, bg=self.row_color)
        f2.grid(row=0, column=1, padx=1, sticky='nsew')
        b = tk.Label(f2, text=description, bg=self.row_color, wraplength=w-2)
        b.pack(expand=True, fill=tk.BOTH, pady=space_in_row)

        f3 = tk.Frame(row_frame, bg=self.row_color)
        f3.grid(row=0, column=2, padx=1, sticky='nsew')
        f3.grid_rowconfigure(0, weight=1, pad=0)
        f3.grid_columnconfigure(0, weight=1, pad=0)
        f3.grid_propagate(False)
        f3_1 = tk.Frame(f3, bg=self.row_color, height=15)
        f3_1.grid(row=0, column=0, sticky='ew', pady=space_in_row)
        start = tk.StringVar()
        ttk.OptionMenu(f3_1, start, fy_range[0], *fy_range, \
            command=partial(self.updateMenuEnd, id_)).\
            pack(fill=tk.X, padx=10)
        
        f4 = tk.Frame(row_frame, bg=self.row_color)
        f4.grid(row=0, column=3, padx=1, sticky='nsew')
        f4.grid_rowconfigure(0, weight=1, pad=0)
        f4.grid_columnconfigure(0, weight=1, pad=0)
        f4.grid_propagate(False)
        f4_1 = tk.Frame(f4, bg=self.row_color, height=15)
        f4_1.grid(row=0, column=0, sticky='ew', pady=space_in_row)
        adjusted = ['N/A',] + fy_range[1:] #dont include same FY
        end = tk.StringVar()
        end_menu = ttk.OptionMenu(f4_1, end, adjusted[0], *adjusted)
        end_menu.pack(fill=tk.X, padx=10)

        f5 = tk.Frame(row_frame, bg=self.row_color)
        f5.grid(row=0, column=4, padx=1, sticky='nsew')
        var1 = tk.BooleanVar(value=False)
        tk.Checkbutton(f5, text='', variable=var1, bg=self.row_color)\
            .pack(expand=True, fill=tk.Y)

        f6 = tk.Frame(row_frame, bg=self.row_color)
        f6.grid(row=0, column=5, padx=1, sticky='nsew')
        var2 = tk.BooleanVar(value=False)
        tk.Checkbutton(f6, text='', variable=var2, bg=self.row_color)\
            .pack(expand=True, fill=tk.Y)

        selection = [id_, start, end, end_menu, f4_1, var1, var2, \
            title, description]
        self.selections[id_] = selection

    def updateMenuEnd(self, report_id, selection):
        ''' remove previous 'end' FY menu and update for ease of selection
        Param:
            report_id - (int)
            NOTE this seems to be passed by tkinter OptionMenu by default
            selection - tk.StringVar().get() value of menu
        '''
        # tuple of data at report id
        data = self.selections[report_id]
        start = data[1].get() # tk.StringVar val
        end = data[2].get() #tk.StringVar val
        menu = data[3]  #tk.OptionMenu
        frame = data[4] # tk.Frame

        # create updated end list
        for i, fy in enumerate(self.standard_fy):
            if fy == start:
                index = i
                break
        new_list = ['N/A',] + self.standard_fy[index+1:]

        # reselect the old selection in end if it is available
        new_selection = new_list[0] #default selection
        for i, sel in enumerate(new_list):
            if end == sel: #found selection
                new_selection = new_list[i]
                break
        
        menu.pack_forget()
        menu = ttk.OptionMenu(frame, data[2], new_selection, *new_list)
        menu.pack(fill=tk.X, padx=10)
        self.selections[report_id][3] = menu #overwrite menu