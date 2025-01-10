"""
Formatting options for graph labels.
Depending on the desired format will return the appropriate divider and 
    pre/end cursors for adding to labels.

Created on 10 Jan 2025

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations
from enum import Enum

from .enum_floatprecision import FloatPrecisionFormat


class GraphFormat(Enum):
    INDIVIDUAL = (1, "", "")
    MILLIONS = (1_000_000, "$", "")
    BILLIONS = (1_000_000_000, "$", "")
    PERCENT = (1, "", "%")
    DEFAULT = INDIVIDUAL

    def __init__(self, divider: int, precursor: str, endcursor: str):
        self.divider = divider
        self.precursor = precursor
        self.endcursor = endcursor

    def getFormattedLabel(self, value: float, precision: FloatPrecisionFormat) -> str:
        value = value / self.divider # divide total value
        value = precision.value.format(value) # floating point precision
        # convert to integer if needed
        value = int(value) if precision is FloatPrecisionFormat.ZERO else float(value)
        # add thousands separators
        value = ("{:,}".format(value))

        return f"{self.precursor}{value}{self.endcursor}"