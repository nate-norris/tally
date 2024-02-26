"""
Defines menu item structure and returns a tk.Menu

Created on 9 March 2021

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations

from widgets import TkMenuBuilder, MenuCommand, MenuCascade
from modals.proc_help import ProcurementHelpModal
from modals.planned_errors import PlannedErrorsModal

from typing import TYPE_CHECKING
if TYPE_CHECKING:
	from tkinter import Tk as tkRoot
	from tkinter import Menu as tkMenu
	from ttkthemes import ThemedTk

def getMenuFromRoot(root: tkRoot | ThemedTk) -> tkMenu:
	""" Generate a tkinter Menu from dict of MenuCommand and MenuCascade.

	:param root: root of window
	:type root: tkRoot | ThemedTk
	:return: custom menu for tally application
	:rtype: tkMenu
	"""
	menu_items = {
		'Tools': MenuCascade({
			'Procurement Calculator': MenuCommand(
				lambda: ProcurementHelpModal(root)),
			'Planned Assessments Analyzer': MenuCommand(
				lambda: PlannedErrorsModal(root))
		})
	}
	return TkMenuBuilder(root, menu_items)