from builders.gui_director import GuiDirector
from builders.builder_main import MainBuilder

if __name__ == "__main__":

    gui = GuiDirector()
    # build Frames within main root window
    gui.buildFrame(MainBuilder(), 'main')
    gui.loop() #start GUI





