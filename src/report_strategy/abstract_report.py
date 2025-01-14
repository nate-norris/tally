"""
Abstract strategy class for inheriting classes to implement the generation of
reports.

Created on 7 Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from abc import ABC, abstractmethod

from lib.graph import applyMatplotlibStyles

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    import pandas as pd
    from ._outputs import StrategyOutput

class AbsReportStrategy(ABC):

    def __init__(self):
        applyMatplotlibStyles() # apply styling to matplotlib

    @abstractmethod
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
        pass
    
    @staticmethod
    @abstractmethod
    def _configureOutputDataFrame(year_labels: tuple[str], dataframes: tuple[pd.DataFrame]) \
        -> pd.DataFrame|tuple[pd.DataFrame]:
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
        pass