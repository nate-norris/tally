import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from report_strategy._abstract_report import AbsReportStrategy
import report_strategy._figure_helper as fh

######### RECLASSIFICATION METRICS ############################################
# The following report strategies generate reports for reclass                #
# They include all reclassification decision values, serviceable and          #
#       maintenance decision, and seperate serviceable and                    #
#       maintenance reports#                                                  #
###############################################################################

class Reclass(object):
    ###########################################################################
    # standard setup for Reclassification reports                             #
    ###########################################################################

    SERVICEABLE = 'A-Issuable','B-Issue w/ Qual', 'B-Restrict MC', 'B-Training', 'B-Restricted', 'C-Priority Issue', 'D-Test/Modif.', 'N-Emergency'
    UNSERVICEABLE = 'H-Condemned', 'P-Reclamation', 'V-Waste'
    INSPECTION = 'J-In Stock', 'L-Litigation'
    MAINTENANCE = 'M-In Work', 'E-Limited Restoration', 'F-Repairable', 'G-Incmplt'

    FORMAT = 'millions'
    PRECISION = '{:.1f}'
    Y_TITLE = 'Value Reclassed ($M)'

    def __init__(self):
        self._data = {'FY':list(), 'Reclass_Category':list(), 'DODIC':list(), 'Initial_CC':list(), 'Recommended_CC':list() ,\
             'Unit_Cost':list(), 'Serviceable_Assets_Evaluated':list(), 'Total_Cost':list()}

    def appendData(self, year, category, dodic, initial_cc, rec_cc, dodic_cost, assets, cost):
        self._data['FY'].append(year)
        self._data['Reclass_Category'].append(category)
        self._data['DODIC'].append(dodic)
        self._data['Initial_CC'].append(initial_cc)
        self._data['Recommended_CC'].append(rec_cc)
        self._data['Unit_Cost'].append(dodic_cost)
        self._data['Serviceable_Assets_Evaluated'].append(assets)
        self._data['Total_Cost'].append(cost)

    @property
    def data(self):
        return self._data

class ReclassAllStrategy(AbsReportStrategy, Reclass):
    ###########################################################################
    # reclassification of DODICs including serviceable, unserviceable,        #
    #   inspection and maintenance                                            #
    # cost calculated is serviceable assets * unit cost                       #
    ###########################################################################
    
    def generate(self, id_, mm, mp, header, x_list):
        
        colors = fh.getColorsList(4)
        category_keys = ['serviceable', 'unserviceable', 'inspection', 'maintenance']
        reclassTypes = fh.getXInitial(category_keys, x_list, initial=0) #initial plotting data
        r = Reclass() # initial output data

        for _, v in mm.reclass.iterrows():
            year = str(v['FY2_rcl'])
            if year not in x_list: #don't use not covered FYs
                continue
            
            #assign cost
            if not np.isnan(v['Cost_rcl']):
                dodic_cost = v['Cost_rcl']
            else:
                dodic_cost = v['Cost2_rcl']
            cost = dodic_cost * v['Assets_Affected']

            # category type
            category = 0 if v['Recommended_CC'] in Reclass.SERVICEABLE \
                else 1 if v['Recommended_CC'] in Reclass.UNSERVICEABLE \
                else 2 if v['Recommended_CC'] in Reclass.INSPECTION \
                else 3 #aligns with reclassType dict
            category = category_keys[category]
        
            reclassTypes[category][year] += cost # value in individual FY by category
            reclassTypes['totals'][year] += cost #sum of all

            r.appendData(year, category, v['DODIC_rcl'], v['Initial_CC'], \
                v['Recommended_CC'], dodic_cost, v['Assets_Affected'], cost)

        output_df = pd.DataFrame(r.data, columns=r.data.keys()) #dataframe for output
        output_df = output_df.sort_values(by=['FY', 'Reclass_Category', 'DODIC']) #initial sort

        ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
        fig, ax = plt.subplots()
        rect_total = fh.addXYPlot(ax, reclassTypes, x_list, colors, ind_x)
        fh.addTable(reclassTypes, category_keys, x_list, colors, Reclass.FORMAT, precision=Reclass.PRECISION)
        fh.autoLabel(rect_total, ax, format_val=Reclass.FORMAT, totals=reclassTypes['totals'], precision=Reclass.PRECISION)#assign height labels to top rectangles

        ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatMillions))
        ax.set_ylabel(Reclass.Y_TITLE)
        ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
        plt.xticks(ind_x, x_list)
        plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
        plt.tight_layout(rect=[0,0,1,.97])
        plt.title(header[1])
        plt.subplots_adjust(bottom=0.3)

        return (fig, header, {'': output_df})

