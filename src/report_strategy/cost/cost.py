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

from report_strategy.abstract_report import AbsReportStrategy
from report_strategy._outputs import StrategyOutput

class CostComparisonStrategy(AbsReportStrategy):

    def generate(self, year_labels: tuple[str], dataframes: 
        tuple[pd.DataFrame], title: str) -> StrategyOutput:
        """ ABSTRACT METHOD
        Implement for specific strategy report generation.

        :param year_labels: Years selected for this report.
        :type year_labels: tuple[str]
        :param dataframes: DataFrames from metrics master to perform needed 
            calculations.
        :type dataframes: tuple[pd.DataFrame]
        :param title: title of this strategy
        :type title: str
        :return: DataFrame and Figure needed for metric outputs.
        :rtype: StrategyOutput
        """
        eval_df_copy = CostComparisonStrategy.\
            _configureOutputDataFrame(year_labels, dataframes)
    
        return StrategyOutput({"Current to 0T Price Comparision": eval_df_copy}, None) # no figure
    
    @staticmethod
    def _configureOutputDataFrame(year_labels: tuple[str], dataframes: tuple[pd.DataFrame]) \
        -> pd.DataFrame|tuple[pd.DataFrame]:
        """ ABSTRACT METHOD
        Implement to configure the DataFrame that will be used for supporting
        data for each report metric. Call within implemented generate method.

        :param year_labels: Years selected for this report.
        :type year_labels: tuple[str]
        :param dataframes: Original sheet DataFrames. NOTE Original DataFrames 
        should be copied and never modified directly to avoid issues with how 
        different strategies access the data.
        :type dataframes: tuple[pd.DataFrame]
        :return: The DataFrame ready for output or multiple if needed.
        :rtype: pd.DataFrame|tuple[pd.DataFrame]
        """
        eval_df, cost_df = dataframes # unpack used dataframes
         # custom dataframe needed for this strategy
        eval_df_copy = eval_df[["Year_indv", "ID_indv", "DODIC", "Strata", 
            "Cost_indv"]].copy()
        #remove not needed year rows
        eval_df_copy = eval_df_copy[eval_df_copy["Year_indv"].isin(year_labels)]
        # align pricing from cost_df dataframe to eval_df_copy
        #   shows current 0T pricing
        eval_df_copy = eval_df_copy.merge(cost_df[["DODIC", "Price"]], 
            on="DODIC", how="left")
        # Fill missing values with a default value of 0
        eval_df_copy['Price'] = eval_df_copy['Price'].fillna(0)
        # determine if above or below 10 percent threshold
        eval_df_copy["Price_Off_10%"] = eval_df_copy.apply(lambda x: 
            "NA" if x["Price"]==0.00  else 
            "YES" if ((x["Cost_indv"]<=x["Price"]-(x["Price"]*.1)) or 
            (x["Cost_indv"] >=x["Price"]+(x["Price"]*.1))) 
            else "NO", axis=1)
        # rename columns
        eval_df_copy.rename(columns={"Year_indv": "Year", "ID_indv": 
            "Project_ID", "Cost_indv": "Cost_Report", "Price": "0T_Price"}, 
            inplace=True)
        
        return eval_df_copy