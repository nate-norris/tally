"""
Created on 21 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause

SLP Decision pie chart.
"""
from __future__ import annotations

import pandas as pd
import matplotlib.pyplot as plt

from report_strategy.abstract_report import AbsReportStrategy
from lib.graph import FigureHelper as fh
from lib.graph import GraphColors

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from report_strategy._outputs import StrategyOutput

class SLPDecisionStrategy(AbsReportStrategy):
	###########################################################################
	# SLP decisions pie chart                                                 #
	# Decisions include establish, extend, reduce, retain, revoke,            #
	#       and inconclusive                                                  #
	# Decisions without a value are removed from the chart                    #
	###########################################################################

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
		return

		# FY, SLP Decision, Report ID, 
		output = {'FY':list(), 'SLP_Evaluation':list(), 'Report_ID':list()}
		# slp_dict = {'Establish': 0, 'Extend': 0, 'Retain': 0, 'Reduce': 0, 'Revoke': 0, 'Inconclusive': 0, 'N/A': 0}
		slp_dict = {'Establish': 0, 'Extend': 0, 'Retain': 0, 'Reduce': 0, 'Revoke': 0, 'Inconclusive': 0}
		slp_explode = {'Establish': 0.1, 'Extend': 0.1, 'Retain': 0, 'Reduce': 0, 'Revoke': 0, 'Inconclusive': 0}
		colors = GraphColors.getColors(len(slp_dict.keys()))
		for fy in x_list:
			df = mm.indv[mm.indv['FY2_indv'] == fy] #dataframe at fiscal year

			
			#output data for reference
			#TODO modify if wanting to see reports not using SLP
			for _, v in df.iterrows():
				if not pd.isnull(v['SLP_Evaluation']): #not empty evaluation
					evaluation = v['SLP_Evaluation']
				else:
					evaluation = 'N/A'

				output['FY'].append(fy)
				output['SLP_Evaluation'].append(evaluation)
				output['Report_ID'].append(v['ID_indv'])

			#pie chart data
			slp = df['SLP_Evaluation'].value_counts(dropna=False) #slp decisions breakdown at FY
			for i, v in slp.items(): #sum up slp decisions
				if not isinstance(i, float): #not NA
					slp_dict[i] += int(v)

		#find empty categories and remove them
		del_keys = list()
		for k in slp_dict.keys():
			if slp_dict[k] == 0:
				del_keys.append(k)
		for index in del_keys:
			del slp_dict[index] #remove category data
			del slp_explode[index] #remove explosion in pie index

		labels = list(slp_dict.keys())
		sizes = list(slp_dict.values())
		explode = list(slp_explode.values()) #explode specific pie slices
		fig, ax = plt.subplots()
		ax.pie(sizes, explode=explode, labels=labels, autopct='%1.1f%%', colors=colors, shadow=True, startangle=90)
		ax.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.

		#set title
		title = header[1]
		fy1, fy2 = x_list[0], x_list[len(x_list)-1]
		if  fy1 == fy2: 
			title += ': '+fy1 #single fy
		else:
			title += ': '+fy1+' - '+fy2 #range added to title
		ax.set_title(title)

		output_df = pd.DataFrame(output, columns=output.keys())
		output_df = output_df.sort_values(by=['FY', 'SLP_Evaluation'])

		return (fig, header,  {'':output_df})