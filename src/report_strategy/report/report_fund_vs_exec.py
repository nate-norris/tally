"""
Planned (including funded and not funded) against planned and funded 
against assessments executed by year. Displays breakdown of each type of
assessment.

Created on 21 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD
"""
from __future__ import annotations

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from src.file_access import ApprovedAssessments
from lib.graph import FigureHelper as fh
from lib.graph import FloatPrecisionFormat, FigureFontProperties, \
    GraphColors
from report_strategy.abstract_report import AbsReportStrategy
from report_strategy._outputs import StrategyOutput

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from lib.graph import PlotResponse

class ReportPlannedVsFundedVsExecutedStrategy(AbsReportStrategy):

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
        # configured dataframe for excel supporting data output
        planned_df, funded_df, exec_df  = ReportPlannedVsFundedVsExecutedStrategy.\
            _configureOutputDataFrame(year_labels, dataframes)
        # the assessment types are categorical keys
        ordered_assessments_available: list = ApprovedAssessments.\
            getOrderedUniqueAssessments((planned_df["Test_Type"], 
            funded_df["Test_Type"], exec_df["Type"]))
        colors: tuple = GraphColors.getColors(
            len(ordered_assessments_available))
        
        # dataframe for planned graph with pivot table
        #   observed False confirms okay with categorical data that does not 
        #   exist on the Categorized test type column
        planned_count_df = pd.pivot_table(planned_df, index="Test_Type", 
            columns="Reporting_Year", aggfunc="size", fill_value=0, 
            observed=False)
        # ensure proper order for assessment types in rows
        planned_count_df = planned_count_df.reindex(
            index=ordered_assessments_available, fill_value=0)
        # convert index into a column
        planned_count_df = planned_count_df.reset_index(drop=False) 
        planned_count_df.columns.name = None # remove label from column

        # dataframe for funded graph with pivot table
        #   observed False confirms okay with categorical data that does not 
        #   exist on the Categorized test type column
        funded_count_df = pd.pivot_table(funded_df, index="Test_Type", 
            columns="Reporting_Year", aggfunc="size", fill_value=0, 
            observed=False)
        # ensure proper order for assessment types in rows
        funded_count_df = funded_count_df.reindex(
            index=ordered_assessments_available, fill_value=0)
        # convert index into a column
        funded_count_df = funded_count_df.reset_index(drop=False) 
        funded_count_df.columns.name = None # remove label from column

        # dataframe for executed graph with pivot table
        #   observed False confirms okay with categorical data that does 
        #   not exist on the Categorized test type column
        exec_count_df = pd.pivot_table(exec_df, index="Type", columns="Year", 
            aggfunc="size", fill_value=0, observed=False)
        # ensure proper order for assessment types in rows
        exec_count_df = exec_count_df.reindex(
            index=ordered_assessments_available, fill_value=0)
        # convert index into a column
        exec_count_df = exec_count_df.reset_index(drop=False)
        exec_count_df.columns.name = None # remove label from column

        # setup figure
        new_plt: PlotResponse = fh.newPlot(planned_count_df) #figure, axes, and x_list
        # info needed for labeling the figure
        #   bar_width, column_sums, and column_indexes
        planned_bar_info = fh.addXYPlot(new_plt.axes, planned_count_df, colors, 
            sub_column_index=0, sub_column_count=3, space=True) 
        funded_bar_info = fh.addXYPlot(new_plt.axes, funded_count_df, colors, 
            sub_column_index=1, sub_column_count=3, space=True) 
        exec_bar_info = fh.addXYPlot(new_plt.axes, exec_count_df, colors, 
            sub_column_index=2, sub_column_count=3, space=True)
        # add labels to bars
        fh.autoLabel(new_plt.axes, planned_bar_info, precision=\
            FloatPrecisionFormat.ZERO, font=FigureFontProperties.SMALL)
        fh.autoLabel(new_plt.axes, funded_bar_info, precision=\
            FloatPrecisionFormat.ZERO, font=FigureFontProperties.SMALL)
        fh.autoLabel(new_plt.axes, exec_bar_info, precision=\
            FloatPrecisionFormat.ZERO, font=FigureFontProperties.SMALL)

        # format rest of figure
        new_plt.axes.set_ylabel("# Reports")
        new_plt.axes.set_ylim(ymin=0, ymax=int(new_plt.axes.get_ylim()[1]*.05
            +new_plt.axes.get_ylim()[1]))
        plt.xticks(np.arange(len(exec_count_df.columns)-1), 
            list(exec_count_df.iloc[:, 1:].columns), 
            fontsize=FigureFontProperties.XSMALL.value)
        plt.title(title)
        fh.addNoRepeatLegend(plt)
        plt.tight_layout(rect=[0,0,1,.97])

        return StrategyOutput({"Planned Assessments": planned_count_df, 
            "Funded Assessments": funded_count_df, 
            "Executed Assessments":exec_count_df}, new_plt.figure)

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

        # only those projects who are reporting in one of the selected years
        planned_df = planned_df[planned_df["Reporting_Year"].\
            isin(year_labels)]
        # ensure custom order followed for years
        planned_df["Reporting_Year"] = pd.Categorical(planned_df["Reporting_Year"]
            , categories=year_labels, ordered=True)
        # apply the sort and respect custom order
        planned_df = planned_df.sort_values(by=["Reporting_Year", "Test_Type"])

        # boolean mask return only those projects that were funded
        funded_df = planned_df[planned_df["Funded"]]
        funded_df  = funded_df.drop(columns="Funded")

        # only executed reports within selected years
        exec_df = exec_df[exec_df["Year"].isin(year_labels)]
        # ensure custom order followed for years
        exec_df["Year"] = pd.Categorical(exec_df["Year"], categories=year_labels
            , ordered=True)
        # apply the sort and respect custom order
        exec_df = exec_df.sort_values(by=["Year", "Type"])
 
        return (planned_df, funded_df, exec_df)