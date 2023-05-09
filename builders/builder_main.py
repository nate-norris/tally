import tkinter as tk
from tkinter import ttk as ttk
from tkinter import messagebox as tkMessageBox
from tkinter.filedialog import askopenfilename
from PIL import Image as PILImage
from PIL import ImageTk as PILImageTk

from builders.builder_abstract import AbsFrameBuilder
from widgets.reports_table import ReportsTableScroller
from builders.gui_customization import GuiColors
from generator import ReportGenerator

from file_access.current_file import CurrentFile


class MainBuilder(AbsFrameBuilder):
    #############################################################################
    # builder pattern implemented for Tally                                     #
    #############################################################################

    def frameSetup(
        self, root, screen_height, screen_width, row_weightings, col_weightings
    ):
        self.root = root
        self.height = screen_height
        self.width = screen_width

        self.table = None
        self.master_path = tk.StringVar(value="")

    def addFrame(self, name):
        self.frame = super().frameCreator(self.root, name, 0, 0)

        self.frame.grid_columnconfigure(0, weight=1, pad=0, uniform="column")
        self.frame.grid_rowconfigure(0, weight=12, pad=0, uniform="row")
        self.frame.grid_rowconfigure(1, weight=80, pad=0, uniform="row")
        self.frame.grid_rowconfigure(2, weight=8, pad=0, uniform="row")
        self.frame.grid_propagate(False)

        self.frame.configure(bg=GuiColors.DARK_GREY)

    def frameLogic(self, logic):
        # not passing universal logic class to internal builders
        raise NotImplementedError

    def frameWidgets(self) -> None:
        # NOTE fonts not created until after initializing abstract builder
        self.generator = ReportGenerator(self.root, self.refreshModal, self.fonts)

        # tally icon vars
        tal_p = 10
        tal_ratio = 0.12

        frm0 = tk.Frame(self.frame, bg=GuiColors.DARK_GREY)
        frm0.grid(row=0, column=0, sticky="nsew", padx=10, pady=(tal_p, 0))
        frm0.grid_rowconfigure(0, weight=1, pad=0, uniform="row")
        frm0.grid_columnconfigure(0, weight=30, pad=0, uniform="column")
        frm0.grid_columnconfigure(1, weight=50, pad=0, uniform="column")
        frm0.grid_columnconfigure(2, weight=30, pad=0, uniform="column")
        frm0.grid_propagate(False)

        # title
        frm0_1 = tk.Frame(frm0, bg=GuiColors.DARK_GREY)
        frm0_1.grid(row=0, column=0, sticky="nsew")
        tk.Label(
            frm0_1,
            text="Select one or more reports to generate:",
            font=self.fonts.FONT12B,
            fg=GuiColors.WHITE,
            bg=GuiColors.DARK_GREY,
        ).pack(side=tk.BOTTOM, anchor=tk.W, padx=(30, 0))

        # icon for Tally
        # ratio of height and padding accounted for
        tally_height = int(self.height * tal_ratio) - tal_p - 2
        frm0_2 = tk.Frame(frm0, bg=GuiColors.DARK_GREY)
        frm0_2.grid(row=0, column=1, sticky="nsew")
        frm0_2_base = tk.Frame(frm0_2)
        frm0_2_base.pack(fill=tk.Y)
        frm0_2_1 = tk.Frame(frm0_2_base)
        frm0_2_1.pack(side=tk.LEFT)
        # tally image
        canvas = tk.Canvas(
            frm0_2_1,
            width=tally_height,
            height=tally_height,
            bg=GuiColors.DARK_GREY,
            bd=0,
            highlightthickness=0,
            relief="ridge",
        )
        canvas.pack()
        pil = PILImage.open(CurrentFile.resource_path("icon.png"))
        pil = pil.resize((tally_height, tally_height))  # 70, 70
        self.img = PILImageTk.PhotoImage(pil)
        canvas.create_image(
            int(tally_height / 2), int(tally_height / 2), image=self.img
        )
        # tally text
        frm0_2_2 = tk.Frame(frm0_2_base, bg=GuiColors.DARK_GREY)
        frm0_2_2.pack(side=tk.RIGHT, fill=tk.Y)
        tk.Label(
            frm0_2_2,
            text="Tally",
            font=self.fonts.FONTXB,
            fg=GuiColors.WHITE,
            bg=GuiColors.DARK_GREY,
            pady=0,
            height=0,
            bd=0,
        ).pack(anchor="s", side=tk.BOTTOM, padx=(8, 0))

        # table frame
        frm1 = tk.Frame(self.frame, bg=GuiColors.DARK_GREY)
        frm1.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        frm1.pack_propagate(False)
        frm1_1 = tk.Frame(frm1)
        frm1_1.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True, pady=5, padx=20)
        cols = ["Title", "Description", "Start FY", "End FY", "Include", "Split FY"]
        wts = [0.2, 0.4, 0.1, 0.1, 0.1, 0.1]
        widgets = [
            tk.Label,
            tk.Label,
            tk.OptionMenu,
            tk.OptionMenu,
            tk.Checkbutton,
            tk.Checkbutton,
        ]
        self.table = ReportsTableScroller(
            frm1_1, self.width - 20 - 40, self.height, cols, wts, widgets
        )
        self.table.populate()
        self.table.pack()

        # lower frame
        frm2 = tk.Frame(self.frame, bg=GuiColors.DARK_GREY)
        frm2.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 10))
        frm2.grid_propagate(False)
        frm2.grid_rowconfigure(0, weight=1, pad=0, uniform="row")
        frm2.grid_columnconfigure(0, weight=80, pad=0, uniform="column")
        frm2.grid_columnconfigure(1, weight=20, pad=0, uniform="column")
        # select master file
        frm2_1 = tk.Frame(frm2, bg=GuiColors.DARK_GREY)
        frm2_1.pack_propagate(False)
        frm2_1.grid(row=0, column=0, sticky="nsew")
        ttk.Button(
            frm2_1, text="Upload Metrics Master", command=self._setMasterFile
        ).pack(side=tk.LEFT, anchor="n", padx=(30, 0))
        tk.Label(
            frm2_1,
            textvariable=self.master_path,
            font=self.fonts.FONT10B,
            fg=GuiColors.WHITE,
            bg=GuiColors.DARK_GREY,
            anchor="e",
        ).pack(side=tk.LEFT, anchor="n", pady=5, padx=(20, 0))
        # run report generator
        frm2_2 = tk.Frame(frm2, bg=GuiColors.DARK_GREY)
        frm2_2.pack_propagate(False)
        frm2_2.grid(row=0, column=1, sticky="nsew")
        generate_button = tk.Button(
            frm2_2,
            text="Generate Reports",
            bg=GuiColors.AMBER,
            relief="flat",
            bd=0,
            borderwidth=0,
            padx=10,
            pady=5,
            height=1,
            font=self.fonts.FONT14,
        )
        generate_button.configure(command=self.generateReports)
        generate_button.pack(side=tk.RIGHT, anchor="s", padx=(0, 20))

    def _setMasterFile(self):
        """overwrite metrics master path 
        if user makes no selection the previous selection is left unaffected
        """
        # string path to excel file
        master = askopenfilename(
            parent=self.root, title="Select the most recent metrics master file."
        )
        if master != "":
            self.master_path.set(master)

    def refreshModal(self):
        self.generator.destroy()
        self.generator = ReportGenerator(self.root, self.refreshModal, self.fonts)

    def generateReports(self):
        """setup for user selections in generating reports
        will pass a directory path to master and a dictionary of report ids
                to fy lists when completed
        calls generator.ReportGenerator to complete execution
        """

        def getAlteredTitle(t):
            """remove all characters not allowed in pdf title, jpegs, excel sheets
            Param:
                    t - (str) title
            Returns:
                    (str) with all problematic characters removed
            """

            # replace all characters not allowed
            bad_chars = ["*", "?", "/", "\\", "[", "]"]
            for char in bad_chars:
                t = t.replace(char, "")
            t = t.replace(":", "\uA789")  # replace with printable colon

            return t

        out = list()  # all info for creating reports and supporting data
        # data = [id_, start, end, end_menu, f4_1, var1, var2, title, description]
        for report_id, data in self.table.selections.items():
            if data[5].get() == True:  # include report
                # create list of fys for report
                start = int(data[1].get()[2:4])
                end_sel = data[2].get()
                if end_sel != "N/A":
                    end = int(end_sel[2:4])  # going span of fy
                else:
                    end = start  # only covering single year

                fy_list = list()
                for i in range(start, end + 1):  # include last FY
                    fy_list.append("FY" + str(i))

                # [id, title, description]
                header = [report_id, getAlteredTitle(data[7]), data[8]]

                # split up reports if desired
                if data[6].get() == True:
                    for fy in fy_list:
                        fl = [
                            fy,
                        ]  # list of single fy
                        out.append({"id": report_id, "fys": fl, "header": header})
                else:
                    out.append({"id": report_id, "fys": fy_list, "header": header})

        if self.master_path.get() == "":
            message = "Please select the most recent metrics master file."
            tkMessageBox.showwarning(title="Error", message=message, parent=self.root)
            return
        elif len(out) == 0:
            message = 'Please make a report selection in the "Include" column.'
            tkMessageBox.showwarning(title="Error", message=message, parent=self.root)
            return
        else:
            self.generator.unhide()
            self.generator.generate(self.master_path.get(), out)

    def cleanup(self):
        self.generator.destroy()
