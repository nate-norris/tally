"""
Access point for logic related to fiscal year (FY) and calendar year (CY)
	calculations.
Reports are organized by FY/CY and this class provides selection options
	of FY/CY labels. Labels are provided using shorthand date and not full
	date notation.

Created on 13 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from enum import IntEnum
from datetime import datetime
from functools import wraps, lru_cache

class YearLabels(IntEnum):

	# current report start
	#	not pulled from master since on program start would have to select
	#	each time.
	START_YEAR: int = 2014
	# the year that both fiscal year and calendar year reports were combined
	#	everything after this year is calculated as CY
	#	everything before this year is calculated as FY
	COMBINED: int = 2023 # year that fiscal year and cy were combined then
	CURRENT_YEAR: int = datetime.today().year # dynamic current year
	FIVE_YEAR_ADD: int = 4

	def shortlabel(func: function) -> list:
		""" WRAPPER FUNCTION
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
	@lru_cache(maxsize=1)
	@shortlabel	
	def allLabels(cls) -> tuple:
		""" get fy and cy label list from start up to 
		current year + 4 years (for 5 year plans and early completions)

		:return: labels of FY and CYs
		:rtype: tuple
		"""
		l = list()
		for i in range(cls.START_YEAR, cls.CURRENT_YEAR+1+cls.FIVE_YEAR_ADD):
			if i < cls.COMBINED:
				l.append('FY'+str(i))
			elif i > cls.COMBINED:
				l.append('CY'+str(i))
			else:
				l.append('FY/CY'+str(i))
		return tuple(l)
	
	@classmethod
	@lru_cache(maxsize=1)
	@shortlabel
	def standardLabels(cls) -> list:
		""" get fy and cy label list

		:return: labels of FY and CY from start point to current year
		:rtype: list
		"""
		return [x for x in cls.allLabels.__wrapped__(cls) if 
		  int(x[-4:]) <= cls.CURRENT_YEAR]

	@classmethod
	@lru_cache(maxsize=1)
	def upToCurrentYearLabels(cls) -> list:
		"""get labels up to current year

		:return: labels from start point year up to but not including
		the current year
		:rtype: list
		"""
		return cls.standardLabels()[:-1]
	
	@classmethod
	@lru_cache(maxsize=1)
	def currentYearLabel(cls) -> str:
		""" get short label for current year string
		TODO remove if not used
		:return: FY/CY + shorthand year
		:rtype: str
		"""
		return cls.standardLabels()[-1:][0]
	
	@classmethod
	@lru_cache(maxsize=1)
	def currentYearToPriorFiveLabels(cls) -> list:
		"""_summary_

		:return: _description_
		:rtype: list
		"""
		return cls.standardLabels()[-5:]
	
	@classmethod
	def fromRangeLabels(cls, start: str, end: str) -> tuple[str]:
		""" Get labels based off start and end values. 

		:param start: The start value in the YearLabels
		:type start: str
		:param end: The end value in the YearLabels
		:type end: str
		:return: all YearLabels in the range.
		:rtype: tuple
		"""
		if end == "N/A":
			return (start, )
		
		labels = YearLabels.allLabels()
		return tuple(labels[labels.index(start): labels.index(end)+1])