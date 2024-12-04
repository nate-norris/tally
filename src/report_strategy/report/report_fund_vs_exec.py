"""
Created on 21 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD

planned vs funded vs executed reports by report type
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

class ReportPlannedVsFundedVsExecutedStrategy(AbsReportStrategy, Report):
    #############################################################################
    # reports completed by FY against how many reports are planned vs funded    # 
    #   vs executed. Planned is anything in the individual FY 5 year plan       #
    #   tab that is a 'NO' on funded and funded is a 'YES'. Executed is         #
    #   pulled from 'main' tab of what was actually done.                       #
    # The FY that a project is planned/funded for is based off the planned      #
    #   reporting FY. The FY in 5 year plan column it falls under can be        #
    #   viewed as a planning/testing phase if different from reporting FY.      #
    # Data output will show planned vs funded vs executed overall as well as    #
    #   5 year summary and executed tests for executed                          #
    #############################################################################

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
        # order tests list for this report, include Ro/SLP
        test_types_this_report = Report.getIncludedTests(five_year_reports, executed_FY_reports)
        colors = GraphColors.getColors(len(test_types_this_report)) #colors for test types

        # chart data
        planned_dict = fh.getXInitial(test_types_this_report, x_list, initial=0)
        funded_dict = fh.getXInitial(test_types_this_report, x_list, initial=0)
        executed_dict = fh.getXInitial(test_types_this_report, x_list, initial=0)

        # populate planned and funded reports
        for _, data_dict in five_year_reports.items(): #5 year plan by original fy
            for i, test in enumerate(data_dict['Types']):
                fy = data_dict['Reporting'][i] #planned fiscal year
                if fy not in x_list: # reporting fy may not be what is being looked at
                    continue
                #update test type if not approved test type (tbd)
                if test not in Report.TEST_TYPES_APPROVED:
                    test = Report.OVERWRITE_TEST

                #update planned fy
                planned_dict[test][fy] += 1
                planned_dict['totals'][fy] += 1
                # update reporting fy
                if data_dict['Funded'][i]:
                    funded_dict[test][fy] += 1
                    funded_dict['totals'][fy] += 1
        
        # populate executed reports
        index = 0
        grouped = mm.main.groupby(['FY2_main','Type']).size() #split by FY and type pd.Series
        for year in x_list:
            for key, value in executed_dict.items():
                try:
                    num = grouped.loc[year, str(key)] #value at year and test
                    value[year] = num #individual year/test value
                    executed_dict['totals'][year] += num #sum for labels
                except KeyError:
                    pass #pass if no test type in given FY
            index += 1  

        fig, ax = plt.subplots()
        ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
        # add all fy data for each subcolumn
        rect1 = fh.addXYPlot(ax, planned_dict, x_list, colors, ind_x, sub_column_index=0, sub_column_count=3, space=True)
        rect2 = fh.addXYPlot(ax, funded_dict, x_list, colors, ind_x, sub_column_index=1, sub_column_count=3, space=True)
        rect3 = fh.addXYPlot(ax, executed_dict, x_list, colors, ind_x, sub_column_index=2, sub_column_count=3, space=True)
        ##assign height labels to top rectangles
        fh.autoLabel(rect1, ax, format_val=Report.FORMAT, totals=planned_dict['totals'], precision=Report.PRECISION)
        fh.autoLabel(rect2, ax, format_val=Report.FORMAT, totals=funded_dict['totals'], precision=Report.PRECISION)
        fh.autoLabel(rect3, ax, format_val=Report.FORMAT, totals=executed_dict['totals'], precision=Report.PRECISION)
        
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
        summary_df = Report.getSummarizedReportDf(planned_dict, funded_dict, executed_dict)
        five_df = Report.getFiveYearPlanFundDf(x_list, five_year_reports)
        ex_df = Report.getExecutedDf(executed_FY_reports)

        return (fig, header, {'planned vs funded vs executed reports': summary_df, \
            'planned reports': five_df, 'executed reports': ex_df})