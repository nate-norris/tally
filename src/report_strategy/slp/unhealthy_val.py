"""
Created on 21 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause

SLP revoke decision applied to assets.
Displays value of assets affected by the decision.
"""
from __future__ import annotations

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

class SLPIdentifiedUnhealthyStrategy(AbsReportStrategy, SLP):
	''' generate SLP returned value for procurement deferment: establish and extend '''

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
		
		category_keys = ['Revoke']
		colors = GraphColors.getColors(len(category_keys))
		slp_types = fh.getXInitial(category_keys, x_list, initial=0)

		slp = SLP()
		slp.delTotalAssets()
		for _, v in mm.indv.iterrows():
			year = v['FY2_indv']
			evaluation = v['SLP_Evaluation'] #can be nan, checked below for value
			if evaluation not in category_keys or year not in x_list:
				continue #exit if not looking at establish, extend, or included FYs

			if not pd.isnull(evaluation) and not pd.isnull(v['Cost_indv']):
				value = v['Serviceable_Assets'] * v['Cost_indv']
				slp_types[evaluation][year] += value
				slp_types['totals'][year] += value

				slp.appendData(year, evaluation, v['DODIC'], v['Cost_indv'], \
					value, serviceable=v['Serviceable_Assets'])

		fig, ax = plt.subplots()
		ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
		rect1 = fh.addXYPlot(ax, slp_types, x_list, colors, ind_x)

		fh.autoLabel(rect1, ax, format_val=SLP.FORMAT, totals=slp_types['totals'], precision=SLP.PRECISION)#assign height labels to top rectangles

		plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
		plt.tight_layout(rect=[0.05,0,1,.97])
		plt.title(header[1])
		plt.xticks(ind_x, x_list)
		ax.set_ylabel(SLP.Y_TITLE)
		ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
		ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatMillions))

		output_df = pd.DataFrame(slp.data, columns=slp.data.keys())
		output_df = output_df.sort_values(by=['FY', 'SLP_Evaluation', 'DODIC'])

		return (fig, header, {'': output_df})