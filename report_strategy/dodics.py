import copy

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from report_strategy._abstract_report import AbsReportStrategy
import report_strategy._figure_helper as fh
import report_strategy._utils as Utils

######### DODIC METRICS #######################################################
# The following report strategies generate reports for dodic coverage         #
###############################################################################

class Dodic(object):
    ###########################################################################
    # standard setup for DODIC reports                                        #
    ###########################################################################

    FORMAT_INDV = 'individual'
    FORMAT_PERC = 'percent'
    PRECISION_0 = '{:.0f}'
    PRECISION_2 = '{:.2f}'
    Y_LABEL = 'DODICs Evaluated'

    @staticmethod
    def getOnlyPriorFYRange(fy_list):
        ''' get only list of FYs not including current and future FYs
        Param:
            fy_list - (list of all FY ranges)
        Returns:
            (list) modified to only include prior FYs
        '''
        fy_now_int = Utils.getCurrentFiscalYear()[2:4] # remove FY from FYXX
        fy_list_adjusted = [x for x in fy_list if x[2:4] < fy_now_int] #only previous FYs
        return fy_list_adjusted
    
    @staticmethod
    def getDodicsListByFY(fy_list, handler):
        ''' all dodics evaluated in each FY (repeats not removed)
        file_access.MetricsMaster and file_access.MetricsPresets are used to retrieve dict of test types
            and dodics assigned to tests for the provided fiscal years
        Param:
            fy_list - (list) of fiscal year
            handler - file_access.MetricsMaster and file_access.MetricsPresets each containing a
                method getTestsAndDodicsByFy
        Returns:
            (dict) of FY keys to dodic lists
        '''
        fy_types_and_dodics = handler.getTestsAndDodicsByFY(fy_list)

        fy_dodic_dict = dict()
        for fy in fy_list:
            dodics = Utils.flattenAllLists(fy_types_and_dodics[fy]['DODICs'])
            dodics.sort()
            fy_dodic_dict[fy] = dodics
        return fy_dodic_dict

    @staticmethod
    def getDodicsList5YearByFY(fy_list, handler):
        ''' all dodics evaluated in each FY (repeats not removed)
        file_access.MetricsMaster and file_access.MetricsPresets are used to retrieve dict of test types
            and dodics assigned to tests for the provided fiscal years
        Param:
            fy_list - (list) of fiscal year
            handler - file_access.MetricsMaster and file_access.MetricsPresets each containing a
                method getTestsAndDodicsByFy
        Returns:
            (dict) of FY keys to dodic lists
        '''
        fy_types_and_dodics = handler.getTestsAndDodicsByFY(fy_list)
        
        # intialize dictionary
        fy_dodic_dict = dict()
        for fy in fy_list:
            fy_dodic_dict[fy] = list()

        # realign fy dodics that are funded
        for _, _dict in fy_types_and_dodics.items():
            for i, dodic_list in enumerate(_dict['DODICs']):
                fy = _dict['Reporting'][i]
                if fy in fy_list and _dict['Funded'][i]:
                    fy_dodic_dict[fy].append(dodic_list)

        # combine dodics into one list, overwrite dictionary with one list
        for fy, l in fy_dodic_dict.items():
            dodics = Utils.flattenAllLists(l)
            dodics.sort()
            fy_dodic_dict[fy] = dodics

        return fy_dodic_dict