class ReclassServiceableMaintenanceStrategy(AbsReportStrategy, Reclass):
    ###########################################################################
    # reclassification of DODICs including serviceable, and maintenance       #
    # cost calculated is serviceable assets * unit cost                       #
    ###########################################################################
    
    def generate(self, id_, mm, mp, header, x_list):

        colors = fh.getColorsList(2)
        category_keys = ['serviceable', 'maintenance']
        reclassTypes = fh.getXInitial(category_keys, x_list, initial=0)
        r = Reclass()

        for _, v in mm.reclass.iterrows():
            year = str(v['FY2_rcl'])
            if year not in x_list: #don't use not covered FYs
                continue
            if not np.isnan(v['Cost_rcl']):
                dodic_cost = v['Cost_rcl']
            else:
                dodic_cost = v['Cost2_rcl']
            cost = dodic_cost * v['Assets_Affected']
            category = 'serviceable' if v['Recommended_CC'] in Reclass.SERVICEABLE \
                else 'maintenance' if v['Recommended_CC'] in Reclass.MAINTENANCE \
                else None
            
            if category: #assigned a category (serviceable or maintenance)
                reclassTypes[category][year] += cost
                reclassTypes['totals'][year] += cost

                r.appendData(year, category,v['DODIC_rcl'], v['Initial_CC'], \
                    v['Recommended_CC'], dodic_cost, v['Assets_Affected'], cost)

        output_df = pd.DataFrame(r.data, columns=r.data.keys())
        output_df = output_df.sort_values(by=['FY', 'Reclass_Category', 'DODIC'])

        fig, ax = plt.subplots()
        ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
        rect_total = fh.addXYPlot(ax, reclassTypes, x_list, colors, ind_x)
        fh.addTable(reclassTypes, category_keys, x_list, colors, Reclass.FORMAT, precision=Reclass.PRECISION)
        fh.autoLabel(rect_total, ax, format_val=Reclass.FORMAT, totals=reclassTypes['totals'], precision=Reclass.PRECISION)#assign height labels to top rectangles

        ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatMillions))
        ax.set_ylabel(Reclass.Y_TITLE)
        ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
        plt.xticks(ind_x, x_list)
        plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
        plt.tight_layout(rect=[0,0,1,.97])
        plt.title(header[1])
        plt.subplots_adjust(bottom=0.3)

        return (fig, header, {'': output_df})

class ReclassServiceableStrategy(AbsReportStrategy, Reclass):
    ###########################################################################
    # reclassification of DODICs including serviceable only                   #
    # cost calculated is serviceable assets * unit cost                       #
    ###########################################################################
    
    def generate(self, id_, mm, mp, header, x_list):

        colors = fh.getColorsList(1)
        category_keys = ['serviceable']
        reclassTypes = fh.getXInitial(category_keys, x_list, initial=0)
        r = Reclass()
        
        for _, v in mm.reclass.iterrows():
            year = str(v['FY2_rcl'])
            if year not in x_list: #don't use not covered FYs
                continue
            if not np.isnan(v['Cost_rcl']):
                dodic_cost = v['Cost_rcl']
            else:
                dodic_cost = v['Cost2_rcl']
            cost = dodic_cost * v['Assets_Affected']
            category = 'serviceable' if v['Recommended_CC'] in Reclass.SERVICEABLE  else None
            
            if category: #assigned a category (serviceable)
                reclassTypes[category][year] += cost
                reclassTypes['totals'][year] += cost

                r.appendData(year, category,v['DODIC_rcl'], v['Initial_CC'], \
                    v['Recommended_CC'], dodic_cost, v['Assets_Affected'], cost)

        output_df = pd.DataFrame(r.data, columns=r.data.keys())
        output_df = output_df.sort_values(by=['FY', 'Reclass_Category', 'DODIC'])

        fig, ax = plt.subplots()
        ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
        rect_total = fh.addXYPlot(ax, reclassTypes, x_list, colors, ind_x)
        fh.autoLabel(rect_total, ax, format_val=Reclass.FORMAT, totals=reclassTypes['totals'], precision=Reclass.PRECISION)#assign height labels to top rectangles
            
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatMillions))
        ax.set_ylabel(Reclass.Y_TITLE)
        ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
        plt.xticks(ind_x, x_list)
        plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
        plt.tight_layout(rect=[0,0,1,.97])
        plt.title(header[1])

        return (fig, header, {'': output_df})

class ReclassMaintenanceStrategy(AbsReportStrategy, Reclass):
    ##########################################################################
    # reclassification of DODICs including maintenance only                   #
    # cost calculated is serviceable assets * unit cost                       #
    ###########################################################################
    
    def generate(self, id_, mm, mp, header, x_list):
        
        colors = fh.getColorsList(1)
        category_keys = ['maintenance']
        reclassTypes = fh.getXInitial(category_keys, x_list, initial=0)
        r = Reclass()

        for _, v in mm.reclass.iterrows():
            year = str(v['FY2_rcl'])
            if year not in x_list: #don't use not covered FYs
                continue
            if not np.isnan(v['Cost_rcl']):
                dodic_cost = v['Cost_rcl']
            else:
                dodic_cost = v['Cost2_rcl']
            cost = dodic_cost * v['Assets_Affected']
            category = 'maintenance' if v['Recommended_CC'] in Reclass.MAINTENANCE  else None
            
            if category: #assigned a category
                reclassTypes[category][year] += cost
                reclassTypes['totals'][year] += cost

                r.appendData(year, category,v['DODIC_rcl'], v['Initial_CC'], \
                    v['Recommended_CC'], dodic_cost, v['Assets_Affected'], cost)

        output_df = pd.DataFrame(r.data, columns=r.data.keys())
        output_df = output_df.sort_values(by=['FY', 'Reclass_Category', 'DODIC'])

        fig, ax = plt.subplots()
        ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
        rect_total = fh.addXYPlot(ax, reclassTypes, x_list, colors, ind_x)
        fh.autoLabel(rect_total, ax, format_val=Reclass.FORMAT, totals=reclassTypes['totals'], precision=Reclass.PRECISION)#assign height labels to top rectangles

        ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatMillions))
        ax.set_ylabel(Reclass.Y_TITLE)
        ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
        plt.xticks(ind_x, x_list)
        plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
        plt.tight_layout(rect=[0,0,1,.97])
        plt.title(header[1])

        return (fig, header, {'': output_df})