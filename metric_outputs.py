import report_strategy._utils as Utils

from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt
from openpyxl import load_workbook
import xlsxwriter
import pandas as pd
import re


class MetricOutputs(object):
    #################################################################
    # produce all deliverables for metrics                          #
    # deliverables include single PDF of all reports, JPGs of each  #
    #       individual report, and excel files of supporting data   #
    # all deliverables are saved under 'Reports' directory and are  #
    #       named after the time of execution                       #
    #################################################################

    def __init__(self, current_file):
        '''
        Params:
            current_file - current working directory in Tally
        '''
        self.cf = current_file
        self.path = current_file.path+'\\Reports\\'+Utils.getCurrentDate()+' '+\
            Utils.convertColonPrintable(Utils.getCurrentTime())+'\\'
        self.cf.makeDirectory(self.path) #current day directory
        self.excel_file = self.path + 'supporting_data.xlsx'

    def produceMetricOutputs(self, outputs):
        ''' calls internal methods for pdfs, jpegs, and excel outputs
        all output data is passed together as each method has its own implementation of iterating
        Param:
            outputs - (dict) with following key values
                'figs' - (list) of matplotlib.figure.Figure
                'headers' - (list) for report heading [id, title, description]
                'dfs' - (list)  of (dict) containing titles to pandas.core.frame.DataFrames
        '''

        self._savePDF(outputs['figs'])
        self._saveJPG(outputs['figs'], outputs['headers'])
        self._saveDataHeaders(outputs['headers'], outputs['dfs'])
        self._saveDataFrames(outputs['dfs'], outputs['headers'])
        plt.close('all')

    def _savePDF(self, figs):
        ''' saves figs as one pdf
        Param: 
            figs - (list) of matplotlib.figure.Figure
        '''
        pdf = PdfPages(self.path+'metric_report.pdf')
        for fig in figs:
            if fig == None:
                continue
            pdf.savefig(fig)
        pdf.close()

    def _saveJPG(self, figs, headers):
        ''' saves figs as multiple jpegs: saved as id_name.jpeg
        Param: 
            figs - (list) of matplotlib.figure.Figure
        '''
        dirname = self.path + 'JPEGs\\'
        self.cf.makeDirectory(dirname)
        for i in range(0, len(figs)):
            idr = str(headers[i][0])
            name = headers[i][1]
            fig = figs[i]
            if fig == None:
                continue
            fig.savefig(dirname+idr+'_'+name+'.jpg')

    def _saveDataHeaders(self, headers, dfs):
        ''' saves headers to excel sheets in report output folder
        uses xlsxwriter
        Param: 
            headers - (list) of headers [id, name, description]
            dfs - list of (dict) containing titles to dataframe objects to write
        '''
        #create excel data workbook and write headers
        self.cf.deleteExistingPath(self.excel_file) #must delete before recreating
        workbook = xlsxwriter.Workbook(self.excel_file) #create xlsx workbook

        for i, header in enumerate(headers):

            sheet_name = self._getExcelSheetName(header)
            worksheet = workbook.add_worksheet(sheet_name) #create sheet
            #write header
            worksheet.write(0, 0, 'ID')
            worksheet.write(0, 1, 'Name')
            worksheet.write(0, 2, 'Description')
            worksheet.write(1, 0, header[0])
            worksheet.write(1, 1, header[1])
            worksheet.write(1, 2, header[2])

            # add titles above dataframes
            column = 0
            for title, df in dfs[i].items():
                worksheet.write(3, column, title)
                column += len(df.columns) + 1 #next table location

        workbook.close() #close for dataframe to be written

    def _saveDataFrames(self, dfs, headers):
        ''' saves dataframes to excel sheets in report output folder
        Param: 
            dfs - list of (dict) containing titles to dataframe objects to write
            headers - list of header tuples (id, name, description)
        '''
        def appendDfToExcel(filename, title, df, sheet_name='Sheet1', startrow=None,
            truncate_sheet=False, **to_excel_kwargs):
            """
            Append a DataFrame [df] to existing Excel file [filename]
            into [sheet_name] Sheet.
            If [filename] doesn't exist, then this function will create it.

            Parameters:
                filename : File path or existing ExcelWriter
                            (Example: '/path/to/file.xlsx')
                title - (str) title for above dataframe
                df : dataframe to save to workbook
                sheet_name : Name of sheet which will contain DataFrame.
                            (default: 'Sheet1')
                startrow : upper left cell row to dump data frame.
                            Per default (startrow=None) calculate the last row
                            in the existing DF and write to the next row...
                truncate_sheet : truncate (remove and recreate) [sheet_name]
                                before writing DataFrame to Excel file
                to_excel_kwargs : arguments which will be passed to `DataFrame.to_excel()`
                                    [can be dictionary]
            """


            # ignore [engine] parameter if it was passed
            if 'engine' in to_excel_kwargs:
                to_excel_kwargs.pop('engine')

            writer = pd.ExcelWriter(filename, engine='openpyxl')

            # Python 2.x: define [FileNotFoundError] exception if it doesn't exist 
            try:
                FileNotFoundError
            except NameError:
                FileNotFoundError = IOError

            try:
                # try to open an existing workbook
                writer.book = load_workbook(filename)

                # get the last row in the existing Excel sheet
                # if it was not specified explicitly
                if startrow is None and sheet_name in writer.book.sheetnames:
                    startrow = writer.book[sheet_name].max_row

                # truncate sheet
                if truncate_sheet and sheet_name in writer.book.sheetnames:
                    # index of [sheet_name] sheet
                    idx = writer.book.sheetnames.index(sheet_name)
                    # remove [sheet_name]
                    writer.book.remove(writer.book.worksheets[idx])
                    # create an empty sheet [sheet_name] using old index
                    writer.book.create_sheet(sheet_name, idx)

                # copy existing sheets
                writer.sheets = {ws.title:ws for ws in writer.book.worksheets}
            except FileNotFoundError:
                pass # file does not exist yet, we will create it

            if startrow is None:
                startrow = 0


            # write out the new sheet
            df.to_excel(writer, sheet_name, startrow=startrow+1, **to_excel_kwargs)
            writer.save() # save the workbook


        # each dataframe list in list
        for i, df_dict in enumerate(dfs):
            sheet_name = self._getExcelSheetName(headers[i]) #saved sheet name
            cols = 0
            for title, df in df_dict.items():
            # for df in df_list:
                appendDfToExcel(self.excel_file, title, df, sheet_name=sheet_name, \
                    startrow=3, startcol=cols, index=False, na_rep='N/A')
                cols += len(df.columns) + 1 #next column start for dataframe

    def _getExcelSheetName(self, header):
        ''' adds id and shortened name to excel sheet tab
        Param: header list - [id, name, description]
        Returns: string of adjusted excel sheet name
        '''
        name = header[1]
        name = str(header[0])+u'\uA789'+name
        if len(name) > 31:
            name = name[:28]+'...' #allow room for id:

        return  name

    def _deleteFigures(self, figures_list):
        ''' delete all figures after reports are created. 
        When not deleted Matplotlib shows the following error:
            RuntimeWarning: More than 20 figures have been opened. Figures created through 
            the pyplot interface (`matplotlib.pyplot.figure`) are retained until explicitly 
            closed and may consume too much memory.
        Param:
            figures_list - (list) of matplotlib.figure.Figure
        '''
        #TODO implement if showing figures one at a time, between new figure creations
        # this can either close each figure or all
        for figure in figures_list:
            plt.close(figure)
        # plt.close('all')
