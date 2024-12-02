"""
Enum containing details on each report and the strategy method it will
implement. All members contain attributes id, strategy, title, and description
by passing through __init__.

Created on 7 Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from typing import Optional
from enum import Enum

import report_strategy.cost as cost
import report_strategy.reclass as reclass
import report_strategy.slp as slp
import report_strategy.report as report
import report_strategy.dodics as dodics
from report_strategy.abstract_report import AbsReportStrategy

class Report(Enum):

    # cost analysis of dodics
    COST = (
        0,
        cost.CostComparisonStrategy,
        True,
        "Cost Comparison",
        ("View if for all DODICs evaluated if the current listed price is off "
         "by 10 percent"))

    # reclassification metrics
    RECLASS_ALL = (
        1,
        reclass.ReclassAllStrategy,
        True,
        "Reclass Decisions Affecting Serviceable Assets",
        ("All reclassifications (serviceable, unserviceable, inspection and "
        "maintenance) and the value of serviceable assets that have been "
        "affected by the decision. The value is calculated as serviceable "
        "assets * cost of each asset at the time of reclassification. "
        "Previous condition code is not taken into account. "
        "Reclassifications affecting zero assets are not tracked. "
        "serviceable: (A,B,C,D,N), unserviceable: (H,P,V), inspection: "
        "(J,L), maintenance: (M,E,F,G)"))
    RECLASS_SERVICE = (
        2,
        reclass.ReclassServiceableStrategy(),
        False,
        "Serviceable Reclass Affecting Serviceable Assets",
        ("Serviceable reclassifications and the value of serviceable assets "
         "that have been affected by the decision. The value is calculated as"
         " serviceable assets * cost of each asset at the time of "
         "reclassification. Previous condition code is not taken into account. "
         "Reclassifications affecting zero assets are not tracked. serviceable:"
         " (A,B,C,D,N)"))
    RECLASS_MAINT = (
        3,
        reclass.ReclassMaintenanceStrategy(),
        False,
        "Maintenance Reclass Affecting Serviceable Assets",
        ("Maintenance reclassifications and the value of serviceable assets "
        "that have been affected by the decision. The value is calculated as "
        "serviceable assets * cost of each asset at the time of "
        "reclassification. Previous condition code is not taken into account. "
        "Reclassifications affecting zero assets are not tracked. "
        "maintenance: (M,E,F,G)"))
    RECLASS_SERVICE_MAINT = (
        4,
        reclass.ReclassServiceableMaintenanceStrategy(),
        False,
        ("Reclass Decisions (Serviceable, Maintenance) Affecting Serviceable"
        " Assets"),
        ("Serviceable and maintenance reclassifications "
        "and the value of serviceable assets that have been affected by the "
        "decision. The value is calculated as serviceable assets * cost of each"
        " asset at the time of reclassification. Previous condition code is not"
        " taken into account. Reclassifications affecting zero assets are not"
        " tracked. serviceable: (A,B,C,D,N), maintenance: (M,E,F,G)"))

    # report metrics
    REPORT_NUM = (
         5,
        report.ReportNumberStrategy(),
        False,
        "Assessments Funded vs. Executed",
        ("Total reports completed in FY against planned and funded reports for"
        " that FY. Reports are considered planned if included in the last 3/5 "
        "year plan. Test type is not taken into account only the total "
        "number planned."))
    REPORT_TYPES = (
        6,
        report.ReportTypesStrategy(),
        False,
        "Assessments Funded vs. Executed By Type",
        ("Total reports completed in FY against planned and funded reports "
        "for that FY. Reports are considered planned if included in the last " 
        "3/5 year plan. If a type is not labeled as the accepted test types " 
        "it will be seen as an Ro/SLP Report."))
    REPORT_PLAN_FUND_EXEC = (
        7,
        report.ReportPlannedVsFundedVsExecutedStrategy(),
        True,
        "Assessments Planned vs. Funded vs. Executed",
        ("Planned reports vs funded reports vs executed reports for an FY."
        "Reports are considered planned if included in the last 3/5 year plan "
        "and funded if marked as funded. If a type is not labeled as the "
        "accepted test types it will be seen as an Ro/SLP Report."))

    #SLP metrics
    SLP_DECISIONS = (
        8,
        slp.SLPDecisionStrategy(),
        True,
        "SLP Decisions Percentage",
        ("A pie chart of all past SLP decisions. Select the range you want to "
        "include in what fiscal years are accounted for. Range of years will "
        "be shown in the report. SLP Decisions that have no count in the "
        "selected range are not included. NA reports (no SLP decision) "
        "will be included in supporting data but not in the chart."))
    SLP_SERVICE = (
        9,
        slp.SLPAllServiceableValueStrategy(),
        False,
        "Value of Serviceable Assets Affected By SLP Decisions",
        ("SLP: servieceable assets affected by every SLP decision by FY. "
        "Cost is calculated as assets * unit cost."))
    SLP_TOTAL = (
        10,
        slp.SLPAllTotalValueStrategy(),
        False,
        "Value of Total Assets Affected By SLP Decisions",
        ("SLP: total assets (serviceable and unserviceable) affected by every "
        "SLP decision by FY. Cost is calculated as assets * unit cost."))
    SLP_SERVICE_TOTAL = (
        11,
        slp.SLPAllServiceableVsTotalValueStrategy(),
        True,
        "Value of Serviceable Vs. Total Assets Affected By SLP Decisions",
        ("SLP: servieceable vs total assets for every SLP decision by FY. "
        "Cost is calculated as assets * unit cost."))
    SLP_PROC_ORIG = (
        12,
        slp.SLPProcurementDefermentOriginalStrategy(),
        False,
        "Procurement Deferment (original)",
        ("SLP: procurement deferement. Establish and extend SLP decisions for "
        "serviceable assets by FY. Cost is calculated as assets * unit cost."))
    SLP_PROC_YEAR = (
        13,
        slp.SLPProcurementDefermentYearExtensionStrategy(),
        False,
        "Procurement Deferment (by year)",
        ("SLP: procurement deferement. Establish and extend SLP decisions for "
        "serviceable assets by FY. Cost is calculated as (cost / prior SLP) * "
        "(new SLP - prior SLP) * serviceable assets. This equates to cost of "
        "assets per year * years extended * assets affected. If no prior SLP "
        "an assumption based off history of a 20 percent average SLP increase "
        "will be applied for a faked prior SLP"))
    SLP_PROC_ASSETS = (
        14,
        slp.SLPProcurementDefermentOffAssetsStrategy(),
        True,
        "Procurement Deferment (by assets)",
        ("SLP: procurement deferement. Establish and extend SLP decisions for "
        "serviceable assets by FY. Cost calculated is dependent on the "
        "serviceable lots age for each DODIC."))
    #TODO move this strategy... doesnt make sense to have in slp package
    #   fix this description
    SLP_UNHEALTHY = (
        15,
        slp.SLPIdentifiedUnhealthyStrategy(),
        True,
        ("Unhealthy Assets Identified: Value of Unhealthy Serviceable "
        "Assets Revoked"),
        ("SLP: revoked serviceable asset values by FY"))
    
    # DODIC metrics
    DODIC_EVAL_REPEAT = (
        16,
        dodics.NumDodicsEvaluatedRepeatedStrategy(),
        True,
        "DODICs Evaluated and Repeated",
        ("Unique and repeated dodics that were evaluated by FY. DODICs that "
        "repeat multiple times within a given FY will be counted as well."))
    DODIC_EVAL_PLANNED = (
        17,
        dodics.DodicsEvaluatedVsPlannedStrategy(),
        False,
        "DODICSs Planned Vs. Evaluated",
        ("A view on DODIC coverage. this counts dodics evaluated (planned and "
        "unplanned). The executed DODICs are compare to planned dodics by FY. "
        "DODICs are considered planned based off 3/5 year plan and if they was "
        "funding available. Also shows projected planned dodics after current "
        "FY."))
    DODIC_COVERAGE_5YR = (
        18,
        dodics.DodicsPercentageStrategy(),
        False,
        "DODIC Coverage (5 year plans)",
        ("Coverage: percentage of dodics covered out of planned for each FY. "
        "Shows dodics covered that were previously planned and later covered. "
        "Percentages are based off unique dodics within selected time frame "
        "and are drawn from the 5 year plans. 100% is the individual count of "
        "all unique DODICs in the selected time frame. Our execution would "
        "hit 100% if we hit all unique DODICs at least once in the time "
        "frame. Dodics that were covered and not planned are not included in "
        "this graph."))
    DODIC_COVERAGE_ADD_5YR = (
        19,
        dodics.DodicsPercentageWithAdditionalStrategy(),
        True,
        "DODIC Coverage (5 year plans) with Additional",
        ("Coverage: Includes additional dodics that were not in planned "
        "dodics. 'Additional' is DODICS that were NEVER planned in the "
        "selected time frame and executed."))
    DODIC_COVERAGE_0T = (
        20,
        dodics.DodicsPercentageRequiredStrategy(),
        False,
        "DODIC Coverage (0T requirements)",
        ("Coverage: percentage of dodics covered out of required by 0T. Shows "
        "unique dodics covered by FY as they are executed against what is "
        "currently required by 0T. Our execution would hit 100% if we hit all "
        "unique DODICs at least once out of the DODICs required. Dodics that "
        "were covered and not required are not included in this graph."))

    def __init__(self, report_num: int, strategy: AbsReportStrategy, 
            default_include: bool, title: str, description: str):
        """ Tie added enum members to allow for named attribute access.
        Ex: DODIC_COVERAGE_0T.strategy

        :param report_num: id of the member
        :type report_num: int
        :param strategy: strategy of the member
        :type strategy: AbsReportStrategy
        :param default_include: included by default in Report selections if 
            True, False otherwise.
        :type default_include: bool
        :param title: title of the member
        :type title: str
        :param description: description of the member
        :type description: str
        """
        self.report_num = report_num
        self.strategy = strategy
        self.default_include = default_include
        self.title = title
        self.description = description

    @staticmethod
    def getReportByID(num: int) -> Optional[Report]:
        """ The Report member that aligns to the provided id.

        :param num: num (report_num) of the member
        :type num: int
        :return: The Report enum member if available
        :rtype: Report member or None
        """
        return next((e for e in Report if e.report_num == num), None)

    @staticmethod
    def getReportsByIDs(ids: list[int]) -> list[Report]:
        """Returns a list of Report enum members based on the provided list of
        ids. Non matching ids will be ommited from results.

        :param ids: ids to search for
        :type ids: list[int]
        :return: Report enum members
        :rtype: list[Report]
        """
        return [e for e in Report if e.report_num in ids]

    @staticmethod
    def allReports() -> list[Report]:
        """Return all enum members

        :return: list of Report members
        :rtype: list[Report]
        """
        return [m for m in Report]