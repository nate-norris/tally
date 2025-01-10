"""
Helper enum for accessing available fonts. 
Properties are defined in matplotlib.font_manager.FontProperties

Created on 10 Jan 2025

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from enum import StrEnum

class FigureFontProperties(StrEnum):
    XXSMALL: str = "xx-small"
    XSMALL: str = "x-small"
    SMALL: str = "small"
    MED: str = "medium"
    LRG: str = "large"
    XLRG: str = "x-large"
    XXLRG: str = "xx-large"