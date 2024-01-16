from collections import OrderedDict
import pandas as pd

import matplotlib.pyplot as plt

from report_strategy._abstract_report import AbsReportStrategy
import report_strategy._figure_helper as fh

######### REPORTS METRICS #####################################################
# The following report strategies generate reports for report analysis        #
###############################################################################

class Report(object):
    ###########################################################################
    # standard setup for Report reports                                       #       
    # assists in supporting data outputs                                      #
    ###########################################################################

    FORMAT = 'individual'
    PRECISION = '{:.0f}'
    Y_LABEL = '# Reports'
    TEST_TYPES_APPROVED = ['JST', 'IST', 'DM', 'FMI', 'SI', 'AAT', 'SAR', 'HS', 'IA', 'SSRA', 'CO']
    OVERWRITE_TEST = 'Ro/SLP'

    @staticmethod
    def getIncludedTests(planned_fy_dict, executed_fy_df):
        ''' only populates based off what tests have been planned and executed
        if a test type hasnt been planned or executed for the FY range in each dict 
            keys it will not be included. 
        Any test in planned that is not on the approved list will be 
            added under Ro/SLP test type
        Test types are reordered for ease of reading and chart display
        Param:
            planned_fy_dict - (dict)
                key: fiscal year
                value: (dict) with 'Types' and 'DODICs' and 'Funded' keys
            executed_fy_df - (dict)
                key: fiscal year
                value: pandas.Dataframe
        Returns:
            (list) of report types to be included
        '''

        test_types_included = set() #planned/executed test types

        # add each unique planned test type
        for _, types_dodics_dict in planned_fy_dict.items():
            for test_type in types_dodics_dict['Types']:
                #only adds each type once to set
                if test_type in Report.TEST_TYPES_APPROVED:
                    test_types_included.add(test_type)
                else: #add Ro/SLP if needed (unknown type ex. JST/IST, TBD)
                    test_types_included.add(Report.OVERWRITE_TEST)

        # add each unique executed test type
        for _, df in executed_fy_df.items():
            for _, row in df.iterrows():
                test_types_included.add(row['Type'])

        # adding Ro/SLP if required and prepare indexes for adding in order
        tt = [None] * len(test_types_included) #ordered list for tests
        #offset for test types following jst and ist since Ro/SLP may be added
        ro_slp_index = -1 # -1 not added
        if Report.OVERWRITE_TEST in test_types_included:
            if 'JST' in test_types_included and 'IST' in test_types_included:
                ro_slp_index = 2
            elif 'JST' in test_types_included or 'IST' in test_types_included:
                ro_slp_index = 1
            else:
                ro_slp_index = 0

            tt[ro_slp_index] = Report.OVERWRITE_TEST #Ro/SLP type added at specified index
            test_types_included.remove(Report.OVERWRITE_TEST) #remove so not iterated

        # add all tests in the approved order with Ro/SLP after JST/IST
        for type_approved in Report.TEST_TYPES_APPROVED: #go in order of approved types
            for i, type_included in enumerate(test_types_included): # go through all planned/executed to place in order
                if type_included == type_approved: #setting test type at specified index
                    if ro_slp_index == -1: # no roslp added add at whatever index i currently at
                        tt[i] = type_included
                    else: # ro slp was added
                        if i < ro_slp_index-1: #pre ro/slp
                            tt[i] = type_included
                        else: #after ro/slp
                            tt[i+1] = type_included


        # # add all tests in the approved order with Ro/SLP after JST/IST
        # for i, type_approved in enumerate(Report.TEST_TYPES_APPROVED):
        #     print('\n', i, type_approved)
        #     for type_included in test_types_included:
        #         print(type_included)
        #         if type_included == type_approved:
        #             print('same type')
        #             if i > (index-1): # 1 passed JST and IST so use offset index
        #                 print('greater than 1', modifier)
        #                 tt[i+modifier] = type_included
        #             else:
        #                 print('other')
        #                 tt[i] = type_included
        return tt

    @staticmethod
    def getSummarizedReportDf(planned, funded, executed):
        ''' planned vs funded vs executeed dataframe
        Param:
            planned, funded, and executed (dict) 
                key: (str) test type
                value: (dict) containing fiscal years to value counts
        Returns:
            pandas.Dataframe
        ''' 
        # create summary data
        summary = {'FY':list(), 'Test_Type':list(), 'Planned':list(), 'Funded':list(), 'Executed':list()}
        for tt, test_dict in planned.items():
            if tt == 'totals':
                break
            for fy, p_count in test_dict.items():
                summary['FY'].append(fy)
                summary['Test_Type'].append(tt)
                summary['Planned'].append(p_count)
                summary['Funded'].append(funded[tt][fy])
                summary['Executed'].append(executed[tt][fy])
        # summary of test planned by FY
        summary_df = pd.DataFrame(summary, columns=summary.keys())
        summary_df = summary_df.sort_values(by=['FY', 'Test_Type'])
        return summary_df

    @staticmethod
    def getFiveYearPlanFundDf(fy_list, five_reports):
        ''' detailed dataframe for plans by fy, previous fy reporting that fall into fy_list will be included
        Param:
            fy_list - (list) of fiscal years
            five_reports - (dict) with planned dodics and test types for each FY
                key: fiscal year
                value: (dict) containing keys 'Types' and 'DODICs'
                    as well 'Funded' and 'Reporting_FY'
                    method shared in metrics master and implemented differently
        Returns:
            pandas.Dataframe
        ''' 

        five_plan = {'Planned_FY':list(), 'Planned_Type':list(), 'Planned_DODIC(s)':list(), 'Funded':list()}
        for _, fy_dict in five_reports.items():
            for i, fy in enumerate(fy_dict['Reporting']):
                if fy not in fy_list: # reporting fy may not be what is being looked at
                    continue

                five_plan['Planned_FY'].append(fy)
                five_plan['Planned_Type'].append(fy_dict['Types'][i]) #will be left as TBD
                five_plan['Planned_DODIC(s)'].append(fy_dict['DODICs'][i])
                five_plan['Funded'].append(fy_dict['Funded'][i])

        five_df = pd.DataFrame(five_plan, columns=five_plan.keys())
        five_df = five_df.sort_values(by=['Planned_FY', 'Planned_Type'])
        return five_df

    @staticmethod
    def getExecutedDf(executed_fy_df):
        ''' get output dataframe for executed tests
        Param:
            executed_fy_df - (dict) 
                key:containing pandas.Dataframe for each fy
                value: pandas.Dataframe
        Returns:
            pandas.Dataframe
        ''' 
        ex = {'Reported_FY':list(), 'Test_Type':list(), 'DODIC(s)':list(), 'Report_ID':list()}
        for fy, df in executed_fy_df.items():
            for _, v in df.iterrows():
                ex['Reported_FY'].append(fy)
                ex['Test_Type'].append(v['Type'])
                ex['DODIC(s)'].append(v['DODIC(s)'])
                ex['Report_ID'].append(v['ID_report'])

        ex_df = pd.DataFrame(ex, columns=ex.keys())
        ex_df = ex_df.sort_values(by=['Reported_FY', 'Test_Type'])
        return ex_df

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

    def generate(self, id_, mm, mp, header, x_list):
        #types and dodics by FY
        five_year_reports = mp.getTestsAndDodicsByFY(x_list)
        # dataframes by FY
        executed_FY_reports = mm.getSplitFYMain(x_list)
        colors = fh.getColorsList(2)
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

