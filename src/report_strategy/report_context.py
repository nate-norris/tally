"""
Maintains reference to the strategy in order to call the generate report method.

Created on 7 Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .abstract_report import AbsReportStrategy
    import pandas as pd
    from ._outputs import StrategyOutput
class ReportContext:
    
    def __init__(self, strategy: AbsReportStrategy):
        """ Set the strategy that will be used within this context

        :param strategy: Current strategy to generate reports on.
        :type strategy: AbsReportStrategy
        """
        # assign instantiated strategy and apply styling
        self._strategy = strategy() 

    def render(self, year_labels: tuple[str], dataframes: tuple[pd.DataFrame], 
        title: str) -> StrategyOutput:
        """ Call generate on current strategy.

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
        return self._strategy.generate(year_labels, dataframes, title)