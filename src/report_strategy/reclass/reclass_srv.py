"""
Strategy displaying reclassification decisions

Created on 21 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause

Covers reclassification of all serviceable decisions only.
"""
from __future__ import annotations

# import numpy as np
# import matplotlib.pyplot as plt
# import matplotlib.ticker as ticker
# 
# from .reclass import Reclass


#TODO confirm imports are placed below
import matplotlib.pyplot as plt

from lib.graph import GraphColors
from lib.graph import FigureHelper as fh
from report_strategy.abstract_report import AbsReportStrategy
from report_strategy._outputs import StrategyOutput
from report_strategy.reclass._enum_conditioncode import ConditionCode, \
    ConditionCategory

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    import pandas as pd
   


class ReclassServiceableStrategy(AbsReportStrategy):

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
        
        category_keys: tuple = (ConditionCategory.SERVICEABLE.value,)
        # colors: tuple = GraphColors.getColors(len(category_keys)) TODO move this to figure helper if you can based off unique keys

        # configured dataframe for excel supporting data output
        reclass_df_copy = ReclassServiceableStrategy._configureOutputDataFrame(year_labels, dataframes)

        # summarized dataframe for graph
        summary_df = fh.generateSummarizedPlotDataFrame("Year", "CC_Category", "Total_Cost", reclass_df_copy)
        figure = fh.generateFigure(summary_df)
        
#         fig, ax = plt.subplots()
#         ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
#         rect_total = fh.addXYPlot(ax, reclassTypes, x_list, colors, ind_x)
#         fh.autoLabel(rect_total, ax, format_val=Reclass.FORMAT, totals=reclassTypes['totals'], precision=Reclass.PRECISION)#assign height labels to top rectangles
            
#         ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatMillions))
#         ax.set_ylabel(Reclass.Y_TITLE)
#         ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
#         plt.xticks(ind_x, x_list)
#         plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
#         plt.tight_layout(rect=[0,0,1,.97])
#         plt.title(header[1])

#         return (fig, header, {'': output_df})



        # by each category key (serviceable, unserviceable)
        #   store the summed Total_Cost of each year_labels value
        #   also store the total of all summed year_labels in that category key

        return None
    
    def _configureOutputDataFrame(year_labels: tuple[str], dataframes: \
        tuple[pd.DataFrame]) -> pd.DataFrame:
        """ ABSTRACT METHOD
        Implement to configure the DataFrame that will be used for supporting
        data for each report metric. Call within implemented generate method.

        :param year_labels: Years selected for this report.
        :type year_labels: tuple[str]
        :param dataframes: Original sheet DataFrames. NOTE Original DataFrames 
        should be copied and never modified directly to avoid issues with how 
        different strategies access the data.
        :type dataframes: tuple[pd.DataFrame]
        
        :return: The DataFrame ready for output.
        :rtype: pd.DataFrame
        """
        df_orig: pd.DataFrame = dataframes[0] # unpack used dataframes
        # create copy of the dataframe with needed columns
        df = df_orig[["Year", "ID", "DODIC", "Cost", "Cost_Manual", 
            "Initial_CC", "Recommended_CC", "Assets_Affected"]].copy()
        # drop years not being evaluated
        df = df[df["Year"].isin(year_labels)]
        # determine condition code category
        df["CC_Category"] = df["Recommended_CC"].apply(lambda x: ConditionCode.getCategory(x))
        # filter by current condition code category
        df = df[df["CC_Category"]==ConditionCategory.SERVICEABLE.value]
        # merge cost when not pulled provided from evaluation (manual cost entered)
        df["Unit_Cost"] = df["Cost"].fillna(df["Cost_Manual"]).round(2)
        # calculate total asset cost for each row
        df["Total_Cost"] = df.apply(lambda x: round(x["Unit_Cost"] * x["Assets_Affected"], 2), axis=1)
        # remove no longer needed columns after calculations
        df = df.drop(columns=["Cost", "Cost_Manual"])
        # sort the dataframe
        df = df.sort_values(by=["Year", "CC_Category", "DODIC"])

        return df


# class ReclassServiceableStrategyOld(AbsReportStrategy, Reclass):
#     ###########################################################################
#     # reclassification of DODICs including serviceable only                   #
#     # cost calculated is serviceable assets * unit cost                       #
#     ###########################################################################
    
#     def generate(self, year_labels: tuple[str], dataframes: 
#         tuple[pd.DataFrame]) -> StrategyOutput:
#         """ ABSTRACT METHOD
#         Implement for specific strategy report generation.

#         :param year_labels: Years selected for this report.
#         :type year_labels: tuple[str]
#         :param dataframes: DataFrames from metrics master to perform needed calculations.
#         :type dataframes: tuple[pd.DataFrame]
#         :return: DataFrame and Figure needed for metric outputs.
#         :rtype: StrategyOutput
#         """
#         return

#         category_keys = ['serviceable']
#         colors = GraphColors.getColors(len(category_keys))
#         reclassTypes = fh.getXInitial(category_keys, x_list, initial=0)
#         r = Reclass()
        
#         for _, v in mm.reclass.iterrows():
#             year = str(v['FY2_rcl'])
#             if year not in x_list: #don't use not covered FYs
#                 continue
#             if not np.isnan(v['Cost_rcl']):
#                 dodic_cost = v['Cost_rcl']
#             else:
#                 dodic_cost = v['Cost2_rcl']
#             cost = dodic_cost * v['Assets_Affected']
#             category = 'serviceable' if v['Recommended_CC'] in Reclass.SERVICEABLE  else None
            
#             if category: #assigned a category (serviceable)
#                 reclassTypes[category][year] += cost
#                 reclassTypes['totals'][year] += cost

#                 r.appendData(year, category,v['DODIC_rcl'], v['Initial_CC'], \
#                     v['Recommended_CC'], dodic_cost, v['Assets_Affected'], cost)

#         output_df = pd.DataFrame(r.data, columns=r.data.keys())
#         output_df = output_df.sort_values(by=['FY', 'Reclass_Category', 'DODIC'])

#         fig, ax = plt.subplots()
#         ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
#         rect_total = fh.addXYPlot(ax, reclassTypes, x_list, colors, ind_x)
#         fh.autoLabel(rect_total, ax, format_val=Reclass.FORMAT, totals=reclassTypes['totals'], precision=Reclass.PRECISION)#assign height labels to top rectangles
            
#         ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatMillions))
#         ax.set_ylabel(Reclass.Y_TITLE)
#         ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
#         plt.xticks(ind_x, x_list)
#         plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
#         plt.tight_layout(rect=[0,0,1,.97])
#         plt.title(header[1])

#         return (fig, header, {'': output_df})