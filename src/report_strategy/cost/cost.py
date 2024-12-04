"""
Compare the cost entered on each individual evaluation to those show in DODIC
cost reference. Cost is compared to a 10 percent threshold.

Created on 7 Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
import pandas as pd
import joblib

from report_strategy.abstract_report import AbsReportStrategy

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from report_strategy import StrategyOutput

class CostComparisonStrategy(AbsReportStrategy):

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
        
        eval_df, cost_df = dataframes
        joblib.dump(cost_df, 'df_state2.joblib')
        return None
        # custom dataframe needed for this strategy
        eval_df_copy = eval_df[["Year_indv", "ID_indv", "DODIC", "Strata", 
            "Cost_indv"]].copy()
        eval_df_copy.rename(columns={"Year_indv": "Year", "ID_indv": 
            "Project_ID", "Cost_indv": "Cost_Report"}, inplace=True)
        # eval_df_copy["Cost_Report"] = eval_df_copy["DODIC"].apply(lambda x: cost_df[cost_df["DODIC"]== x]["Price"].squeeze())
        joblib.dump(eval_df_copy, 'df_state.joblib')
        # print(eval_df_copy)

        # Perform transformations or analysis
        # df_copy['new_column'] = df_copy['column1'].apply(lambda x: x * 2)
    

        # cost_df[cost_df["DODIC"]== v["DODIC"]]["Price"].squeeze()
        #evaluations

        # mm, mp, header, x_list = 0, 0, 0, 0
    
        # ordered_projects = mm.indv.sort_values(by=['DODIC', 'FY_indv']) #metric master dodics evaluated indv
        # output = {'DODIC':list(), 'Strata':list(), 'FY':list(), 'Project_ID':list(), 'Cost_Report':list(), 'Cost_Last':list(), 'Report_Off_10%':list()}
        # for _, v in ordered_projects.iterrows():
            
        #     output['DODIC'].append(v['DODIC'])
        #     output['Strata'].append(v['Strata'])
        #     output['FY'].append(v['FY_indv'])
        #     output['Project_ID'].append(v['ID_indv']) #report id

        #     cost_report = v['Cost_indv']
        #     output['Cost_Report'].append(cost_report) #cost from report
        #     #cost of current dodic in report as seen in presets
        #     try:
        #         cost_last = mp.costs[mp.costs['DODIC'] == v['DODIC']]['Price'].values[0]
        #     except IndexError:
        #         cost_last = 0 #no cost associated to dodic
        #     output['Cost_Last'].append(cost_last)
            
        #     #upper and lower bounds
        #     lower = cost_last - (cost_last * .1)
        #     upper = cost_last + (cost_last * .1)
        #     if (cost_report <= lower) or (cost_report >= upper):
        #         output['Report_Off_10%'].append('YES')
        #     else:
        #         output['Report_Off_10%'].append('NO')

        # output_df = pd.DataFrame(output, columns=output.keys()) #dataframe for output
        # header = [0, 'Cost_Comparison', 'Compares cost as input during report to the last cost updated in presets for general awareness. Cost of zero for a given DODIC means it was not available']
        
        # output = {'dodic cost at time of report vs. last official cost guidance': output_df}
        # return (None, header, output) #no figure to return