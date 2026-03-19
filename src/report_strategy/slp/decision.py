"""
Created on 21 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause

SLP Decision pie chart.
###########################################################################
	# SLP decisions pie chart                                                 #
	# Decisions include establish, extend, reduce, retain, revoke,            #
	#       and inconclusive                                                  #
	# Decisions without a value are removed from the chart                    #
	###########################################################################
"""
from __future__ import annotations

import pandas as pd
import matplotlib.pyplot as plt

from lib.graph import GraphColors
from report_strategy.abstract_report import AbsReportStrategy
from report_strategy._outputs import StrategyOutput
from metric_utils import EvaluationDecisions

class SLPDecisionStrategy(AbsReportStrategy):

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
		eval_df = SLPDecisionStrategy.\
			_configureOutputDataFrame(year_labels, dataframes)
		# colors for all rows (evaluation decisions)
		colors: tuple = GraphColors.getColors(eval_df.shape[0])
		# new title containing the years that the pie chart displays
		pie_title = SLPDecisionStrategy.getPieChartTitle(title, year_labels)
		# which row indexes are prioritized (will be shown in pie exploded)
		prioritized: list = EvaluationDecisions.\
			getPrioritizedEvaluationIndexes(eval_df["SLP_Evaluation"])
		
		labels = eval_df["SLP_Evaluation"].to_list()
		sizes = eval_df["Total"].to_list()
		explode = [0.1 if x else 0 for x in prioritized]
		# NOTE figure not created from figure helper since we are only
		#	creating a pie chart and not bar graph
		fig, ax = plt.subplots()
		# create the pie chart
		#	collect returned objects to fix label spacing
		wedges, texts, autotexts = ax.pie(sizes, explode=explode, labels=labels, 
			autopct='%1.1f%%', colors=colors, shadow=True, startangle=90, 
			pctdistance=0.8)
		# Equal aspect ratio ensures that pie is drawn as a circle
		ax.axis('equal')
		ax.set_title(pie_title)

		# Adjust value positions inside pi chart
		for i, autotext in enumerate(autotexts):
			x, y = autotext.get_position()
			autotext.set_position((x * 0.8, y * 0.4+i*0.07))

		return StrategyOutput({"SLP Decisions By Year": eval_df}, fig)
	
	@staticmethod
	def getPieChartTitle(title: str, year_labels: tuple[str]) -> str:
		"""_summary_

		:param title: _description_
		:type title: str
		:param year_labels: _description_
		:type year_labels: tuple[str]
		:return: _description_
		:rtype: str
		"""
		year_portion = year_labels[0]+" - "+year_labels[-1] if \
			len(year_labels) > 1 else year_labels[0]
		return title + ": " + year_portion
	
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
		eval_df: pd.DataFrame = dataframes[0].copy()

		# remove any non SLP decision rows
		eval_df = eval_df[eval_df["SLP_Evaluation"].notna()]
		# get evaluations that have occured in order
		sorted_unique_values: list = EvaluationDecisions.\
			getOrderedUniqueEvaluations((eval_df["SLP_Evaluation"],))
		# dataframe for planned graph with pivot table
		#   observed False confirms okay with categorical data that does not 
		#   exist on the Categorized test type column
		count_df = pd.pivot_table(eval_df, index="SLP_Evaluation", 
			columns="Year_indv", aggfunc="size", fill_value=0, 
			observed=True)

		# ensure proper order for evaluation types in rows
		count_df = count_df.reindex(
			index=sorted_unique_values, fill_value=0)
		# convert index into a column
		count_df = count_df.reset_index(drop=False)
		count_df.columns.name = None # remove label from column
		# sum up all years
		count_df["Total"] = count_df.iloc[:, 1:].sum(axis=1)
		
		#TODO sort off year?, may not be needed years are already Categorical
		return count_df