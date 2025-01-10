"""
String precision formatting for floating points. Defines common formats to
use when graphing values.

Created on 10 Jan 2025

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from enum import StrEnum

class FloatPrecisionFormat(StrEnum):
    ZERO: str = "{:.0f}"
    ONE: str = "{:.1f}"
    TWO: str = "{:.2f}"