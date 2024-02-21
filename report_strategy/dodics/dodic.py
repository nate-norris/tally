import report_strategy._utils as Utils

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