"""
Common methods for handling of excel files and dataframe creation
Consts are meant to be overridden for specific excel sheet contexts.

Created on 16 Jan 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from abc import ABC, abstractmethod

import pandas as pd

pd.set_option('display.max_rows', 500)
pd.set_option('display.max_columns', 500)
pd.set_option('display.width', 1000)

class ExcelDataFrame(ABC):

	SHEET: str = None #sheet name
	COLUMNS: tuple = () #all column names
	DROP: list = [] # drop columns
	SORT: list = [] # column names to sort by
	SKIP: tuple = ()

	def __init__(self, path: str):
		""" initialize the path and dataframe

		:param path: path to excel source for dataframe
		:type path: str
		:raises ValueError: class not properly implementing COLUMNS or SHEET
		"""
		if len(self.__class__.COLUMNS)==0 or \
			self.__class__.SHEET is None or \
			self.__class__.DROP is tuple:
			raise ValueError
		self._path: str = path
		self._dataframe: pd.DataFrame = None

	@property
	def dataframe(self) -> pd.DataFrame:
		print('checking dataframe')
		print(self.__class__.DROP)
		# initialize dataframe columns
		_df = pd.DataFrame(columns=self.__class__.COLUMNS)
		# read the data
		_df = pd.read_excel(self._path, sheet_name=self.__class__.SHEET,\
			skiprows=self.__class__.SKIP)
		# drop any unneccessary columns
		if self.__class__._isDroppingColumns():
			_df = _df.drop(columns=self.__class__.DROP)
		# sort the dataframe
		if self.__class__._isSortingColumns():
			_df = _df.sort_values(by=self.__class__.SORT, ascending=True)

		self._df = _df # assign dataframe
		
		return self.__class__._cleanup(self._df)

	@staticmethod
	@abstractmethod
	def _cleanup(df: pd.DataFrame) -> pd.DataFrame:
		"""internal to class method used to clean dataframes as needed for
		each excel sheet. Examples can include... data cleanup, column
		renaming, filtering data, or adding columns with default values.

		:param df: dataframe to be cleaned before providing to caller
		:type df: pd.DataFrame
		:return: cleaned dataframe
		:rtype: pd.DataFrame
		"""
		return df
	
	@classmethod
	def _isDroppingColumns(cls) -> bool:
		"""determine if dropping columns

		:return: True if dropping, False otherwise
		:rtype: bool
		"""
		return len(cls.DROP) > 0
	
	@classmethod
	def _isSortingColumns(cls) -> bool:
		"""determine if sorting columns

		:return: True if sorting, False otherwise
		:rtype: bool
		"""
		return len(cls.SORT) > 0
	
	def __str__(self):
		print(self._def.to_string(index=False))