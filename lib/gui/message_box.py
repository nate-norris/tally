"""
Utility class for displaying pop up messages with tkinter messagebox.

Created on 5 July 2023

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from tkinter import messagebox as tkMessageBox
from typing import Union, Literal, Optional

from ._union_root import Root

MessageResponse = Union[bool, None, Literal['OK', 'Yes', 'No']]

class MessageBox:
	###########################################################################
	# helper class to display any type of tkinter messagebox                  #
	###########################################################################
	BOX_SWITCH = {'info':tkMessageBox.showinfo, 'warning':tkMessageBox.\
			showwarning, 'error':tkMessageBox.showerror, 'question':\
			tkMessageBox.askquestion, 'okcancel':tkMessageBox.askokcancel, \
			'retrycancel':tkMessageBox.askretrycancel, \
			'yesno':tkMessageBox.askyesno, 'yesnocancel':tkMessageBox.\
			askyesnocancel}
			
	def __init__(self, root: Root):
		""" initialize message box parent root

		:param root: parent root of window
		:type root: Root
		"""
		self.root = root

	def display(self, t: str, m: str, prompt_type: str ='info', 
		alt_parent: Optional[Root]=None) -> MessageResponse:
		""" display a tkinter messagebox as described by the caller.

		:param t: title of the messagebox
		:type t: str
		:param m: internal message
		:type m: str
		:param prompt_type: specific tkMessageBox. see BOX_SWITCH for details, 
		defaults to 'info'
		:type prompt_type: str, optional
		:param alt_parent: parent to display messagebox over, defaults to None
		:type alt_parent: Optional[Root], optional
		:raises ValueError: incorrect prompt_type. Does not align to what is
		specified in BOX_SWITCH.
		:return: response as determined by the type of message box used
		:rtype: MessageResponse
		"""
		if prompt_type not in MessageBox.BOX_SWITCH.keys():
			raise ValueError('incorrect message type')
		
		return MessageBox.BOX_SWITCH[prompt_type](title=t, message=m, \
			parent=(self.root if alt_parent is None else alt_parent))