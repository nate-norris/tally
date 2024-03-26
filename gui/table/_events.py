"""
Event object for binding to widgets. Sequence will depend on which widget is
being binded and func will ordinarily be used with partial or lambda functions.

NOTE Sequence types for a given widget can be performed as follows...
from itertools import chain
widget = tk.Frame()
set(chain.from_iterable(widget.bind_class(cls) for cls in widget.bindtags())

Created on 25 Mar 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from dataclasses import dataclass

@dataclass
class _EventBinding:
	""" bind widgets to events """
	sequence: 'str'
	func: function