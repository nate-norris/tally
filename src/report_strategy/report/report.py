"""
Created on 21 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD

Common report strategy functionality.
"""

import pandas as pd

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