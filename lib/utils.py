"""
Standard utility functions.

Created on 19 Nov 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
import os
import sys
from typing import Optional
from functools import wraps
from datetime import datetime

class DateUtils:
	"""Utility class for date-based operations with globally cached current 
	date. Implements Singleton to ensure date is only set once.
	"""
	COLON = u'\uA789' # file okay colon for time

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
			# Cache datetime at first creation
			cls._current_datetime = datetime.now()  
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

class FileUtils:
	"""Utility class for file specific operations """

	@staticmethod
	def makePath(path: str) -> Optional[str]:
		""" Creates provided path if it does not exist. The path is returned
		upon succes or None if not able to create.

		:param path: Requested path
		:type path: str
		:return: Requested path after creation, False if not successfull.
		:rtype: Optional[str]
		"""
		if not os.path.exists(path):
			os.makedirs(path)
			return str
		return None

	@staticmethod
	def deletePath(path: str):
		""" Delete directory if it exists

		:param path: path to remove
		:type path: str
		"""
		if os.path.exists(path):
			os.remove(path)	

	#TODO search resource_path, deleteExistingPath, makeDirectory ,desktop_path
	@staticmethod
	def getResourcePath(relative_path: str) -> Optional[str]:
		"""Returns the correct path for resources that will be allocated
		differently during PyInstaller frozen state. During normal execution
		resources will be located at lib/gui/

		:param relative_path: _description_
		:type relative_path: str
		:return: _description_
		:rtype: Optional[str]
		"""
		try:
			# returns False if sys.frozen empty, True if present
			if getattr(sys, 'frozen', False): 
				base_path = sys._MEIPASS #McMillan Enterprise Installer
			else:
				# If the app is not frozen, use the current working directory
				base_path = os.path.abspath(".")
			return os.path.join(base_path, 'lib', 'gui', relative_path)
		except Exception as e:
			print(f"Error getting resource path: {e}")
			return None
		
	@staticmethod
	def getCWD() -> str:
		"""Call to os.getcwd

		:return: current path
		:rtype: str
		"""
		return os.getcwd()

	@staticmethod
	def getDesktopPath() -> str:
		"""Returns the path to users Desktop

		:raises OSError: not on supported OS
		:return: path to desktop
		:rtype: str
		"""
		p = sys.platform
		if p == "win32":
			return os.path.join(os.environ["USERPROFILE"], "Desktop")
		elif p == "darwin" or p == 'linux':
			return os.path.join(os.environ["HOME"], "Desktop")
		else:
			raise OSError("Unsupported platform")
		
	@staticmethod
	def getFileBaseName(file_path: str) -> str:
		"""Name of a file base off path provided.

		:param file_path: Full path to file.
		:type file_path: str
		:return: Filename only.
		:rtype: str
		"""
		return os.path.basename(file_path)
	
	@staticmethod
	def joinPath(*args: str) -> str:
		""" Helper method to join paths without importing os

		:param path1: first path
		:type path1: str
		:param path2: second path
		:type path2: str
		:return: combined path
		:rtype: str
		"""
		return os.path.join(*args)