"""
Created on 21 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause

Cost avoidance calculated by the value of assets that would have required
	repurchase had the SLP extension not occured. For DODICs that had no
	previous SLP the current age is seen as the last year.
"""
from __future__ import annotations
from collections import OrderedDict

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.patches import Patch

from report_strategy.abstract_report import AbsReportStrategy
from lib.graph import FigureHelper as fh
from lib.graph import GraphColors
from ._slp import SLP

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from report_strategy._outputs import StrategyOutput

class SLPProcurementDefermentOffAssetsStrategy(AbsReportStrategy, SLP):
	#############################################################################
	# SLP decision (establish and extend) and the value of deferred             #
	#       procurement cost saved to PM Ammo by applying slp                   #
	#                                                                           #
	# The procurement value is calculated as follows...                         #
	#                                                                           #
	# YOU HAVE ASSETS WITH NO PREVIOUS SLP (Establish)							#
	# for assets whose age < slp:												#
	# 	saved = (unit_cost / age) * (slp - age) * specific_assets				#
	# for assets whose age >= slp:												#
	# 	no calculation # these assets will be lost								#
	#																			#
	#																			#
	# YOU HAVE ASSETS WITH PREVIOUS SLP (Extend)								#
	# for assets whose age is <= than previous slp:								#
	#	old slp used for cost per year 											#
	# 	saved = (unit_cost / old_slp) * (slp_new - slp_old) * specific_assets 	#
	# for assets whose age is > slp_old and <= slp_new: 						#
	# 	(assets would have dropped off had extend not occured)					#
	# 	saved = specific_assets * unit_cost										#
	# for assets whose age is > slp_new:										#
	# 	no calculation # these assets will be lost								#
	#																			#
	#############################################################################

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
		category_keys = ['Establish', 'Extend']
		colors = GraphColors.getColors(len(category_keys))
		slp_types = fh.getXInitial(category_keys, x_list, initial=0)

		# data display
		slp = SLP()
		
		# not viewing serviceable and total assets only specific calculated
		# NOTE: Tri wanted to see assets again
		#slp.delServiceableAssets()
		#slp.delTotalAssets()
		slp.data['SLP_old'] = list()
		slp.data['SLP_new'] = list()
   
		# add calculated value for cost here
		for _, v in mm.indv.iterrows():
			
			# determine correct row
			year = v['FY2_indv']
			evaluation = v['SLP_Evaluation'] #can be nan, checked below for value
			if evaluation not in category_keys or year not in x_list:
				continue #next row if not looking at establish, extend, or included FYs

			#add value of correct type to correct year
			calculated = v['SLP_Saved']
			if not pd.isnull(evaluation) and not pd.isnull(calculated):
				#ADDED 
				slp_types[evaluation][year] += calculated
				slp_types['totals'][year] += calculated

				slp.appendData(year, evaluation, v['DODIC'], v['Cost_indv'], \
				   calculated)
				slp.data['SLP_old'].append(v['SLP_Initial'])
				slp.data['SLP_new'].append(v['SLP'])
				slp.data['Total_Assets_Evaluated'].append(v['Total_Assets'])
				slp.data['Serviceable_Assets_Evaluated'].append(v['Serviceable_Assets'])

		
		fig, ax = plt.subplots()
		ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
		rect1 = fh.addXYPlot(ax, slp_types, x_list, colors, ind_x)

		fh.autoLabel(rect1, ax, format_val=SLP.FORMAT, totals=slp_types['totals'], precision=SLP.PRECISION)#assign height labels to top rectangles
		fh.addTable(slp_types, category_keys, x_list, colors, SLP.FORMAT, precision=SLP.PRECISION) #table creation


		# display funding by FY
		funding_y_lim = ax.get_ylim()[1] + ax.get_ylim()[1] * .1 #placement of funding
		funding_by_fy_dict = mp.getFundingByFy(x_list) #fy:funding dollars
		# annotate labels
		for i, v in enumerate(funding_by_fy_dict.items()):
			plt.annotate(fh.formatMillionsShortened(v[1]), (i, funding_y_lim), \
				textcoords='offset points', xytext=(0,0), ha='center', \
				backgroundcolor='white', bbox={'facecolor':'white', \
				'edgecolor':'black', 'boxstyle':'round'})

		# add funding to legend
		handles, labels = plt.gca().get_legend_handles_labels()
		funding_box = Patch(facecolor='white', edgecolor='black')
		handles.append(funding_box)
		labels.append('Funding')
		by_label = OrderedDict(zip(labels, handles))
		plt.legend(by_label.values(), by_label.keys(), bbox_to_anchor=(1.04,1), loc="upper left")


		plt.tight_layout(rect=[0.05,0,1,.97])
		plt.subplots_adjust(bottom=0.3)
		plt.title(header[1])
		plt.xticks(ind_x, x_list)
		ax.set_ylabel(SLP.Y_TITLE)
		ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.17+ax.get_ylim()[1]))
		ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatMillions))

		output_df = pd.DataFrame(slp.data, columns=slp.data.keys())
		output_df = output_df.sort_values(by=['FY', 'SLP_Evaluation', 'DODIC'])

		return (fig, header, {'': output_df})