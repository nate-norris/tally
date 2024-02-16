"""
Access point for logic related to fiscal year (FY) and calendar year (CY)
	calculations.
Reports are organized by FY/CY and this class provides selection options
	of FY/CY labels.

Created on 13 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from enum import IntEnum
from datetime import datetime
from functools import wraps

class FYCYLabels(IntEnum):

	START_YEAR: int = 2014 # current report start
	# the year that both fiscal year and calendar year reports were combined
	#	everything after this year is calculated as CY
	#	everything before this year is calculated as FY
	COMBINED: int = 2023 # year that fiscal year and cy were combined then
	CURRENT_YEAR: int = datetime.today().year # dynamic current year

	def shortlabel(func: function) -> list:
		""" WRAPPER function
		returns shortened FY/CY label
		ex: FY2014 -> FY14

		:param func: function to wrap as decorator
		:type func: function
		:return: same list with shortened labels
		:rtype: list
		"""
		@wraps(func)
		def removeFullYear(*args, **kwargs):
			return [x.replace(x[-4:-2],'', 1) for x in func(*args, **kwargs)]
		return removeFullYear
	
	@classmethod
	@shortlabel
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
	
	@classmethod
	@shortlabel
	def upToCurrentYearLabels(cls) -> list:
		"""get labels up to current year

		:return: labels from start point year up to but not including
		the current year
		:rtype: list
		"""
		return [x for x in cls.labelList() if int(x[-4:]) < cls.CURRENT_YEAR]
	
	@classmethod
	def currentYearLabel(cls) -> str:
		""" get short label for current year string

		:return: FY/CY + shorthand year
		:rtype: str
		"""
		label = [x for x in cls.labelList.__wrapped__(cls) 
		  if int(x[-4:])==cls.CURRENT_YEAR][0]
		return label.replace(label[-4:-2], '', 1)