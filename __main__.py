"""
Run main Tally application GUI thread

Created on 7 Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""

from builders.gui_director import GuiDirector
from builders.builder_main import MainBuilder

if __name__ == "__main__":

	# director in builder pattern to create portions of window
    gui = GuiDirector()
    # build Frames within main root window
    gui.buildFrame(MainBuilder(), 'main')
    gui.loop() #start GUI