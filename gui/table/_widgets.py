"""
Tkinter acceptable widgets for parameter passing.

Created on 25 Mar 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from typing import Union, Tuple

import tkinter as tk
from tkinter import ttk

# any widget type
AnyWidget = Union[tk.Widget, ttk.Widget]
Widgets = Tuple[AnyWidget]