import sys
import os

class CurrentFile(object):
	#################################################################
	# file handling for application                                 #
	# input and outputs in need directory path                      #
	#################################################################

	def __init__(self, alt_path=None):
		path = alt_path if alt_path != None else os.getcwd()
		self.path = path if os.path.exists(path) else None

	def deleteExistingPath(self, path):
		''' delete a directory if exists
		Param:
			path - (str) to directory
		'''
		if os.path.exists(path):
			os.remove(path)

	def makeDirectory(self, dir_name):
		''' make a directory in current path if doesnt exist
		Param:
			dir_name - (str) directory path
		'''
		# Create target Directory if don't exist
		if not os.path.exists(dir_name):
			os.makedirs(dir_name, exist_ok=True)
			
	@staticmethod
	def resource_path(relative_path):
		""" Get absolute path to resource, works for dev and for PyInstaller """
		try:
			# PyInstaller creates a temp folder and stores path in _MEIPASS
			base_path = sys._MEIPASS
		except Exception:
			base_path = os.environ.get("_MEIPASS2",os.path.abspath("."))
	
		return os.path.join(base_path, relative_path)

	@staticmethod
	def desktop_path():
		return os.path.join(os.environ['USERPROFILE'], 'Desktop')

	