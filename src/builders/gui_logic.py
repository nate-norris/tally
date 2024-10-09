
"""
Director of builder pattern for main GUI. Calls builders to create their 
designated portions of the GUI.

Created on 27 Feb 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from lib.gui import Root

class GuiLogic:
	
	def __init__(self, root: Root, builders: dict):
		self.root = root
		self.builders = builders