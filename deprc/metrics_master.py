"""
Handling of dataframes for metrics master excel sheet

Created on 07 Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
import pandas as pd
# from file_access.sheet_settings import ReportSheet, Evaluation, Reclass

class MetricsMaster(object):
	###########################################################################
	# access and methods for AS metrics data                        		  #
	# all data stored in pd.Dataframes                             			  #
	###########################################################################

	def __init__(self, path):
		"""_summary_

		:param path: _description_
		:type path: _type_
		"""
		raise NotImplementedError
		#initialize dataframes
		self._main = ReportSheet(path).dataframe
		self._indv = Evaluation(path).dataframe
		self._reclass = Reclass(path).dataframe

	@property
	def main(self):
		return self._main
	@main.setter
	def main(self, var):
		self._main = var

	@property
	def indv(self):
		return self._indv
	@indv.setter
	def indv(self, var):
		self._indv = var

	@property
	def reclass(self):
		return self._reclass
	@reclass.setter
	def reclass(self, var):
		self._reclass = var

	# TODO delete
	def getSplitFYMain(self, x_list):
		''' access FY data dataframe within master
		Args:
				x_list: (list) of fy values
			Returns:
				(dict) FY key to dataframe value
		'''
		fySplitDict = dict()#holds split dataframe by year
		for fy in x_list:
			fySplitDict[fy] = self._main[self._main['FY2_main'] == fy]

		return fySplitDict
	

	def getSplitFYMain(self, x_list: list) -> dict:
		"""access FY data dataframe within master

		:param x_list:list of fys
		:type x_list: list
		:return: _description_
		:rtype: dict
		"""


		
	def getTestsAndDodicsByFY(self, x_list):
		''' executed dodics by project for each FY
		Param:
			x_list - list of FYs to cover
		Returns:
			dictionary with planned dodics and test types for each FY
		'''

		executed_dict = dict()
		df_split = self.getSplitFYMain(x_list)
		for year, df in df_split.items():
			if year not in x_list: 
				continue #skip over earlier years that are not being covered
			
			fy_dict = dict() #stores lists of test types and project dodics
			types = list()
			dodics = list()
			for _, v in df.iterrows():
				project = v['ID_report']
				types.append(v['Type'])
				L_dodics_main = [x.strip() for x in v['DODIC(s)'].split(',')] #dodics in main for project
				L_dodics_indv =  list(self.indv[self.indv['ID_indv'] == project]['DODIC'].values) #dodics in indv for project
				L_dodics_rcl = list(self.reclass[self.reclass['ID_rcl'] == project]['DODIC_rcl'].values) #dodics in reclass for project
				
				unique_project = list(set(L_dodics_main + L_dodics_indv + L_dodics_rcl)) #combine unique dodics 
				dodics.append(unique_project)         
			
			
			fy_dict['Types'] = types
			fy_dict['DODICs'] = dodics
			executed_dict[year] = fy_dict

		return executed_dict