from report_strategy._abstract_report import AbsReportStrategy
from .dodic import Dodic
from .percentage import DodicsPercentageStrategy

class DodicsPercentageWithAdditionalStrategy(AbsReportStrategy, Dodic):
    ###########################################################################
    # Uses DodicsPercentageStrategy to calculate dodic coverage with          #
    #   'additional' unplanned dodics. See class for details.                 #
    ###########################################################################

    def generate(self, id_, mm, mp, header, x_list):
        return DodicsPercentageStrategy().generate\
            (id_, mm, mp, header, x_list, with_additional=True)