class NumDodicsEvaluatedRepeatedStrategy(AbsReportStrategy, Dodic):
    ###########################################################################
    # count the number of dodics evaluated and repeated within a given FY     #
    # evaluation of a dodic is currently anything that has been reclassed,    #
    #       given an Ro/SLP or is covered in any other way                    #
    # currently will count dodics that repeat multiple times                  #
    ###########################################################################
    def generate(self, id_, mm, mp, header, x_list):

        colors = fh.getColorsList(2)
        
        # set length of new and repeated dodics by FY
        dodics_eval = dict()
        dodics_repeat = dict()
        output_data = {'FY':list(), 'DODICs_Evaluated':list(), 'Evaluated_Count':list(), \
            'DODICs_Repeated':list(), 'Repeated_Count':list(), 'Total_Count':list()}

        dfSplit = mm.getSplitFYMain(x_list) #key is FY, value is dataframe of main
        for year, df in dfSplit.items():
            dodics_eval[year] = list()
            dodics_repeat[year] = list()
            for _, v in df.iterrows():
                project = v['ID_report']
                L_dodics_main = [x.strip() for x in v['DODIC(s)'].split(',')] #dodics in main for project
                L_dodics_indv =  list(mm.indv[mm.indv['ID_indv'] == project]['DODIC'].values) #dodics in indv for project
                L_dodics_rcl = list(mm.reclass[mm.reclass['ID_rcl'] == project]['DODIC_rcl'].values) #dodics in reclass for project
                unique_project = set(L_dodics_main + L_dodics_indv + L_dodics_rcl) #combine unique dodics

                new = [x for x in unique_project if x not in dodics_eval[year]]
                # repeated = [x for x in unique_project if (x in dodicsEval[year]) and (x not in dodicsRepeat[year])] #does not count multiple repeats
                repeated = [x for x in unique_project if (x in dodics_eval[year])] #counts multiple repeats
                #each dodic evaluated by FY
                dodics_eval[year] += new
                dodics_repeat[year] += repeated

            dodics_eval[year].sort()
            dodics_repeat[year].sort()

            output_data['FY'].append(year)
            output_data['DODICs_Evaluated'].append(dodics_eval[year])
            output_data['Evaluated_Count'].append(len(dodics_eval[year]))
            output_data['DODICs_Repeated'].append(dodics_repeat[year])
            output_data['Repeated_Count'].append(len(dodics_repeat[year]))
            output_data['Total_Count'].append(len(dodics_eval[year])+len(dodics_repeat[year]))

        evaluatedNum = tuple([len(x) for x in dodics_eval.values()])
        repeatedNum = tuple([len(x) for x in dodics_repeat.values()])
        
        fig, ax = plt.subplots()
        x = np.arange(len(x_list))  # the label locations
        plt.xticks(x, x_list) 
        width = 0.35
        rects1 = ax.bar(x - width/2, evaluatedNum, width, label='Evaluated', color=colors[0])
        rects2 = ax.bar(x + width/2, repeatedNum, width, label='Repeated', color=colors[1])

        ax.set_ylabel(Dodic.Y_LABEL)
        plt.title(header[1])

        ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
        ax.legend()

        fh.autoLabel(rects1, ax, format_val=Dodic.FORMAT_INDV, precision=Dodic.PRECISION_0)
        fh.autoLabel(rects2, ax, format_val=Dodic.FORMAT_INDV, precision=Dodic.PRECISION_0)

        output_df = pd.DataFrame(output_data, columns=output_data.keys())
        output_df = output_df.sort_values(by='FY')
        return (fig, header, {'':output_df})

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

    def generate(self, id_, mm, mp, header, x_list):

        # colors
        colors = fh.getColorsList(3)
        p_color = colors[2:3] #planned color
        e_colors = colors[0:2] #evaluated and additional dodidcs 
        # fiscal years
        x_list_adjusted = Dodic.getOnlyPriorFYRange(x_list)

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

    def generate(self, id_, mm, mp, header, x_list, with_additional=False):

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
        colors = fh.getColorsList(color_count) #evaluated, late, [and additional] (planned takes last index)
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

        ax.axvline(len(Dodic.getOnlyPriorFYRange(x_list))-1+width+.1, ls='--', color='r') # draw FY divider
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

class DodicsPercentageWithAdditionalStrategy(AbsReportStrategy, Dodic):
    ###########################################################################
    # Uses DodicsPercentageStrategy to calculate dodic coverage with          #
    #   'additional' unplanned dodics. See class for details.                 #
    ###########################################################################

    def generate(self, id_, mm, mp, header, x_list):
        return DodicsPercentageStrategy().generate\
            (id_, mm, mp, header, x_list, with_additional=True)


class DodicsPercentageRequiredStrategy(AbsReportStrategy, Dodic):
    #############################################################################
    # Calculates DODIC coverage based off total DODICS in ESED requirements     #
    #############################################################################

    def generate(self, id_, mm, mp, header, x_list):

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
        colors = fh.getColorsList(1) #evaluated, late, [and additional] (planned takes last index)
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

        ax.axvline(len(Dodic.getOnlyPriorFYRange(x_list))-1+width+.1, ls='--', color='r') # draw FY divider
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

