"""
Created on 21 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD

planned vs executed reports with no type displayed
5 year plan provides 'planned' reports
"""
from __future__ import annotations
import matplotlib.pyplot as plt

from report_strategy.abstract_report import AbsReportStrategy
from lib.graph import FigureHelper as fh
from lib.graph import GraphColors
from .report import Report

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    import pandas as pd
    from report_strategy._outputs import StrategyOutput

class ReportNumberStrategy(AbsReportStrategy, Report):
    ###########################################################################
    # reports completed by FY against how many reports are planned            #
    # reports completed are broken by type but only overall execution is      #
    #       tracked here                                                      #
    # planned reports are taken directly from 5 year plan by FY               #
    # if a reports due date is moved it needs to be reflected in the DODIC    #
    #       Matrix. Exceptions are not created for late reports.              # 
    # data output will show planned vs executed reports by type as well as    #
    #       a breakdown of the DODIC Matrix for reference.                    #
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
        #types and dodics by FY
        five_year_reports = mp.getTestsAndDodicsByFY(x_list)
        # dataframes by FY
        executed_FY_reports = mm.getSplitFYMain(x_list)
        colors = GraphColors.getColors(2)
        colors1 = colors[:1] #executed color
        colors2 = colors[1:2] #planned color

        # chart data
        # planned_dict = fh.getXInitial(test_types_this_report, x_list, initial=0)
        funded_dict = fh.getXInitial(['Funded'], x_list, initial=0)
        executed_dict = fh.getXInitial(['Executed'], x_list, initial=0)

        # populate funded reports
        for _, data_dict in five_year_reports.items(): #5 year plan by original fy
            for i, is_funded in enumerate(data_dict['Funded']):
                fy = data_dict['Reporting'][i] #planned fiscal year
                if fy not in x_list: # reporting fy may not be what is being looked at
                    continue

                if is_funded:
                    funded_dict['Funded'][fy] += 1

        #number of reports in each FY in order by x_list
        executed_tuple = tuple(len(x) for x in executed_FY_reports.values())
        index = 0
        for year in x_list:
            executed_dict['Executed'][year] = executed_tuple[index]
            index += 1

        fig, ax = plt.subplots()
        ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
        # add all fy data for each subcolumn
        rect2 = fh.addXYPlot(ax, funded_dict, x_list, colors1, ind_x, sub_column_index=0, sub_column_count=2)
        rect3 = fh.addXYPlot(ax, executed_dict, x_list, colors2, ind_x, sub_column_index=1, sub_column_count=2)
        ##assign height labels to top rectangles
        fh.autoLabel(rect2, ax, format_val=Report.FORMAT, totals=funded_dict['Funded'], precision=Report.PRECISION)
        fh.autoLabel(rect3, ax, format_val=Report.FORMAT, totals=executed_dict['Executed'], precision=Report.PRECISION)
        
        plt.subplots_adjust(bottom=0.3)
        plt.title(header[1])
        plt.xticks(ind_x, x_list)
        ax.set_ylabel(Report.Y_LABEL)
        ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
        #format legend no repeats
        fh.addLegend(plt)
        # plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
        plt.tight_layout(rect=[0,0,1,.97])
        # plt.tight_layout(rect=[0.05,0,1,.97])
  
        #planned and funded, executed
        five_df = Report.getFiveYearPlanFundDf(x_list, five_year_reports)
        ex_df = Report.getExecutedDf(executed_FY_reports)

        return (fig, header, {'planned reports': five_df, 'executed reports': ex_df})