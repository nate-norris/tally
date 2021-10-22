import report_strategy.reclass as reclass
import report_strategy.slp as slp
import report_strategy.reports as reports
import report_strategy.dodics as dodics

class TallyReports(object):
    #############################################################################
    # store report ids, title, description and associated report strategy       #
    #############################################################################

    # all data at program level for reports
    REPORTS = {
        1: {'strategy':reclass.ReclassAllStrategy(), 
            'title': 'Reclass Decisions Affecting Serviceable Assets', 
            'description': 'All reclassifications (serviceable, unserviceable, inspection and maintenance) ' + \
            'and the value of serviceable assets that have been affected by the decision. ' + \
            'The value is calculated as serviceable assets * cost of each asset ' + \
            'at the time of reclassification. Previous condition code is not taken into ' + \
            'account. Reclassifications affecting zero assets are not tracked. ' + \
            'serviceable: (A,B,C,D,N), unserviceable: (H,P,V), inspection: ' + \
            '(J,L), maintenance: (M,E,F,G)'}, 
        2: {'strategy': reclass.ReclassServiceableMaintenanceStrategy(), 
            'title': 'Reclass Decisions (Serviceable, Maintenance) Affecting Serviceable Assets', 
            'description': 'Serviceable and maintenance reclassifications ' + \
            'and the value of serviceable assets that have been affected by the decision. ' + \
            'The value is calculated as serviceable assets * cost of each asset ' + \
            'at the time of reclassification. Previous condition code is not taken into ' + \
            'account. Reclassifications affecting zero assets are not tracked. ' + \
            'serviceable: (A,B,C,D,N), maintenance: (M,E,F,G)'}, 
        3: {'strategy': reclass.ReclassServiceableStrategy(), 
            'title': 'Serviceable Reclass Affecting Serviceable Assets', 
            'description': 'Serviceable reclassifications ' + \
            'and the value of serviceable assets that have been affected by the decision. ' + \
            'The value is calculated as serviceable assets * cost of each asset ' + \
            'at the time of reclassification. Previous condition code is not taken into ' + \
            'account. Reclassifications affecting zero assets are not tracked. ' + \
            'serviceable: (A,B,C,D,N)'},  
        4: {'strategy': reclass.ReclassMaintenanceStrategy(), 
            'title': 'Maintenance Reclass Affecting Serviceable Assets', 
            'description': 'Maintenance reclassifications ' + \
            'and the value of serviceable assets that have been affected by the decision. ' + \
            'The value is calculated as serviceable assets * cost of each asset ' + \
            'at the time of reclassification. Previous condition code is not taken into ' + \
            'account. Reclassifications affecting zero assets are not tracked. ' + \
            'maintenance: (M,E,F,G)'}, 
        5: {'strategy': reports.ReportNumberStrategy(), 
            'title': 'Assessments Funded vs. Executed', 
            'description': 'Total reports completed in FY against planned and funded reports for that FY. '+\
            'Reports are considered planned if included in the last 3/5 year plan. ' +\
            'Test type is not taken '+\
            'into account only the total number planned.'}, 
        6: {'strategy': reports.ReportTypesStrategy(), 
            'title': 'Assessments Funded vs. Executed By Type', 
            'description': 'Total reports completed in FY against planned and funded reports for that FY. '+\
            'Reports are considered planned if included in the last 3/5 year plan. ' +\
            'If a type is not labeled as the accepted test types  '+\
            'it will be seen as an Ro/SLP Report.'},  
        7: {'strategy': reports.ReportPlannedVsFundedVsExecutedStrategy(), 
            'title': 'Assessments Planned vs. Funded vs. Executed', 
            'description': 'Planned reports vs funded reports vs executed reports for an FY. '+\
            'Reports are considered planned if included in the last 3/5 year plan and funded if marked as funded. ' +\
            'If a type is not labeled as the accepted test types  '+\
            'it will be seen as an Ro/SLP Report.'},
        8: {'strategy': slp.SLPDecisionStrategy(), 
            'title': 'SLP Decisions Percentage', 
            'description': 'A pie chart of all past SLP decisions. Select the range you want to include '+\
            'in what fiscal years are accounted for. Range of years will be shown in the '+\
            'report. SLP Decisions that have no count in the selected range are not included. NA reports (no SLP decision) ' +\
            'will be included in supporting data but not in the chart.'}, 
        9: {'strategy': slp.SLPAllServiceableValueStrategy(), 
            'title': 'Value of Serviceable Assets Affected By SLP Decisions', 
            'description': 'SLP: servieceable assets affected by every SLP decision by FY. Cost is calculated '+\
            'as assets * unit cost.'}, 
        10: {'strategy': slp.SLPAllTotalValueStrategy(), 
            'title': 'Value of Total Assets Affected By SLP Decisions', 
            'description': 'SLP: total assets (serviceable and unserviceable) affected by every SLP decision by FY. Cost is calculated as '+\
            'assets * unit cost.'}, 
        11: {'strategy': slp.SLPAllServiceableVsTotalValueStrategy(), 
            'title': 'Value of Serviceable Vs. Total Assets Affected By SLP Decisions', 
            'description': 'SLP: servieceable vs total assets for every SLP decision by FY. Cost is calculated '+\
            'as assets * unit cost.'}, 
        12: {'strategy': slp.SLPProcurementDefermentOriginalStrategy(), 
            'title': 'Procurement Deferment (original)', 
            'description': 'SLP: procurement deferement. Establish and extend SLP decisions for serviceable '+\
            'assets by FY. Cost is calculated as assets * unit cost.'}, 
        13: {'strategy': slp.SLPProcurementDefermentYearExtensionStrategy(), 
            'title': 'Procurement Deferment (by year)', 
            'description': 'SLP: procurement deferement. Establish and extend SLP decisions for serviceable '+\
            'assets by FY. Cost is calculated as (cost / prior SLP) * '+\
            '(new SLP - prior SLP) * serviceable assets. This equates to cost of assets per year * years extended'+\
            ' * assets affected'}, 
        14: {'strategy': slp.SLPProcurementDefermentOffAssetsStrategy(), 
            'title': 'Procurement Deferment (by assets)', 
            'description': 'SLP: procurement deferement. Establish and extend SLP decisions for serviceable '+\
            'assets by FY.'},
        15: {'strategy': slp.SLPIdentifiedUnhealthyStrategy(), 
            'title': 'Unhealthy Assets Identified: Value of Unhealthy Serviceable Assets Revoked', 
            'description': 'SLP: revoked serviceable asset values by FY'}, 
        16: {'strategy': dodics.NumDodicsEvaluatedRepeatedStrategy(), 
            'title': 'DODICs Evaluated and Repeated', 
            'description': 'Unique and repeated dodics that were evaluated by FY. DODICs that repeat multiple times '+\
            'within a given FY will be counted as well.'}, 
        17: {'strategy': dodics.DodicsEvaluatedVsPlannedStrategy(), 
            'title': 'DODICSs Planned Vs. Evaluated by FY', 
            'description': 'A view on DODIC coverage. this counts dodics evaluated (planned and unplanned). The executed '+\
            'DODICs are compare to planned dodics by FY. DODICs are considered planned based off 3/5 year plan and if they was '+\
            'funding available. Also shows projected planned dodics after current FY.'}, 
        18: {'strategy': dodics.DodicsPercentageStrategy(), 
            'title': 'DODIC Coverage (5 year plans)', 
            'description': 'coverage: percentage of dodics covered out of planned for each FY. Shows dodics '+\
            'covered that were previously planned and later covered. Percentages are based out '+\
            'of unique dodics within selected time frame and are drawn from the 5 year plans. '+\
            '100% is the individual count of all unique DODICs in the selected time frame. '+\
            'Our execution would hit 100% if we hit all unique DODICs at least once in the '+\
            'time frame. Dodics that were covered and not planned are not included in this graph.'}, 
        19: {'strategy': dodics.DodicsPercentageWithAdditionalStrategy(), 
            'title': 'DODIC Coverage (5 year plans) with Additional', 
            'description': 'coverage: Includes additional dodics that were not in planned dodics. '+\
            '"Additional" is not defined as those executed that were previously planned and not hit. '+\
            '"Additional" is DODICS that were NEVER planned in the selected time frame and executed.'},
        20: {'strategy': dodics.DodicsPercentageRequiredStrategy(), 
            'title': 'DODIC Coverage (0T requirements)', 
            'description': 'coverage: percentage of dodics covered out of required by 0T. Shows unique dodics '+\
            'covered by FY as they are executed against what is currently required by 0T.'+\
            'Our execution would hit 100% if we hit all unique DODICs at least once out of '+\
            'the DODICs required. Dodics that were covered and not required are not included in this graph.'}
    }

    @staticmethod
    def getIdsToStrategies():
        ''' get strategy method applied to a specific strategy id
        Returns: 
            (dict)
                key: int
                value: report_strategy.AbsReportStrategy
        '''
        d = dict()
        for k, v in TallyReports.REPORTS.items():
            d[k] = v['strategy']
        return d