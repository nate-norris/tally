"""
Abstract strategy class for inheriting classes to implement the generation of
reports.

Created on 7 Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from abc import ABC, abstractmethod

from lib.graph import applyMatplotlibStyles

class AbsReportStrategy(ABC):
    #################################################################
    # abstract report implementing generate method                  #
    # updates matplotlib styling for all reports                    #                
    #       inheriting this class                                   #
    #################################################################
    def __init__(self):
        applyMatplotlibStyles() # apply styling to matplotlib
 
    @abstractmethod
    def generate(self, id_, mm, mp, header, x_list):
        ''' abstract method to generate report
        Param:
            id_ - (int) id of report
            mm - file_access.MetricsMaster
            mp - file_access.MetricsPresets
            header = (list) containing report id, title and descrption
            x_ list = (list) containing FYXX
        Returns: 
            (tuple) of length 3 containing...
                matplotlib.figure.Figure or None
                list for report heading [id, title, description]
                pandas.core.frame.DataFrame
        '''
        pass