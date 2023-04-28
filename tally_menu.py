
from functools import partial
import tkinter as tk

from modals.proc_help import ProcurementHelpModal
from modals.planned_errors import PlannedErrorsModal

class TallyMenu(object):
	#########################################################################	
	# Tkinter Menu for application											#
	#########################################################################

	def __init__(self, root):
		''' initialize custom menu for application
		Param:
			root - tk.Tk() root
			logic - reporter for external method calls
		'''
		self.root = root

		#call to create menu
		self.menu = self._createMenuBar() 
		self.root.config(menu=self.menu)

	# MENU BAR creation ------------------------------------------------------------
	def _createMenuBar(self):
		''' create and return menu bar for the application 
		Returns: tk.Menu
		'''
		# the main menu
		menu = tk.Menu(self.root, tearoff=False)

		tools_menu = tk.Menu(self.root, tearoff=False)
		tools_menu.add_command(label='Procurement Calculator', \
			command=partial(ProcurementHelpModal, self.root))
		tools_menu.add_command(label='Planned Assessments Analyzer', \
			 command=partial(PlannedErrorsModal, self.root))
		menu.add_cascade(label='Tools', menu=tools_menu)

		# return completed tk.Menu
		return menu