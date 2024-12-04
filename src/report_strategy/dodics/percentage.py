from __future__ import annotations
import copy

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

class DodicsPercentageStrategy(AbsReportStrategy, Dodic):
    ###########################################################################
    # Examines all unique dodics planned in each FY as a percentage of all    #
    #   unique dodics planned in every FY. The sum of 100 percent is dependent#
    #   upon which FY's the user has selected                                 #
    # When unique dodics are planned in an fy the dodics evaluated in that    #
    #   given FY are considered 'on time'. Any dodics that did not get        #
    #   evaluated are transitioned to the following fy for the chance to be   #
    #   evaluated. If a dodic is evaluated in any fy other than its planned   #
    #   fy it is considered late.                                             #
    # DODICs that are not planned but still evaluated will also count as a    #
    #   'percentage' towards the 100 percent goal on a different trend line.  #
    #   For example, If there were more additional unique dodics evaluated    #
    #   than unique dodics planned the additional trend line would go beyond  #
    #   100 percent.                                                          #
    # ADDITIONAL IS NOT COUNTED IN THIS CLASS.                                #
    #   DodicsPercentageWithAdditionalStrategy will use the 'additional'      #
    #   data feature.                                                         #
    ###########################################################################
    def generate(self, year_labels: tuple[str], dataframes: 
        tuple[pd.DataFrame], with_additional=False) -> StrategyOutput:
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
    # def generate(self, id_, mm, mp, header, x_list, with_additional=False):

        def getDodicsCount(fy_dodics):
            ''' get the count of all unique dodics. will be used to
            calculate dodics to 100 percent
            Param:
                fy_dodics - (dict) keys: fy, values: list of dodics
            Returns:
                (int) count of unique dodics
            '''
            all_dodics = set()
            for _, dodics_list in fy_dodics.items():
                [all_dodics.add(x) for x in dodics_list if x != 'TBD']
            return len(all_dodics)

        def mergeTableDicts(dict1, dict2):
            ''' prepare dictionaries to be placed in matplotlib table. 
            primary keys will remaine without 'totals' used for labeling
            Param:
                dict1- (dict)
                dict2 - (dict)
            Returns:
                (dict) combined
            '''
            combined_d = copy.deepcopy(dict1)
            combined_d.update(dict2)
            del combined_d['totals']

            return combined_d

        def getDodicCoverageData(master, presets, fy_list, with_add=False):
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
            output_data1 = {'FY':list(), 'Planned':list(), 'Evaluated_On_Time':list(), \
                'Evaluated_Late':list(),'Evaluated_Additional': list(), \
                'Not_Evaluated_This_FY': list(), 'Not_Evaluated_Yet': list() }
            output_data2 = {'FY':list(), 'Planned':list(), 'Sum_Planned': list(), \
                'Evaluated_On_Time':list(), 'Evaluated_Late':list(), \
                'Evaluated_Additional':list(), 'Sum_Evaluated':list(), \
                'Cumulative_Evaluated':list() }
            
            #declare inital plotting storage
            p_dict = fh.getXInitial(['Planned'], fy_list, initial=0.0)
            e_dict = fh.getXInitial(['Additional', 'Late', 'On Time'], fy_list, initial=0.0)

            # inital FY to dodics list
            denominator_dodics = Dodic.getDodicsList5YearByFY(fy_list, presets) #planned
            numerator_dodics = Dodic.getDodicsListByFY(fy_list, master) #evaluated
            # count of unique dodics evaluated
            denominator_count = getDodicsCount(denominator_dodics)
            # combined dodic lists, increases at each fy
            combined_d = list() #planned total and counting
            combined_n = list() # evaluated total and counting
            leftover_dodics = list() #transition dodics not completed into next fys to recieve credit
            additional_unique = list() # additional dodics for reference
            # sum of planned and evaluated dodic percentages by FY
            y_eval = list()
            sum_of_sums_eval = 0.0 # late and on time sums across FYs
            percentage_planned_sum = 0.0 #initial sum value, will increase at each fy
            for fy in fy_list:
                # unique planned and evaluated dodics
                evaluated = set(numerator_dodics[fy]) #remove repeats
                planned = set(denominator_dodics[fy]) #remove repeats

                # remove any dodics already evaluated in prior years
                evaluated = [x for x in evaluated if x not in combined_n]
                evaluated.sort()
                # remove TBD and any dodics already planned in prior years
                planned = [x for x in planned if (x != 'TBD' and x not in combined_d)]
                planned.sort()
                #dodics planned this fy and evaluated
                on_time = [x for x in evaluated if x in planned]
                # which dodics weren't covered from planned or previous planned dodics
                leftover_dodics_fy = [x for x in planned if x not in on_time] 
                leftover_dodics += leftover_dodics_fy
                # leftover_dodics += [x for x in planned if x not in on_time] 
                leftover_dodics.sort()
                # dodics evaluated after their original fy planned date
                late = [x for x in evaluated if x in leftover_dodics]
                # unique dodics evaluated but never planned in previous plans
                additional = [x for x in evaluated if x not in on_time and \
                    x not in late and x not in additional_unique]
                
                #add this fy dodics to list so following FYs with similiar DODICs
                #   wont be counted again
                combined_n += evaluated 
                combined_d += planned #add this fy dodics to previous
                additional_unique += additional #add unique dodics to additional

                # percentages and total sums
                percentage_planned = float(Dodic.PRECISION_2.format\
                    (len(planned)/denominator_count*100))
                percentage_on_time = float(Dodic.PRECISION_2.format(\
                    len(on_time)/denominator_count*100))
                percentage_late = float(Dodic.PRECISION_2.format\
                    (len(late)/denominator_count*100))
                percentage_additional =  float(Dodic.PRECISION_2.format\
                    (len(additional)/denominator_count*100))
                # this fy evaluated percent
                percentage_ontimelate = \
                    float(Dodic.PRECISION_2.format(percentage_late+percentage_on_time))
                percentage_ontimelateadditional = \
                    float(Dodic.PRECISION_2.format(percentage_ontimelate+percentage_additional))
                #overwrite last sum with new percent planned plus old sum
                percentage_planned_sum = \
                    float(Dodic.PRECISION_2.format(percentage_planned_sum + percentage_planned)) 
                
                # percent take into account additional if used
                # otherwise just use one time and late percents
                percent_to_use = percentage_ontimelateadditional if with_add else percentage_ontimelate

                # graph data
                p_dict['Planned'][fy] = percentage_planned #this FY percentage
                p_dict['totals'][fy] = percentage_planned_sum # this FY and previous percentages         
                e_dict['On Time'][fy] = percentage_on_time
                e_dict['Late'][fy] = percentage_late
                e_dict['Additional'][fy] = percentage_additional
                e_dict['totals'][fy] = percent_to_use

                # y_plan.append(percentage_planned_sum)
                sum_of_sums_eval += percent_to_use
                y_eval.append(sum_of_sums_eval)

                # supporting output data
                output_data1['FY'].append(fy)
                output_data1['Planned'].append(planned)
                output_data1['Evaluated_On_Time'].append(on_time)
                output_data1['Evaluated_Late'].append(late)
                output_data1['Evaluated_Additional'].append(additional)
                output_data1['Not_Evaluated_This_FY'].append(leftover_dodics_fy)
                # create copy so you dont reference the total leftover dodics
                output_data1['Not_Evaluated_Yet'].append(copy.copy(leftover_dodics))

                output_data2['FY'].append(fy)
                output_data2['Planned'].append(percentage_planned)
                output_data2['Sum_Planned'].append(percentage_planned_sum)
                output_data2['Evaluated_On_Time'].append(percentage_on_time)
                output_data2['Evaluated_Late'].append(percentage_late)
                output_data2['Evaluated_Additional'].append(percentage_additional)
                output_data2['Sum_Evaluated'].append(percent_to_use)
                output_data2['Cumulative_Evaluated'].append(sum_of_sums_eval)
                
            return p_dict, e_dict, y_eval, output_data1, output_data2

        # graph colors
        color_count = 4 if with_additional else 3
        colors = GraphColors.getColors(color_count) #evaluated, late, [and additional] (planned takes last index)
        p_color = [colors[0],]
        o_colors = colors[1:len(colors)]

        # data for graphs and outputs
        planned_dict, evaluated_dict, y_evaluated, \
            out1, out2 = getDodicCoverageData(mm, mp, x_list, with_add=with_additional)

        #not needed data if not examining additional dodics
        if not with_additional: 
            del evaluated_dict['Additional']
            del out1['Evaluated_Additional']
            del out2['Evaluated_Additional']
  
        fig, ax = plt.subplots()
        ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
        width = 0.8
        rect1 = fh.addXYPlot(ax, planned_dict, x_list, p_color, ind_x, width=width, sub_column_index=0, sub_column_count=2)
        rect2 = fh.addXYPlot(ax, evaluated_dict, x_list, o_colors, ind_x, width=width, sub_column_index=1, sub_column_count=2)
        # add labels to top of graph
        fh.autoLabel(rect1, ax, format_val=Dodic.FORMAT_PERC, precision=Dodic.PRECISION_0, font='x-small')
        fh.autoLabel(rect2, ax, format_val=Dodic.FORMAT_PERC, precision=Dodic.PRECISION_0, totals=evaluated_dict['totals'], font='x-small')

        # create plot lines for planned, evaluated(on time and late) and additional dodics
        # planned
        y_planned = list(planned_dict['totals'].values()) #planned trend line
        plt.plot(x_list, y_planned, color='black', marker='o', linestyle='dashed', \
            linewidth=0.8, markersize=5, label='Planned')
        # on time and late with no additional
        ontime_and_late = [evaluated_dict['On Time'][x] + evaluated_dict['Late'][x] for x in x_list]
        sum_eval = 0.0
        for i, val in enumerate(ontime_and_late):
            sum_eval += val
            ontime_and_late[i] = sum_eval
        plt.plot(x_list, ontime_and_late, color='red', marker='o', linestyle='dashed', \
            linewidth=0.8, markersize=5, label='Evaluated')
        # on time and late and additional
        if with_additional:
            plt.plot(x_list, y_evaluated, color='blue', marker='o', linestyle='dashed', \
                linewidth=0.8, markersize=5, label='Additional')

        table_dict = mergeTableDicts(planned_dict, evaluated_dict)
        fh.addTable(table_dict, list(table_dict.keys()), x_list, colors, Dodic.FORMAT_PERC, precision=Dodic.PRECISION_2) #table creation

        ax.axvline(len(YearLabels.upToCurrentYearLabels())-1+width+.1, ls='--', color='r') # draw FY divider
        ax.set_ylabel(Dodic.Y_LABEL)
        ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
        # plt.xticks(ind_x, x_list) NOT NEEDED
        plt.title(header[1])
        plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
        plt.tight_layout(rect=[0.05,0,1,.97])
        plt.subplots_adjust(bottom=0.3)
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatPercent))

        output_df1 = pd.DataFrame(out1, columns=out1.keys())
        output_df1 = output_df1.sort_values(by='FY')
        output_df2 = pd.DataFrame(out2, columns=out2.keys())
        output_df2 = output_df2.sort_values(by='FY')
        df_dict = {'DODICs Planned and Evaluated':output_df1, \
            'Percentage of DODICs Planned and Evaluated':output_df2}
        return (fig, header, df_dict)