class ReportTypesStrategy(AbsReportStrategy, Report):
    ###########################################################################
    # reports completed by FY against how many reports are planned and are    #
    #       broken down and displayed by type                                 #                                                     #
    # planned reports are taken directly from DODIC Matrix by FY              #
    # if a reports due date is moved it needs to be reflected in the DODIC    #
    #       Matrix. Exceptions are not created for late reports.              # 
    # data output will show planned vs executed reports by type as well as    #
    #       a breakdown of the DODIC Matrix for reference.                    #
    # if a project type is 'TBD' or anything not specified in metrics master  #
    #       it will automatically be determine to be an Ro/SLP project type.  #
    #       This is so combination JST/ISTs or TBD are ordinarily updates to  #
    #       Ro or SLP                                                         #
    ###########################################################################

    def generate(self, id_, mm, mp, header, x_list):

        #types and dodics by FY
        
        five_year_reports = mp.getTestsAndDodicsByFY(x_list)
        # dataframes by FY
        executed_FY_reports = mm.getSplitFYMain(x_list)
        # order tests list for this report, include Ro/SLP
        test_types_this_report = Report.getIncludedTests(five_year_reports, executed_FY_reports)
        colors = fh.getColorsList(len(test_types_this_report)) #colors for test types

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
        width = 0.7
        rect1 = fh.addXYPlot(ax, funded_dict, x_list, colors, ind_x, width=width, sub_column_index=0, sub_column_count=2, space=True)
        rect2 = fh.addXYPlot(ax, executed_dict, x_list, colors, ind_x, width=width, sub_column_index=1, sub_column_count=2, space=True)
        ##assign height labels to top rectangles
        fh.autoLabel(rect1, ax, format_val=Report.FORMAT, totals=funded_dict['totals'], precision=Report.PRECISION)
        fh.autoLabel(rect2, ax, format_val=Report.FORMAT, totals=executed_dict['totals'], precision=Report.PRECISION)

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

    def generate(self, id_, mm, mp, header, x_list):

        #types and dodics by FY
        five_year_reports = mp.getTestsAndDodicsByFY(x_list)
        # dataframes by FY
        executed_FY_reports = mm.getSplitFYMain(x_list)
        # order tests list for this report, include Ro/SLP
        test_types_this_report = Report.getIncludedTests(five_year_reports, executed_FY_reports)
        colors = fh.getColorsList(len(test_types_this_report)) #colors for test types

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