"""
Planned (and funded) reports by year against the reports that were actually
executed in that year. Only tracking number of reports and not report types.

Created on 21 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD
"""
from __future__ import annotations

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from lib.graph import FigureHelper as fh
from lib.graph import FloatPrecisionFormat, FigureFontProperties, \
    GraphColors
from report_strategy.abstract_report import AbsReportStrategy
from report_strategy._outputs import StrategyOutput
from report_strategy._enum_yearlabels import YearLabels

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from lib.graph import PlotResponse

import joblib

class ReportNumberStrategy(AbsReportStrategy):
    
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
        category_keys: tuple = ("Funded", "Executed")
        colors: tuple = GraphColors.getColors(len(category_keys))

        # configured dataframe for excel supporting data output
        exec_df, planned_df = ReportNumberStrategy._configureOutputDataFrame(year_labels, dataframes)

        # all executed reports counts
        # count occurances of tests in a year
        exec_count_df = exec_df["Year"].value_counts().sort_index()
        # reshape into dataframe with single row for year counts
        exec_count_df = pd.DataFrame(exec_count_df).T
        # drop unwanted count row
        exec_count_df = exec_count_df.reset_index(drop=True)
        # remove column header at row start index
        exec_count_df.columns.name = None
        # Add a new column as the first column with a default value
        exec_count_df.insert(0, "Category", "Executed")

        # all planned (funded) reports by planned reporting year
        planned_count_df = planned_df["Reporting_Year"].value_counts().sort_index()
        # reshape into dataframe with single row for year counts
        planned_count_df = pd.DataFrame(planned_count_df).T
        # drop unwanted count row
        planned_count_df = planned_count_df.reset_index(drop=True)
        # remove column header at row start index
        planned_count_df.columns.name = None
        # Add a new column as the first column with a default value
        planned_count_df.insert(0, "Category", "Funded")

        # setup figure
        new_plt: PlotResponse = fh.newPlot(exec_count_df) #figure, axes, and x_list
        # info needed for labeling the figure
        #   bar_width, column_sums, and column_indexes
        exec_bar_info = fh.addXYPlot(new_plt.axes, exec_count_df, colors[:1], sub_column_index=0, sub_column_count=2, space=True)
        planned_bar_info = fh.addXYPlot(new_plt.axes, planned_count_df, colors[1:2], sub_column_index=1, sub_column_count=2, space=True) 
        # add labels to bars
        fh.autoLabel(new_plt.axes, exec_bar_info, precision=FloatPrecisionFormat.ZERO, font=FigureFontProperties.XXSMALL)
        fh.autoLabel(new_plt.axes, planned_bar_info, precision=FloatPrecisionFormat.ZERO, font=FigureFontProperties.XXSMALL)

        # format rest of figure
        new_plt.axes.set_ylabel("# Reports")
        new_plt.axes.set_ylim(ymin=0, ymax=int(new_plt.axes.get_ylim()[1]*.05
            +new_plt.axes.get_ylim()[1]))
        plt.xticks(np.arange(len(exec_count_df.columns)-1), list(exec_count_df.\
            iloc[:, 1:].columns), fontsize=FigureFontProperties.XSMALL.value)
        plt.title(title)
        plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
        plt.tight_layout(rect=[0,0,1,.97])

        return StrategyOutput([ exec_df, planned_df], new_plt.figure)
    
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
        # unpack used dataframes
        exec_df: pd.DataFrame = dataframes[0].copy()
        planned_df: pd.DataFrame = dataframes[1].copy()

        # boolean mask return only those projects that were funded
        planned_df = planned_df[planned_df["Funded"]]
        planned_df = planned_df.drop(columns="Funded")
        # only those projects who are reporting in one of the selected years
        planned_df = planned_df[planned_df["Reporting_Year"].\
            isin(year_labels)]
        # ensure custom order followed for years
        planned_df["Reporting_Year"] = pd.Categorical(planned_df["Reporting_Year"], categories=year_labels, ordered=True)
        # apply the sort and respect custom order
        planned_df = planned_df.sort_values(by=["Reporting_Year", "Test_Type"])

        # only executed reports within selected years
        exec_df = exec_df[exec_df["Year"].isin(year_labels)]
        # ensure custom order followed for years
        exec_df["Year"] = pd.Categorical(exec_df["Year"], categories=year_labels, ordered=True)
        # apply the sort and respect custom order
        exec_df = exec_df.sort_values(by=["Year", "Type"])
 
        return (exec_df, planned_df)