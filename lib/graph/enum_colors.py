"""
Color pool to choose from for graphing. All colors are shown as hex constants.

Created on 21 Nov 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from enum import StrEnum

class GraphColors(StrEnum):
    L_BLUE = "#4E64BA"
    TURTLE = "#208208"
    BANANA = "#E3F283"
    BARNEY = "#8C37A1"
    ORANGE = "#CC8533"
    TAN = "#B8AB84"
    WATERMELLON = "#D45744"
    BARBIE = "#E6AAF0"
    D_BLUE = "#192ABD"
    L_GREEN = "#B4F2A9"
    CYAN = "#2DE3E6"
    
    @staticmethod
    def getColors(count: int) -> tuple[str]:
        """ Retrieve a list of colors from the enum starting from the first
        available color.

        :param count: Number of colors to retrieve
        :type count: int
        :raises ValueError: count exceeds the colors available.
        :return: A list of hex color values
        :rtype: tuple[str]
        """
        colors = list(GraphColors)
        if count > len(colors):
            raise ValueError(f"Requested {count} colors, but only {len(colors)} are available.")
        return tuple([color.value for color in colors[:count]])