"""
Standard utility functions.

Created on 19 Nov 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from functools import wraps
from datetime import datetime

class DateUtils:
	"""Utility class for date-based operations with globally cached current date.
	Implements Singleton to ensure date is only set once.
	"""
	COLON = u'\uA789'

	_instance = None # Class-level reference to the singleton instance
	_current_datetime: datetime = None  # Cached current datetime
	
	def __new__(cls, *args, **kwargs):
		""" new instance of method with singleton pattern

		:return: class instance
		:rtype: DateUtils
		"""
		if cls._instance is None:
			# Create a new instance if it doesn't exist
			cls._instance = super().__new__(cls)
			cls._current_datetime = datetime.now()  # Cache datetime at first creation
		return cls._instance

	@classmethod
	def dateString(cls) -> str:
		""" Current date formatted string

		:return: string of current date
		:rtype: str
		"""
		return cls._current_datetime.strftime("%m-%d-%Y")
	
	def swapPrintableColon(func: function) -> str:
		"""WRAPPER METHOD
		converts string with colon to file printable versions.

		:param func: function to wrap as decorator
		:type func: function
		:return: string with non file printable colons removed
		:rtype: str
		"""
		@wraps(func)
		def _swapColon(*args, **kwargs):
			# call function for string with colon and replace
			return func(*args, **kwargs).replace(':', DateUtils.COLON)
		return _swapColon

	@classmethod
	@swapPrintableColon
	def dateTimeString(cls) -> str:
		"""Current date time (military) formatted string
		M-D-Y H:M:S

		:return: string of current datetime
		:rtype: str
		"""
		return cls._current_datetime.strftime("%m-%d-%Y %H:%M:%S")

	@classmethod
	@swapPrintableColon
	def timeString(cls) -> str:
		"""Current time (military) formatted string
		H:M:S

		:return: string of current time
		:rtype: str
		"""
		return cls._current_datetime.strftime("%H:%M:%S")

	@classmethod
	def refreshCache(cls):
		"""Refresh the cached current datetime."""
		cls._instance._current_datetime = datetime.now()