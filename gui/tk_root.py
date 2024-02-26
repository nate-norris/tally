from typing import Union

from tkinter import Tk as tkRoot
from ttkthemes import ThemedTk

Root: Union[tkRoot, ThemedTk]

def Root()-> tkRoot | ThemedTk:
	return Root