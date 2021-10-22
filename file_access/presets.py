from os import path
import report_strategy._utils as Utils
import pandas as pd
import numpy as np

class MetricsPresets(object):
    #################################################################
    # all report presets including                                  #
    #   inclusion, dodics planned, funding, planned observations,   #
    #   required dodics                                             #
    #################################################################

    REPORT_PRESET_COLUMNS = ["ID", "Report_Title", "Report_Description", "Start_FY", "End_FY", "Include"]
    FY_PRESET_COLUMNS = ["FY", "Observations", "Funding"]
    FY_COST_COLUMNS = ["DODIC", "Cost"]
    DODICS_REQUIRED = ['DODIC',]

    FIRST_ID = "AAAAAA"
    LAST_ID = "ZZZZZZ"

    def __init__(self, path):

        self._path = path #path to master

        #setup columns
        self._fy_funding = pd.DataFrame(columns=MetricsPresets.FY_PRESET_COLUMNS)
        self._costs = pd.DataFrame(columns=MetricsPresets.FY_COST_COLUMNS)
        self._dodics_required = pd.DataFrame(columns=MetricsPresets.DODICS_REQUIRED)

        # read in data
        self._fy_funding = pd.read_excel(self._path, sheet_name="FY_Funding")
        self._costs = pd.read_excel(self._path, sheet_name="DODIC_Costs")
        self._dodics_required = pd.read_excel(self._path, sheet_name="DODICs_required")
    
    @property
    def costs(self):
        ''' last costs placed in metric presets file 
        Returns: 
            (pd.DataFrame) of costs
        '''
        return self._costs

    def getFundingByFy(self, x_list):
        ''' Returns user specified funding for each fy that is provided in x_list
            Param: 
                x_list - (list) of FYs
            Returns:
                (dict) 
                    key: (str) FYXX
                    value: ()
        '''
        funding = dict()
        for  _, v in self._fy_funding.iterrows():
            if v['FY'] in x_list:
                funding[v['FY']] = v['Funding_SLAAT']
        return funding

    def getTestsAndDodicsByFY(self, x_list):
        ''' planned dodics by project for each FY. User provides x list of fiscal years. 
        NOTE All items within the provided fiscal years will be taken in as well as any previous 
            fys that share a reporting fy that is in x list. This way users can view prior 'planned' 
            test that had a later reporting. Planned tests falling after x_list are not needed.
        Param:
            x_list - (list) of FYs to cover
        Returns:
            (dict) with planned dodics and test types for each FY
                key: fiscal year
                value: (dict) containing keys 'Types' and 'DODICs'
                    as well 'Funded' and 'Reporting_FY'
                    method shared in metrics master and implemented differently
        '''
        def getTestDodicFundedReportingLists(dodic_coverage_df, column_id):
            ''' get separate lists for 5 year outlook series at provided column index
            this is mean to be applied to a single series at index
            Params:
                dodic_coverage_df - (pandas.DataFrame) of five year plan
                column_id = (int)
            Returns: (tuple) of (list) including ...
                test types, dodics, funded boolean and reporting FY
            '''
            
            test_series = dodic_coverage_df.iloc[1:, column_id] #test type series
            dodic_series = dodic_coverage_df.iloc[1:, column_id+1] #dodic series: column next to test types
            funded_series = dodic_coverage_df.iloc[1:, column_id+2] #whether test was funded
            reporting_series = dodic_coverage_df.iloc[1:, column_id+3] #fy report is planned to be due

            #report type
            tests = Utils.removeSeriesNullToList(test_series)
            # dodics in each report type
            i = 0
            dodic_string_list = Utils.removeSeriesNullToList(dodic_series)
            for string_d in dodic_string_list: #split dodic strings into list
                d_projects = [x.strip() for x in string_d.split(',')]
                dodic_string_list[i] = d_projects #overwrite string is list as split lit
                i += 1
            # True or False if planned project was funded
            funded = list()
            for v in funded_series.iteritems():
                if v[1] == 'YES':
                    funded.append(True)
                elif v[1] == 'NO':
                    funded.append(False)
                else:
                    break
            # reporting FY (due) and not just testing
            reporting = Utils.removeSeriesNullToList(reporting_series)

            return (tests, dodic_string_list, funded, reporting)

        pd.set_option('display.max_rows', 500)
        pd.set_option('display.max_columns', 500)
        pd.set_option('display.width', 1000)

        #fill in data of dodics planned for provided FYs
        # not included as class attribute since this is dynamic
        five_year_df = pd.DataFrame(columns=x_list)
        five_year_df = pd.read_excel(self._path, sheet_name="Funded_Test_DODICs")

        dodics_planned = dict()
        first_index = None #save index at beginning fy to check any prior possible entries that belong
        for fy in x_list:
            fy_dict = dict() #stores lists of test types and project dodics 

            # get test type and project dodic columns as pd.Series
            column_id = five_year_df.columns.get_loc(fy) #index at current fy (project type)

            if first_index == None:
                first_index = column_id

            tests, dodics, funded, reporting = getTestDodicFundedReportingLists(five_year_df, column_id)
            fy_dict['Types'] = tests #report type
            fy_dict['DODICs'] = dodics
            fy_dict['Funded'] = funded
            fy_dict['Reporting'] = reporting # reporting FY (due) and not just testing
        
            dodics_planned[fy] = fy_dict #assign fy data to dict

        # add any missing tests that might be set 'reporting' in prior planned fys not selected
        #iterate from beginning of five year sheet to first selected fy
        for i in range(0, first_index, 4):
            types_list, dodic_string_list, funded, reporting_list = \
                getTestDodicFundedReportingLists(five_year_df, i)
            for i, reporting_fy in enumerate(reporting_list):
                if reporting_fy in x_list: #currently required reporting fy found
                    dodics_planned[reporting_fy]['Types'].append(types_list[i])
                    dodics_planned[reporting_fy]['DODICs'].append(dodic_string_list[i])
                    dodics_planned[reporting_fy]['Funded'].append(funded[i])
                    dodics_planned[reporting_fy]['Reporting'].append(reporting_fy)

        return dodics_planned

    def getRequiredDodics(self):
        ''' get all dodics required for testing
        Returns:
            (list)
        '''
        return self._dodics_required['DODIC'].tolist()
    
    def getPlannedObservationsByFy(self, x_list):
        ''' Returns user specified report planned count for each fy that is provided in x_list
            Param: 
                x_list - list of FYs
            Returns:
                dict of FY to planned reports
        '''
        #TODO not implemented update
        obs = dict()
        for _, v in self._fy_funding.iterrows():
            if v['FY'] in x_list:
                obs[v['FY']] = v['Observations']
        return obs