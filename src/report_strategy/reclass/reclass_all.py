"""
Created on 21 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause

Covers reclassification of all decisions: serviceable, unserviceable,
	inspection, maintenance.
"""
from __future__ import annotations

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from report_strategy.abstract_report import AbsReportStrategy
from lib.graph import FigureHelper as fh
from lib.graph import GraphColors
from .reclass import Reclass

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from report_strategy._outputs import StrategyOutput

class ReclassAllStrategy(AbsReportStrategy, Reclass):
    ###########################################################################
    # reclassification of DODICs including serviceable, unserviceable,        #
    #   inspection and maintenance                                            #
    # cost calculated is serviceable assets * unit cost                       #
    ###########################################################################
    def generate(self, year_labels: tuple[str], dataframes: 
        tuple[pd.DataFrame]) -> StrategyOutput:
        """ ABSTRACT METHOD
        Implement for specific strategy report generation.

        :param year_labels: Years selected for this report.
        :type year_labels: tuple[str]
        :param dataframes: DataFrames from metrics master to perform needed calculations.
        :type dataframes: tuple[pd.DataFrame]
        :return: DataFrame and Figure needed for metric outputs.
        :rtype: StrategyOutput
        """
        return
    # def generate(self, id_, mm, mp, header, x_list):
        
        category_keys = ['serviceable', 'unserviceable', 'inspection', 'maintenance']
        colors = GraphColors.getColors(len(category_keys))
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