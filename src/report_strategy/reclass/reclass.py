"""
Created on 21 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause

Object with data and function specific to reclass reports.
Report strategies for reclass will inherit this common functionality.
"""

class Reclass(object):
    ###########################################################################
    # standard setup for Reclassification reports                             #
    ###########################################################################

    SERVICEABLE = 'A-Issuable','B-Issue w/ Qual', 'B-Restrict MC', 'B-Training', 'B-Restricted', 'C-Priority Issue', 'D-Test/Modif.', 'N-Emergency'
    UNSERVICEABLE = 'H-Condemned', 'P-Reclamation', 'V-Waste'
    INSPECTION = 'J-In Stock', 'L-Litigation'
    MAINTENANCE = 'M-In Work', 'E-Limited Restoration', 'F-Repairable', 'G-Incmplt'

    FORMAT = 'millions'
    PRECISION = '{:.1f}'
    Y_TITLE = 'Value Reclassed ($M)'

    def __init__(self):
        self._data = {'FY':list(), 'Reclass_Category':list(), 'DODIC':list(), 'Initial_CC':list(), 'Recommended_CC':list() ,\
             'Unit_Cost':list(), 'Serviceable_Assets_Evaluated':list(), 'Total_Cost':list()}

    def appendData(self, year, category, dodic, initial_cc, rec_cc, dodic_cost, assets, cost):
        self._data['FY'].append(year)
        self._data['Reclass_Category'].append(category)
        self._data['DODIC'].append(dodic)
        self._data['Initial_CC'].append(initial_cc)
        self._data['Recommended_CC'].append(rec_cc)
        self._data['Unit_Cost'].append(dodic_cost)
        self._data['Serviceable_Assets_Evaluated'].append(assets)
        self._data['Total_Cost'].append(cost)

    @property
    def data(self):
        return self._data