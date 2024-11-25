
import pandas as pd

from report_strategy.abstract_report import AbsReportStrategy

class CostComparisonStrategy(AbsReportStrategy):
    #################################################################
    # conmpare the cost at each individual Ro/SLP to the            #
    #       cost for that DODIC in cost references                  #
    # will show if 'updated' cost is +- 10 percent of input cost    #
    #################################################################

    def generate(self, id_, mm, mp, header, x_list):
    
        ordered_projects = mm.indv.sort_values(by=['DODIC', 'FY_indv']) #metric master dodics evaluated indv
        output = {'DODIC':list(), 'Strata':list(), 'FY':list(), 'Project_ID':list(), 'Cost_Report':list(), 'Cost_Last':list(), 'Report_Off_10%':list()}
        for _, v in ordered_projects.iterrows():
            
            output['DODIC'].append(v['DODIC'])
            output['Strata'].append(v['Strata'])
            output['FY'].append(v['FY_indv'])
            output['Project_ID'].append(v['ID_indv']) #report id

            cost_report = v['Cost_indv']
            output['Cost_Report'].append(cost_report) #cost from report
            #cost of current dodic in report as seen in presets
            try:
                cost_last = mp.costs[mp.costs['DODIC'] == v['DODIC']]['Price'].values[0]
            except IndexError:
                cost_last = 0 #no cost associated to dodic
            output['Cost_Last'].append(cost_last)
            
            #upper and lower bounds
            lower = cost_last - (cost_last * .1)
            upper = cost_last + (cost_last * .1)
            if (cost_report <= lower) or (cost_report >= upper):
                output['Report_Off_10%'].append('YES')
            else:
                output['Report_Off_10%'].append('NO')

        output_df = pd.DataFrame(output, columns=output.keys()) #dataframe for output
        header = [0, 'Cost_Comparison', 'Compares cost as input during report to the last cost updated in presets for general awareness. Cost of zero for a given DODIC means it was not available']
        
        output = {'dodic cost at time of report vs. last official cost guidance': output_df}
        return (None, header, output) #no figure to return