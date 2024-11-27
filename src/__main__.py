"""
Run main Tally application GUI thread.

Provides all setup information needed for gui builders.

Created on 7 Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
import logging

from ttkthemes import ThemedTk

from lib.gui import Weights, FrameGrid, GuiColors, ImageUtil
from widgets import getMenuFromRoot
from builders import GuiDirector, MainBuilder

TITLE = "Tally"

if __name__ == "__main__":

	logging.basicConfig(level=logging.INFO)

	try:
		root = ThemedTk(theme='breeze') #arc
		w = Weights(
			(100,),
			(100,)
		) # row and column weights for builders

		# director in builder pattern to create portions of window
		gui = GuiDirector(root, TITLE, icon=ImageUtil.iconPhoto, 
			menuCreate=getMenuFromRoot, weights=w)
		
		# build Frames within main root window
		#	designates which row/col and how many to span for each builder
		gui.buildFrame(MainBuilder, 'main', FrameGrid(0, 0, 1, 1), 
			bg=GuiColors.DARK_GREY, fg=GuiColors.WHITE)

		gui.loop() #start GUI
	except (Exception, KeyboardInterrupt) as e:
		logging.info("App ended: ", e)