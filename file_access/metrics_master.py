
import pandas as pd

class MetricsMaster(object):
    #################################################################
    # access and methods for AS metrics data                        #
    # all data stored in pd.Dataframes                              #
    #################################################################

    MAIN_COLUMNS = ["FY_main","ID_main","DODIC(s)","Description","Test_Plan_Published", \
            "Type","Phase","Test_Planned_FY","Test_Planned_Qtr","Test_Conducted_FY", \
            "Test_Conducted_Qtr","Due","Published/Executed","Officer","Lead"]
    INDV_COLUMNS = ["FY_indv","ID_indv","DODIC","Strata","Component", \
            "Serialized","Cost_indv","Serviceable_Assets","Total_Assets","Ro","Ro_Placement","SLP_Initial",\
            "SLP_Evaluation","SLP_Saved","Planned_0T_Samples","Tested_Samples","Sufficient_Samples"]
    RECLASS_COLUMNS = ["ID_rcl","DODIC_rcl","Cost_rcl","Cost2_rcl", \
            "Initial_CC","Recommended_CC","Assets_Affected","Description"]

    FIRST_ID = "AAAAAA"
    LAST_ID = "ZZZZZZ"

    def __init__(self, path):
        def cleanDataframes():
            '''removes not needed rows and adds FY column '''
  
            #remove first and last not needed rows and empty rows (identify by FY nan)
            self._main = self._main[(self._main['ID_main'] != MetricsMaster.FIRST_ID) & \
                (self._main['ID_main'] != MetricsMaster.LAST_ID) & \
                (self._main['FY_main'].notna())]
            self._indv = self._indv[(self._indv['ID_indv'] != MetricsMaster.FIRST_ID) & \
                (self._indv['ID_indv'] != MetricsMaster.LAST_ID) & \
                (self._indv['FY_indv'].notna())]
            self._reclass = self._reclass[(self._reclass['ID_rcl'] != MetricsMaster.FIRST_ID) & \
                (self._reclass['ID_rcl'] != MetricsMaster.LAST_ID) & \
                (self._reclass['FY_rcl'].notna())]


            self._main['FY_main'] = self._main['FY_main'].astype(int)
            self._indv['FY_indv'] = self._indv['FY_indv'].astype(int)
            self._reclass['FY_rcl'] = self._reclass['FY_rcl'].astype(int)
      
            #add 'FYXX' to dataframe vs. 20XX
            #main added FYXX
            fym = list()
            for _, v in self._main.iterrows():
                fynew = "FY" + str(v['FY_main'])[-2:]
                #fynew = "FY" + str(v['FY_main'] % 100) #ISSUE with pandas FY11.0
                fym.append(fynew)
            self._main['FY2_main'] = fym

            #indv added FYXX
            fyi = list()
            for _, v in self._indv.iterrows():
                #int_FY = int(v['FY_indv'] % 100)
                fynew = "FY" + str(v['FY_indv'])[-2:]
                #fynew = "FY" + str(int_FY)
                fyi.append(fynew)
            self._indv['FY2_indv'] = fyi # ex: FY11 vice 2011
    
            # reclass added FYXX
            fyr = list()
            for _, v in self._reclass.iterrows():
                dfProject = self._main.loc[self._main['ID_main']==v['ID_rcl']] #identify row for project to grab FY
                fyr.append(dfProject['FY2_main'].to_numpy()[0])
            self._reclass['FY2_rcl'] = fyr

        self._path = path

        #initialize dataframes
        self._main = pd.DataFrame(columns=MetricsMaster.MAIN_COLUMNS)
        self._indv = pd.DataFrame(columns=MetricsMaster.INDV_COLUMNS)
        self._reclass = pd.DataFrame(columns=MetricsMaster.RECLASS_COLUMNS)

        #load reports
        self._main = pd.read_excel(self._path,sheet_name="Main")
        self._indv = pd.read_excel(self._path,sheet_name="Individual")
        self._reclass = pd.read_excel(self._path,sheet_name="Reclass")

        # prepare dataframes
        cleanDataframes()

    @property
    def main(self):
        return self._main
    @main.setter
    def main(self, var):
        self._main = var

    @property
    def indv(self):
        return self._indv
    @indv.setter
    def indv(self, var):
        self._indv = var

    @property
    def reclass(self):
        return self._reclass
    @reclass.setter
    def reclass(self, var):
        self._reclass = var

    def getSplitFYMain(self, x_list, stop_fy=None):
        ''' access FY data up to a stopping point FY
        used primarily for getting data by FY up to a point of execution and not beyond
        Params:
                x_list: (list) of fy values
                stop_fy: (str)
                    current fy to stop adding after previously finished FY
            Returns:
                (dict) split by FY 
        '''
        fySplitDict = dict()#holds split dataframe by year
        for fy in x_list:
            if fy == stop_fy:
                break
            fySplitDict[fy] = self._main[self._main['FY2_main'] == fy]

        return fySplitDict
        
    def getTestsAndDodicsByFY(self, x_list):
        ''' executed dodics by project for each FY
        Param:
            x_list - list of FYs to cover
        Returns:
            dictionary with planned dodics and test types for each FY
        '''
        executed_dict = dict()

        #NOTE implement if wanting to not get data at current fy
        # import report_strategy._utils as Utils
        # fy_now = Utils.getCurrentFiscalYear() #current fiscal year for current FY line
        #   replaces df_split of call below
        # df_split = self.getSplitFYMain(x_list, stop_fy=fy_now) #key is FY, value is dataframe of main,

        df_split = self.getSplitFYMain(x_list)
        for year, df in df_split.items():
            if year not in x_list: 
                continue #skip over earlier years that are not being covered
            
            fy_dict = dict() #stores lists of test types and project dodics
            types = list()
            dodics = list()
            for _, v in df.iterrows():
                project = v['ID_main']
                types.append(v['Type'])
                L_dodics_main = [x.strip() for x in v['DODIC(s)'].split(',')] #dodics in main for project
                L_dodics_indv =  list(self.indv[self.indv['ID_indv'] == project]['DODIC'].values) #dodics in indv for project
                L_dodics_rcl = list(self.reclass[self.reclass['ID_rcl'] == project]['DODIC_rcl'].values) #dodics in reclass for project
                
                unique_project = list(set(L_dodics_main + L_dodics_indv + L_dodics_rcl)) #combine unique dodics 
                dodics.append(unique_project)         
            
            
            fy_dict['Types'] = types
            fy_dict['DODICs'] = dodics
            executed_dict[year] = fy_dict

        return executed_dict