# import threading as worker

import tkinter as tk
from tkinter import ttk as ttk

# report
from file_access.metrics_master import MetricsMaster
from file_access.presets import MetricsPresets
from file_access.current_file import CurrentFile
# generating reports
import report_strategy._utils as Utils
from report_strategy._graph import Graph
from report_strategy.cost import CostComparisonStrategy
from tally_reports import TallyReports
# report creation
from metric_outputs import MetricOutputs
# window
from gui_customization import GuiColors

class ReportGenerator(object):
    #############################################################################
	# class containing functionality for included reports and their associated  #
    #   fys                                                                     #
	#############################################################################
    def __init__(self, root, master_method, fonts):
        '''
        Param:
            root - ttk.ThemedTk
            master_method - modal caller method to refresh the generator
            gui_customization.GuiFonts
        '''
        self.root = root
        #create top window
        self.top = tk.Toplevel(root)
        self.top.title('Creating your metrics...')
        s_width = root.winfo_screenwidth()
        s_height = root.winfo_screenheight()
        width = int(s_width / 3)
        # height = int(s_height / 4)
        height = 150
        plus_x, plus_y = int(s_width/2-width/2), int(s_height/2-height/2)
        #set new dimensions
        geo_string = "{}x{}+{}+{}".format(width, height, plus_x, plus_y)
        self.top.geometry(geo_string)
        self.top.resizable(False, False) #lock in width and height
        self.top.protocol("WM_DELETE_WINDOW", master_method)

        frm = tk.Frame(self.top, bg=GuiColors.DARK_GREY)
        frm.grid_columnconfigure(0, weight=1, pad=0, uniform='column')
        frm.grid_rowconfigure(0, weight=40, pad=0, uniform='row')
        frm.grid_rowconfigure(1, weight=60, pad=0, uniform='row')
        frm.grid_propagate(False)
        frm.pack(fill=tk.BOTH, expand=True)

        frm0 = tk.Frame(frm, bg=GuiColors.DARK_GREY)#GuiColors.DARK_GREY
        frm0.grid(row=0, column=0, sticky='nsew', padx=15)
        frm0_1 = tk.Frame(frm0, bg=GuiColors.DARK_GREY)
        frm0_1.pack(expand=True, fill=tk.X)
        self.status = tk.StringVar(value='')
        self.last_job = None
        # self.thread_dots = worker.Timer(0.5, self.runThread, args=(self.status,), daemon=True)
        self.status_label = tk.Label(frm0_1, bg=GuiColors.DARK_GREY, fg=GuiColors.WHITE, \
            font=fonts.FONT12B, textvariable=self.status)
        self.status_label.pack(side=tk.LEFT, padx=(30,0))

        frm1 = tk.Frame(frm, bg=GuiColors.DARK_GREY)
        frm1.grid(row=1, column=0, sticky='nsew', padx=15)
        frm1_0 = tk.Frame(frm1, bg=GuiColors.DARK_GREY)
        frm1_0.pack(expand=True, fill=tk.X)
        # orient, cursor, length, mode, maximum, value, variable, phase
        self.p_val = tk.IntVar(value=0)
        ttk.Progressbar(frm1_0, orient=tk.HORIZONTAL, maximum=100, \
            mode='determinate', value=self.p_val.get(), variable=self.p_val)\
            .pack(fill=tk.X, padx=30, pady=(0, 15))

        self.hide()

    def destroy(self):
        self.top.destroy()
        del self
        # self.last_job = self._cancelRootJob(self.last_job)
        # import gc
        # print('in destroy:', self.thread_dots) #TODO determine thread killed = None
        # gc.collect()

    def hide(self):
        self.top.withdraw()

    def unhide(self):
        
        self.top.deiconify()
        self.top.update()
        self.top.update_idletasks()

    def generate(self, master_path, report_data):
        ''' run execution of reports
        Param:
            root - ttk.ThemedTk()
            master_path - (str) path to master file
            report_data - (list) containing (dict)
                contained dict has the following:
                    keys: 'id', 'fys', 'header'
                    values: (int), (list), (list) [id, title, description]
        '''

        def setup(m_p, r_d):
            ''' initial setup of dataframe objects and gathering what strategies 
                will be executed
            Args:
                m_p - (str) path to master file
                r_d - (list) of (dict) data
            Returns:
                (list) [pandas.Dataframe, pandas.Dataframe, list[report_strategy.AbsReportStrategy]]

            '''
            mm = MetricsMaster(m_p) #metrics master dataframe
            mp = MetricsPresets(m_p) #metrics presets dataframe

            # all strategies for tally, confirm which ones needed
            #   dict: report id (int) to strategy
            id_2_strategy = TallyReports.getIdsToStrategies()

            return mm, mp, id_2_strategy #, strategies_included

        def costComparison(mm, mp):
            '''
            Returns:
                (dict)
            '''
            # output items associated to each report
            # report will add 
            outputs = {'count':list(), 'figs':list(), 'headers':list(), 'dfs':list()} #all output items associated to each report
            
            # first sheet of cost comparison
            none, header, df_dict = Graph(CostComparisonStrategy()).generate(None, mm, mp, None, None) #no report id
            outputs['count'].append(0)
            outputs['figs'].append(none) # will be None and will not create a pdf or jpegs
            outputs['headers'].append(header)
            outputs['dfs'].append(df_dict)

            return outputs


        # verify no issues running Tally
        try:
 
            self.top.update_idletasks()

            #master/presets dataframes, id to strategies dict
            master, presets, id_strategies = setup(master_path, report_data)
            metric_outputs = MetricOutputs(CurrentFile()) #handle pdf/jpegs/other reports
            self.p_val.set(20)
            self.top.update_idletasks()

            # create cost comparison in excel file
            outs = costComparison(master, presets)
            metric_outputs.produceMetricOutputs(outs) #cost comparison metric
            self.p_val.set(25)
            self.top.update_idletasks()

            self.status.set('Creating your reports...')
            self.top.update_idletasks()

            # create rest of plots
            #   handled individually to allow for multiple FY selections
            percentage_increase = int(70/len(report_data))
            count = 25
            for i, d in enumerate(report_data):
                outputs = {'count':list(), 'figs':list(), 'headers':list(), 'dfs':list()}
                fig, header, df_dict = Graph(id_strategies[d['id']]).generate(\
                    d['id'], master, presets, d['header'], d['fys'])
                outputs['count'].append(i+1)
                outputs['figs'].append(fig)
                outputs['headers'].append(header)
                outputs['dfs'].append(df_dict)
                metric_outputs.produceMetricOutputs(outputs)

                count += percentage_increase
                self.p_val.set(count)
                self.top.update_idletasks()
            
            metric_outputs.finalizeOutputs()
            self.p_val.set(100)
            self.status.set('Tally is finished.')
            self.top.update_idletasks()

        except Exception as e:
            print(e)
            import traceback
            traceback.print_stack()

            message = "There appears to be an issue with the uploaded "
            message += "file. It's possible there are missing columns or "
            message += "data. Please verify all entries and try again."
            tk.messagebox.showerror(title="Error", message=message, parent=self.root)
            self.hide()
            return

    # def _updateLabel(self):
    #     ''' recursive method to update number of periods displayed
    #     after status label '''
    #     self.top.after(500, self._updateLabel)
    #     orig = self.status.get() #current label value

    #     # dots are how many in split aside from base text
    #     dot_count = len(orig.split('.'))-1
    #     if dot_count == 4: #reset periods
    #         dot_count = 0
    #     else:
    #         dot_count += 1 #increment periods

    #     # update label string
    #     new_val = orig.replace('.', '')+'.'*dot_count
    #     self.status.set(new_val)
    #     self.top.update()
    #     self.top.update_idletasks()

    # def _cancelRootJob(self, job_id):
    #     ''' cancels root method jobs by last id call 
    #     takes job_id in order to remain flexible
    #     only overwrites job id if exists
    #     Param:
    #         job_id - root.after id
    #     Returns:
    #         cancelled job id (None)
    #     '''
    #     if job_id: #not None
    #         try:
    #             self.top.after_cancel(job_id)#cancel next job
    #         except IndexError:
    #             pass #not last method id called
    #         job_id = None
    #     return job_id

    #____def runThread(self, *args):
    # ''' '''
    # #dont release until task complete
    # with worker.Lock():
    #     print('\ncalled')

    #     print(args[0])
    #     orig = args[0].get() #current label value
    #     print(orig)

    #     self.thread_dots = worker.Timer(0.5, self.runThread, args=(self.status,), daemon=True)
    #     self.thread_dots.start()
    #     print('finished it out')  



        

