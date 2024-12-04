"""
Created on 21 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause

SLP decisions applied to serviceable assets.
Displays value of assets affected by the decisions.
"""
from __future__ import annotations
from collections import OrderedDict

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

from report_strategy.abstract_report import AbsReportStrategy
from lib.graph import FigureHelper as fh
from lib.graph import GraphColors
from ._slp import SLP

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from report_strategy._outputs import StrategyOutput

class SLPAllServiceableVsTotalValueStrategy(AbsReportStrategy, SLP):
	###########################################################################
	# SLP decisions (establish, extend, retain, reduce, revoke, inconclusive) #
	#       and the value of serviceable vs total assets affected by          #
	#       those decisions                                                   #
	# The value is calculated as the assets * the unit cost, this is          #
	#       different from procurement deferment                              #
	# No table breakdown is included                                          #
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

		category_keys = ['Establish', 'Extend', 'Retain', 'Reduce', 'Revoke', 'Inconclusive']
		colors = GraphColors.getColors(len(category_keys))
		slp_serviceable_types = fh.getXInitial(category_keys, x_list, initial=0)
		slp_total_types = fh.getXInitial(category_keys, x_list, initial=0)

		slp = SLP()
		for _, v in mm.indv.iterrows():
			year = v['FY2_indv']
			if year not in x_list:
				continue
			evaluation = v['SLP_Evaluation'] #can be nan, checked below for value
			
			#add value of correct type to correct year
			if not pd.isnull(evaluation) and not pd.isnull(v['Cost_indv']):
				value1 = v['Serviceable_Assets'] * v['Cost_indv']
				value2 = v['Total_Assets'] * v['Cost_indv']
				slp_serviceable_types[evaluation][year] += value1
				slp_serviceable_types['totals'][year] += value1
				slp_total_types[evaluation][year] += value2
				slp_total_types['totals'][year] += value2

				slp.appendData(year, evaluation, v['DODIC'], v['Cost_indv'], \
					v['Cost_indv'], serviceable=v['Serviceable_Assets'], total=v['Total_Assets'])

		fig, ax = plt.subplots()
		ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
		width = 0.7
		rect1 = fh.addXYPlot(ax, slp_serviceable_types, x_list, colors, ind_x, width=width, \
			sub_column_index=0, sub_column_count=2, space=True)
		rect2 = fh.addXYPlot(ax, slp_total_types, x_list, colors, ind_x, width=width, \
			sub_column_index=1, sub_column_count=2, space=True)

		fh.autoLabel(rect1, ax, format_val=SLP.FORMAT, totals=slp_serviceable_types['totals'], \
			precision=SLP.PRECISION, font='x-small')#assign height labels to top rectangles
		fh.autoLabel(rect2, ax, format_val=SLP.FORMAT, totals=slp_total_types['totals'], \
			precision=SLP.PRECISION, font='x-small')#assign height labels to top rectangles
	   
		plt.subplots_adjust(bottom=0.3)
		plt.xticks(ind_x, x_list)
		ax.set_ylabel(SLP.Y_TITLE)
		ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
		ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatMillions))
		plt.title(header[1])
		#format legend no repeats
		handles, labels = plt.gca().get_legend_handles_labels()
		by_label = OrderedDict(zip(labels, handles))
		plt.legend(by_label.values(), by_label.keys(), bbox_to_anchor=(1.04,1), loc="upper left")
		plt.tight_layout(rect=[0,0,1,.97])

		output_df = pd.DataFrame(slp.data, columns=slp.data.keys())
		output_df = output_df.sort_values(by=['FY', 'SLP_Evaluation', 'DODIC'])

		return (fig, header, {'': output_df})