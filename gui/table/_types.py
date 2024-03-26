"""
Type that accepts either tk or ttk widgets.

Created on 26 Mar 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from typing import Union, Tuple

import tkinter as tk
from tkinter import ttk

AnyWidget = Union[tk.Widget, ttk.Widget]
Widgets = Tuple[AnyWidget]

Bindings = tuple[_EventBinding]
