from __future__ import annotations
import copy

import pandas as pd
import matplotlib.pyplot as plt

from report_strategy.abstract_report import AbsReportStrategy
from lib.graph import FigureHelper as fh
from lib.graph import GraphColors
from report_strategy._outputs._enum_yearlabels import YearLabels
from .dodic import Dodic

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from report_strategy._outputs import StrategyOutput

class DodicsEvaluatedVsPlannedStrategy(AbsReportStrategy, Dodic):
    ###########################################################################
    # split by current FY to show progress that has been made with            #
    #       dodic evaluations planned for the future. Planned dodics are      #
    #       received from 5 year plan .                                       #
    # if dodic not planned and executed it is counted as additional           #
    # shows planned dodics vs evaluated (planned and not planned) for each FY.#
    #   planned is compared against what was evaluated. If a dodic is         #
    #   evaluated and not in 'planned' dodic list for that specific FY it     #
    #   will be counted as an 'additional' dodic. There can be multiple       #
    #   planned dodics in the same FY and the same DODIC (ex.. two DA12s      #
    #   evaluated in FY20) that will count as two DODICs planned for that FY. #
    #   Evaluating one of the DODICs will only make a count for one and not   #
    #   both of the planned DODICs                                            #
    # FYs prior and future are differentiated by line split in graph. FYs     #
    #   that are in the present can still count their DODIC coverage progress #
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

        # colors
        colors = GraphColors.getColors(3)
        p_color = colors[2:3] #planned color
        e_colors = colors[0:2] #evaluated and additional dodidcs 
        # fiscal years
        x_list_adjusted = YearLabels.upToCurrentYearLabels()

        #dicts - key: FY, value: list of dodics of planned and executed
        planned_dodics_by_fy = Dodic.getDodicsList5YearByFY(x_list, mp)
        evaluated_dodics_by_fy = Dodic.getDodicsListByFY(x_list, mm)
        
        # chart data for planned DODICs by FY
        planned_dict = fh.getXInitial(['Planned'], x_list, initial=0)
        del planned_dict['totals'] #not needed key
        # chart data for evaluated DODICs by FY
        evaluated_dict = fh.getXInitial(['Evaluated', 'Additional'], x_list, initial=0)
        # supporting data
        output_data = {'FY':list(), 'DODICs_Planned':list(), 'Planned_Count':list(), \
            'DODICs_Evaluated':list(), 'Evaluated_Count':list(), \
            'DODICs_Additional':list(), 'Additional_Count':list(), \
            'DODICs_Planned_and_Not_Executed': list(), 'Planned_and_Not_Executed_Count': list()}

        for fy in x_list:
            # list of planned and evaluated dodics this FY
            planned = planned_dodics_by_fy[fy]
            evaluated = evaluated_dodics_by_fy[fy]

            # place evaluated dodics as either counted(planned) or not counted(unplanned)
            never_executed = copy.copy(planned) # remove planned as finding execution
            counted = list() # dodics evaluated and planned
            not_counted = list() #dodics evaluated and not planned
            for dodic in evaluated:
                try:
                    never_executed.remove(dodic) #throws ValueError if not in planned
                    counted.append(dodic)
                except ValueError:
                    not_counted.append(dodic) #dodic was executed but not planned

            # graph data
            planned_dict['Planned'][fy] += len(planned)
            evaluated_dict['Evaluated'][fy] = len(counted)
            evaluated_dict['Additional'][fy] = len(not_counted)
            evaluated_dict['totals'][fy] = len(counted) + len(not_counted)

            # output supporting data
            output_data['FY'].append(fy)
            output_data['DODICs_Planned'].append(planned)
            output_data['Planned_Count'].append(len(planned))
            output_data['DODICs_Evaluated'].append(counted)
            output_data['Evaluated_Count'].append(len(counted))
            output_data['DODICs_Additional'].append(not_counted)
            output_data['Additional_Count'].append(len(not_counted))
            # evaluated dodics have been removed from planned
            output_data['DODICs_Planned_and_Not_Executed'].append(never_executed)
            output_data['Planned_and_Not_Executed_Count'].append(len(never_executed))

        fig, ax = plt.subplots()
        ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
        width = 0.8
        rect1 = fh.addXYPlot(ax, planned_dict, x_list, p_color, ind_x, width=width, sub_column_index=0, sub_column_count=2)
        rect2 = fh.addXYPlot(ax, evaluated_dict, x_list, e_colors, ind_x, width=width, sub_column_index=1, sub_column_count=2)
        # label plots
        fh.autoLabel(rect1, ax, format_val=Dodic.FORMAT_INDV, precision=Dodic.PRECISION_0)
        fh.autoLabel(rect2, ax, format_val=Dodic.FORMAT_INDV, precision=Dodic.PRECISION_0, \
            totals=evaluated_dict['totals'])

        ax.axvline(len(x_list_adjusted)-1+width+.1, \
            ls='--', color='r') #current FY line
        ax.set_ylabel(Dodic.Y_LABEL)
        ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
        plt.xticks(ind_x, x_list)
        plt.title(header[1])
        plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
        plt.tight_layout(rect=[0.05,0,1,.97])

        output_df = pd.DataFrame(output_data, columns=output_data.keys())
        output_df = output_df.sort_values(by='FY')
        return (fig, header, {'':output_df})