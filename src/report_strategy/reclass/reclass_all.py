"""
Strategy displaying reclassification decisions for serviceable,
unserviceable, inspection, and maintenance condition code decisions.

Created on 21 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from lib.graph import FigureHelper as fh
from lib.graph import GraphFormat, FloatPrecisionFormat, FigureFontProperties, \
    GraphColors
from report_strategy.abstract_report import AbsReportStrategy
from report_strategy._outputs import StrategyOutput
from report_strategy.reclass._enum_conditioncode import ConditionCode, \
    ConditionCategory
from report_strategy._enum_yearlabels import YearLabels

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    import pandas as pd
    from lib.graph import PlotResponse

class ReclassAllStrategy(AbsReportStrategy):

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
        category_keys: tuple = (ConditionCategory.SERVICEABLE.value,
            ConditionCategory.UNSERVICEABLE.value,
            ConditionCategory.INSPECTION.value,
            ConditionCategory.MAINTENANCE.value)
        colors: tuple = GraphColors.getColors(len(category_keys))

        # configured dataframe for excel supporting data output
        reclass_df_copy = ReclassAllStrategy.\
            _configureOutputDataFrame(year_labels, dataframes)
        # summarized dataframe for graph
        #   generates along x axis, y axis, and summary column
        df = fh.generateSummarizedPlotDataFrame("Year", "CC_Category", 
            "Total_Cost", reclass_df_copy, YearLabels.allLabels())

        # setup figure
        formatter = GraphFormat.MILLIONS # string format for values
        new_plt: PlotResponse = fh.newPlot(df) #figure, axes, and x_list
        # info needed for labeling the figure
        #   bar_width, column_sums, and column_indexes
        bar_info = fh.addXYPlot(new_plt.axes, df, colors) 
        # apply labeling
        fh.autoLabel(new_plt.axes, bar_info, label_format=formatter, 
            precision=FloatPrecisionFormat.TWO, 
            font=FigureFontProperties.XXSMALL)
        fh.addTable(df, colors, label_format=formatter, 
            precision=FloatPrecisionFormat.TWO)

        # format rest of figure
        new_plt.axes.yaxis.set_major_formatter(ticker.FuncFormatter(lambda 
            value, pos: formatter.getFormattedLabel(value, 
            FloatPrecisionFormat.ZERO)))
        new_plt.axes.set_ylabel("Value Reclassed ($M)")
        new_plt.axes.set_ylim(ymin=0, ymax=int(new_plt.axes.get_ylim()[1]*.05
            +new_plt.axes.get_ylim()[1]))
        plt.xticks(np.arange(len(df.columns)-1), list(df.\
            iloc[:, 1:].columns), fontsize=FigureFontProperties.XSMALL.value)
        plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
        plt.tight_layout(rect=[0,0,1,.97])
        plt.subplots_adjust(bottom=0.3)
        plt.title(title)

        return StrategyOutput({"All Reclassifications":df}, new_plt.figure)

    @staticmethod
    def _configureOutputDataFrame(year_labels: tuple[str], dataframes: \
        tuple[pd.DataFrame]) -> pd.DataFrame|tuple[pd.DataFrame]:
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
        df_orig: pd.DataFrame = dataframes[0] # unpack used dataframes
        # create copy of the dataframe with needed columns
        df = df_orig[["Year", "ID", "DODIC", "Cost", "Cost_Manual", 
            "Initial_CC", "Recommended_CC", "Assets_Affected"]].copy()
        # drop years not being evaluated
        df = df[df["Year"].isin(year_labels)]
        # determine condition code category
        df["CC_Category"] = df["Recommended_CC"].apply(
            lambda x: ConditionCode.getCategory(x))
        # filter by current condition code category
        df = df[df["CC_Category"].isin(
            [ConditionCategory.SERVICEABLE.value, 
            ConditionCategory.UNSERVICEABLE.value,
            ConditionCategory.INSPECTION.value,
            ConditionCategory.MAINTENANCE.value])]
        # merge cost when not pulled provided from evaluation 
        #   (manual cost entered)
        df["Unit_Cost"] = df["Cost"].fillna(df["Cost_Manual"]).round(2)
        # calculate total asset cost for each row
        df["Total_Cost"] = df.apply(lambda x: round(x["Unit_Cost"] * 
            x["Assets_Affected"], 2), axis=1)
        # remove no longer needed columns after calculations
        df = df.drop(columns=["Cost", "Cost_Manual"])

        return df