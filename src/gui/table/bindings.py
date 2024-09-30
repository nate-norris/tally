"""
Define Bindings for passing of event bindings.

Created on 26 Mar 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""

try:
	# tkinter sequence events
	from gui.table.events import EventBinding
except ModuleNotFoundError:
	from table.events import EventBinding

Bindings = tuple[EventBinding]