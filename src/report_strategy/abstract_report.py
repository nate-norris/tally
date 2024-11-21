from abc import ABCMeta, abstractmethod

import matplotlib.pyplot as plt

class AbsReportStrategy(object):
    #################################################################
    # abstract report implementing generate method                  #
    # updates matplotlib styling for all reports                    #                
    #       inheriting this class                                   #
    #################################################################
    __metaclass__ = ABCMeta
    plt.rcParams.update(plt.rcParamsDefault) #update styling
    plt.style.use('seaborn-v0_8-darkgrid')
 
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