import tkinter as tk #row col and window setup
from ttkthemes import ThemedTk

import utils as ut
from tally_menu import TallyMenu

class GuiDirector(object):
    ######################################################
    # implements Builder pattern as Director
    # creates setup for outer window and orders execution of provided builders
    ######################################################
    __slots__ = ('root', 'width', 'height', 'builders')

    ROWS = [100] #must add to one hundred percent
    COLUMNS = [100] #add to one hundered percent
    TITLE = 'Tally'

    def __init__(self):
        ''' setup for outer gui '''
        # self.root = tk.Tk()

        self.root = ThemedTk(theme='breeze') #arc
        self.root.protocol("WM_DELETE_WINDOW", self.closeWindow)
        # self.root.bind('<Control-c>', self.closeWindow)
        self.root.bind(sequence='<Escape>', func=self.closeWindow)

        self.builders = dict()

        #confirm window ratios correct
        try:
            GuiDirector._verifyRowsCols()
        except ValueError as err:
            print(str(err)) #show error on exit
            self.closeWindow()
        
        #outerwindow based off desktop
        self.width, self.height = self._windowSetup() 
        self._rowcolSetup() #row col match grid layout
        
        self._setTitleBar()

    def buildFrame(self, builder, name):
        ''' initial setup for individual frame
        Param: 
            builder - abstract builder object GuiBuilder
            name - lower case frame name
        '''
        builder.frameSetup(self.root, self.height, self.width, \
            GuiDirector.ROWS, GuiDirector.COLUMNS)
        builder.addFrame(name) #create frame in root
        builder.frameWidgets() #add widgets
        builder.frameLayout() # widget layout management

        self.builders[name] = builder
        # builder.update() #update root after layout

    def loop(self):
        ''' calls tkinter root.mainloop method '''
        self.root.mainloop()

    def closeWindow(self):
        ''' custom window exit '''
        from sys import exit

        for _, builder in self.builders.items():
            builder.cleanup()
            
        exit(0)

    def _windowSetup(self):
        ''' setup for outer window based off user desktop '''
        padx = 100
        width = self.root.winfo_screenwidth() - padx
        green, dash, pady = 14, 71, 80
        height = self.root.winfo_screenheight() - green \
            - dash - pady
        plus_x, plus_y = int(padx/2), int(pady/2)+green

        #set new dimensions
        geo_string = "{}x{}+{}+{}".format(width, height, plus_x, plus_y)
        self.root.geometry(geo_string)
        self.root.resizable(False, False) #lock in width and height
        
        return (width, height)

    def _rowcolSetup(self):
        ''' setup for inner row and cols to hold frames '''
        #each row frame weight
        for count, value in enumerate(GuiDirector.ROWS):
            self.root.grid_rowconfigure(count, weight=value, pad=0, uniform='row')
        for count, value in enumerate(GuiDirector.COLUMNS):
            self.root.grid_columnconfigure(count, weight=value, pad=0, uniform='column')

    def _setTitleBar(self):
        ''' set title bar title and image '''
        self.root.title(GuiDirector.TITLE)#set title
        p = ut.resource_path('icon.png')
        self.root.iconphoto(True, tk.PhotoImage(file=p))
        #TODO determine if pyinstaller packages app with icon on app
        #self.root.iconbitmap(default=ut.resource_path('icon.ico'))
        TallyMenu(self.root)

    @staticmethod
    def _verifyRowsCols():
        ''' confirm weighting for rows and cols
        Raises: 
            ValueError if fails any test
        '''
        if sum(GuiDirector.ROWS) != 100:
            raise ValueError('rows should total 100 percent')
        if sum(GuiDirector.COLUMNS) != 100:
            raise ValueError('columns should total 100 percent')