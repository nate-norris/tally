class Graph(object): #TODO rename to ReportContext or Context, add proper docstrings
    #################################################################
    # context for reporting strategy                                #
    # calls generate on the currently assigned strategy             #
    #################################################################
    def __init__(self, strategy):
        ''' set strategy that will be used for this graph context
        Param:
            strategy - varying report_strategy classes
        '''
        self._strategy = strategy

    def generate(self, report_id, metrics_master, report_presets, header, x_list):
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
        '''
        return self._strategy.generate(report_id, metrics_master, \
            report_presets, header, x_list)