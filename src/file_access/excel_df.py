"""
Common methods for handling of excel files and dataframe creation
Use of Enum for immutable sheet and column values.
See TODO for extending for use of handling sheet data.

Created on 16 Jan 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from abc import ABC, abstractmethod

import pandas as pd

#TODO dynamic path to file
# skiprows = list()  add in case used for a sheet
# specify any dropped columns
# specify any column data cleanup
# provide a dataframe
# useful renames for columns
# any specific filters on column data
# any sort order
# any additional columns added with default values

class ExcelDataFrame(ABC):


	SHEET: str = None #sheet name
	COLUMNS: tuple = () #all column names
	SKIP: tuple = () #row indexes to skip when reading excel
	DROP: tuple = () # drop columns
	SORT: tuple = () # column names to sort by
	FIRST_ID = "AAAAAA"
	LAST_ID = "ZZZZZZ"

	def __init__(self, path: str):
		self._path = path

	@property
	@abstractmethod
	def dataframe(self) -> pd.DataFrame:
		# initialize dataframe columns
		_df = pd.DataFrame(columns=ExcelDataFrame.COLUMNS)
		print(_df)
		# read the data
		_df = pd.read_excel(self._path, sheet_name=ExcelDataFrame.SHEET,\
			skiprows=ExcelDataFrame.SKIP)
		print(_df)
		# drop any unneccessary columns
		if ExcelDataFrame._isDroppingColumns():
			_df = _df.drop(columns=ExcelDataFrame.DROP)
		print(_df)
		# sort the dataframe
		if ExcelDataFrame._isSortingColumns():
			_df = _df.sort_values(by=ExcelDataFrame.SORT)
		print(_df)
		
		return ExcelDataFrame._cleanup(_df)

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
	
