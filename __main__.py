"""
Run main Tally application GUI thread

Created on 7 Dec 2020

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from _setup import __title__ # title of app
from gui.images import iconPhoto # function to generate tkinter icon
from widgets import getMenuFromRoot
from builders import GuiDirector # director of builders
from builders import MainBuilder # builder

if __name__ == "__main__":

	# director in builder pattern to create portions of window
    gui = GuiDirector(__title__, icon=iconPhoto, menuCreate=getMenuFromRoot)
    
    # build Frames within main root window
    gui.buildFrame(MainBuilder(), 'main')
    
    gui.loop() #start GUI