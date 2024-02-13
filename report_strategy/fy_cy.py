"""
Access point for logic related to fiscal year (FY) and calendar year (CY)
	calculations.
Reports are organized by FY/CY and this class provides selection options
	of FY/CY.

Created on 13 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from enum import IntEnum
from datetime import datetime

class FYCY(IntEnum):
	START_YEAR: int = 2014 # current report start
	# the year that both fiscal year and calendar year reports were combined
	#	everything after this year is calculated as CY
	#	everything before this year is calculated as FY
	COMBINED: int = 2023 # year that fiscal year and cy were combined then
	CURRENT_YEAR: int = datetime.today().year # dynamic current year
	
	@classmethod
	def labelList(cls) -> list:
		""" get fy and cy label list

		:return: labels of FY and CY from start point to current year
		:rtype: list
		"""
		l = list()
		for i in range(cls.START_YEAR, cls.CURRENT_YEAR+1):
			if i < cls.COMBINED:
				l.append('FY'+str(i))
			elif i > cls.COMBINED:
				l.append('CY'+str(i))
			else:
				l.append('FY/CY'+str(i))
		return l