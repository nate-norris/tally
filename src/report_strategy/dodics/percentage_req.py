from __future__ import annotations
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from report_strategy.abstract_report import AbsReportStrategy
from lib.graph import FigureHelper as fh
from lib.graph import GraphColors
from report_strategy._outputs._enum_yearlabels import YearLabels
from .dodic import Dodic

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from report_strategy._outputs import StrategyOutput

class DodicsPercentageRequiredStrategy(AbsReportStrategy, Dodic):
    #############################################################################
    # Calculates DODIC coverage based off total DODICS in ESED requirements     #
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

        def getDodicCoverageData(master, presets, fy_list):
            ''' retrieve all data for dodic coverage for graphs and output
            Param:
                master - file_access.MetricsMaster
                presets - file_access.MetricsPresets
                fy_list = (list) of fiscal years
            Returns: (tuple) of the following...
                (dict) - planned data
                (dict) - evaluated data
                (list) - cumulative sums of evaluation percentages
                (dict) - support data dodics
                (dict) - support data percentages
            '''

            e_dict = fh.getXInitial(['Evaluated',], fy_list, initial=0.0)
            output_data1 = {'FY':list(), 'Evaluated':list(), 'Percentage':list(), 'Percentage_Sum':list()}

            required_dodics_list = presets.getRequiredDodics()
            numerator_dodics = Dodic.getDodicsListByFY(fy_list, master) #evaluated
            combined_numerator = list() # evaluated total and counting
            denominator_count = len(required_dodics_list)
            _sum = 0.0

            for fy in fy_list:
                # unique dodics evaluated this fiscal year
                unique_eval_this_fy = set(numerator_dodics[fy])
                # add if never been evaluated in previous fys and required by 0T
                evaluated = [x for x in unique_eval_this_fy if x not in combined_numerator and x in required_dodics_list]
                evaluated.sort() #all dodics counting towards goal in this fy
                combined_numerator += evaluated # dont count in future fys

                percentage_evaled = float(Dodic.PRECISION_2.format(\
                    len(evaluated)/denominator_count*100))
                _sum = float(Dodic.PRECISION_2.format(_sum + percentage_evaled))

                e_dict['Evaluated'][fy] = percentage_evaled
                e_dict['totals'][fy] = _sum

                
                output_data1['FY'].append(fy)
                output_data1['Evaluated'].append(evaluated)
                output_data1['Percentage'].append(percentage_evaled)
                output_data1['Percentage_Sum'].append(_sum)

            return e_dict, output_data1

        # graph colors
        colors = GraphColors.getColors(1)#evaluated, late, [and additional] (planned takes last index)
        # data for graphs and outputs
        evaluated_dict, out1 = getDodicCoverageData(mm, mp, x_list)

        fig, ax = plt.subplots()
        ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
        width = 0.8
        rect1 = fh.addXYPlot(ax, evaluated_dict, x_list, colors, ind_x, width=width)

        # add labels to top of graph
        fh.autoLabel(rect1, ax, format_val=Dodic.FORMAT_PERC, precision=Dodic.PRECISION_0, totals=evaluated_dict['Evaluated'], font='x-small')
        plt.plot(x_list, list(evaluated_dict['totals'].values()), color='black', marker='o', linestyle='dashed', \
            linewidth=0.8, markersize=5, label='Percentage')

        ax.axvline(len(YearLabels.upToCurrentYearLabels())-1+width+.1, ls='--', color='r') # draw FY divider
        ax.set_ylabel(Dodic.Y_LABEL)
        # ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
        ax.set_ylim(ymin=0, ymax=int(100*.05+100))
        # plt.xticks(ind_x, x_list) NOT NEEDED
        plt.title(header[1])
        plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
        plt.tight_layout(rect=[0.05,0,1,.97])
        plt.subplots_adjust(bottom=0.3)
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatPercent))
        output_df1 = pd.DataFrame(out1, columns=out1.keys())
        output_df1 = output_df1.sort_values(by='FY')
        # output_df2 = pd.DataFrame(out2, columns=out2.keys())
        # output_df2 = output_df2.sort_values(by='FY')
        df_dict = {'DODICs Evaluated Against Required':output_df1}
        return (fig, header, df_dict)