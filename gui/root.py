"""
Accepted root types.

Created on 27 Feb 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from typing import Union

from ttkthemes import ThemedTk
from tkinter import Tk, Toplevel

Root = Union[ThemedTk, Tk, Toplevel]