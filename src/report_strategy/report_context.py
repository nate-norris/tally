"""
Maintains reference to the strategy in order to call the generate report method.

Created on 7 Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations #TODO apply this to all imports that are only needed for type hinting. Also applies to classes such as -> ClassName.

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .abstract_report import AbsReportStrategy
    
class ReportContext:
    def __init__(self, strategy: AbsReportStrategy):
        """ Set the strategy that will be used within this context

        :param strategy: Current strategy to generate reports on.
        :type strategy: AbsReportStrategy
        """
        self._strategy = strategy
        self._strategy() # ensure styling applied

    def render(self, report_id: int, metrics_master, report_presets, header, x_list):
        ''' operation to call on set strategy 
        Param:
            report_id - (int) assigned id of report
            metrics_master - (file_access.MetricsMaster) access to all metric data
            reports_presets - (file_access.MetricsPresets) user defined settings
            header = (list) containing report id, title and descrption
            x_ list = (list) containing FYXX
        Returns: 
            (tuple) of length 3 containing...
                matplotlib.figure.Figure or None
                (list) for report heading [id, title, description]
                (list) pandas.core.frame.DataFrames
        TODO update this docstring
        '''
        return self._strategy.generate(report_id, metrics_master, \
            report_presets, header, x_list)