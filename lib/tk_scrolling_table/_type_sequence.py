"""
Valid tk and ttk sequnce options. Defines and caches a set of sequences as a
constant.

Created on 9 Oct 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""

from functools import lru_cache

import tkinter as tk
import tkinter.ttk as ttk

def _getWidgetSequences(widget_class: type, r: tk.Tk) -> set | None:
    """Get sequences for a specific widget

    :param widget_class: tk or ttk widget class
    :type widget_class: type
    :return: sequences for this widget
    :rtype: set|None
    """
    try:
        # Create a temporary widget for getting events
        temp_widget = widget_class(r)
        events = set(temp_widget.bind_class(widget_class.__name__))
        temp_widget.destroy()  # Destroy the widget to free resources
        return events
    except Exception as e:
        return None # error retrieving events

@lru_cache(maxsize=1)
def getCombinedWidgetsSequences() -> set:
    """All tk and ttk widget sequence strings.

    :return: set of valid sequence strings
    :rtype: set
    """
    root = tk.Tk()
    root.withdraw()
    # List to hold all widgets and their events
    sequences = set()
    # Combine both Tkinter and ttk widgets
    for library in [tk, ttk]:
        for widget_name in dir(library):
            widget_class = getattr(library, widget_name)
            if isinstance(widget_class, type) and \
                    issubclass(widget_class, tk.Widget):
                we = _getWidgetSequences(widget_class, root)
                if we:
                    sequences.update(we)
    root.destroy()
    return sequences # all combined sequences

TK_SEQUENCES = getCombinedWidgetsSequences()