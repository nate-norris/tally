from __future__ import annotations

from report_strategy.abstract_report import AbsReportStrategy
from .dodic import Dodic
from .percentage import DodicsPercentageStrategy

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    import pandas as pd
    from report_strategy._outputs import StrategyOutput

class DodicsPercentageWithAdditionalStrategy(AbsReportStrategy, Dodic):
    ###########################################################################
    # Uses DodicsPercentageStrategy to calculate dodic coverage with          #
    #   'additional' unplanned dodics. See class for details.                 #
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
    # def generate(self, id_, mm, mp, header, x_list):
        return DodicsPercentageStrategy().generate\
            (year_labels, dataframes)
        # return DodicsPercentageStrategy().generate\
        #     (id_, mm, mp, header, x_list, with_additional=True)