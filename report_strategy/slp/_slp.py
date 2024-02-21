"""
Created on 21 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause

Common SLP strategy functionality.
"""

class SLP(object):
	###########################################################################
	# standard setup for SLP reports                                          #
	###########################################################################

	FORMAT = 'millions'
	PRECISION = '{:.1f}'
	Y_TITLE = 'Value of Assets Affected ($M)'

	def __init__(self):
		self._data = {'FY':list(), 'SLP_Evaluation':list(), 'DODIC':list(), \
			'Unit_Cost':list(), 'Total_Assets_Evaluated':list(), \
			'Serviceable_Assets_Evaluated':list(), 'Total_Cost':list()}

	def appendData(self, year, evaluation, dodic, dodic_cost, cost, serviceable=None, total=None):
		''' append data for SLP supporting data output
		Args:
			year - (str) of 'FYXX' for fiscal year
			evaluation - (str) Establish, Extend, Reduce, etc..
			dodic - (str)
			dodic_cost - ()
			cost - (float) calculated cost
		Kwargs:
			serviceable - ()
			total - ()
		'''
		self._data['FY'].append(year)
		self._data['SLP_Evaluation'].append(evaluation)
		self._data['DODIC'].append(dodic)
		self._data['Unit_Cost'].append(dodic_cost)
		self._data['Total_Cost'].append(cost)

		if serviceable is not None:
			self._data['Serviceable_Assets_Evaluated'].append(serviceable)
		if total is not None:
			self._data['Total_Assets_Evaluated'].append(total)

	def delServiceableAssets(self):
		del self._data['Serviceable_Assets_Evaluated']

	def delTotalAssets(self):
		del self._data['Total_Assets_Evaluated']

	@property
	def data(self):
		return self._data