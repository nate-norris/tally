from __future__ import annotations

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from report_strategy.abstract_report import AbsReportStrategy
from lib.graph import FigureHelper as fh
from lib.graph import GraphColors
from .dodic import Dodic

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from report_strategy._outputs import StrategyOutput

class NumDodicsEvaluatedRepeatedStrategy(AbsReportStrategy, Dodic):
    ###########################################################################
    # count the number of dodics evaluated and repeated within a given FY     #
    # evaluation of a dodic is currently anything that has been reclassed,    #
    #       given an Ro/SLP or is covered in any other way                    #
    # currently will count dodics that repeat multiple times                  #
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
        colors = GraphColors.getColors(2)
        
        # set length of new and repeated dodics by FY
        dodics_eval = dict()
        dodics_repeat = dict()
        output_data = {'FY':list(), 'DODICs_Evaluated':list(), 'Evaluated_Count':list(), \
            'DODICs_Repeated':list(), 'Repeated_Count':list(), 'Total_Count':list()}

        dfSplit = mm.getSplitFYMain(x_list) #key is FY, value is dataframe of main
        for year, df in dfSplit.items():
            dodics_eval[year] = list()
            dodics_repeat[year] = list()
            for _, v in df.iterrows():
                project = v['ID_report']
                L_dodics_main = [x.strip() for x in v['DODIC(s)'].split(',')] #dodics in main for project
                L_dodics_indv =  list(mm.indv[mm.indv['ID_indv'] == project]['DODIC'].values) #dodics in indv for project
                L_dodics_rcl = list(mm.reclass[mm.reclass['ID_rcl'] == project]['DODIC_rcl'].values) #dodics in reclass for project
                unique_project = set(L_dodics_main + L_dodics_indv + L_dodics_rcl) #combine unique dodics

                new = [x for x in unique_project if x not in dodics_eval[year]]
                # repeated = [x for x in unique_project if (x in dodicsEval[year]) and (x not in dodicsRepeat[year])] #does not count multiple repeats
                repeated = [x for x in unique_project if (x in dodics_eval[year])] #counts multiple repeats
                #each dodic evaluated by FY
                dodics_eval[year] += new
                dodics_repeat[year] += repeated

            dodics_eval[year].sort()
            dodics_repeat[year].sort()

            output_data['FY'].append(year)
            output_data['DODICs_Evaluated'].append(dodics_eval[year])
            output_data['Evaluated_Count'].append(len(dodics_eval[year]))
            output_data['DODICs_Repeated'].append(dodics_repeat[year])
            output_data['Repeated_Count'].append(len(dodics_repeat[year]))
            output_data['Total_Count'].append(len(dodics_eval[year])+len(dodics_repeat[year]))

        evaluatedNum = tuple([len(x) for x in dodics_eval.values()])
        repeatedNum = tuple([len(x) for x in dodics_repeat.values()])
        
        fig, ax = plt.subplots()
        x = np.arange(len(x_list))  # the label locations
        plt.xticks(x, x_list) 
        width = 0.35
        rects1 = ax.bar(x - width/2, evaluatedNum, width, label='Evaluated', color=colors[0])
        rects2 = ax.bar(x + width/2, repeatedNum, width, label='Repeated', color=colors[1])

        ax.set_ylabel(Dodic.Y_LABEL)
        plt.title(header[1])

        ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
        ax.legend()

        fh.autoLabel(rects1, ax, format_val=Dodic.FORMAT_INDV, precision=Dodic.PRECISION_0)
        fh.autoLabel(rects2, ax, format_val=Dodic.FORMAT_INDV, precision=Dodic.PRECISION_0)

        output_df = pd.DataFrame(output_data, columns=output_data.keys())
        output_df = output_df.sort_values(by='FY')
        return (fig, header, {'':output_df})