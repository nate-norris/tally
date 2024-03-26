"""
Type that accepts either tk or ttk widgets.

Created on 26 Mar 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from typing import Union, Tuple, Dict

import tkinter as tk
from tkinter import ttk

from _events import _EventBinding
from _row import _DynamicRow

# any widget type
AnyWidget = Union[tk.Widget, ttk.Widget]
Widgets = Tuple[AnyWidget]

# tkinter sequence events
Bindings = tuple[_EventBinding]

# Key for row automatically uses row index by order of adding
#	starting at 0 and going to len(self._rows)-1. Any new rows are added at
#	len(self._rows).
# Alternate key can be supplied by the caller as a string.
RowKey = int | str
RowDict = Dict[RowKey, _DynamicRow]
