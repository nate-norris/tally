# primary test imports
from __future__ import annotations
import os
import pandas as pd
import joblib
import numpy as np
from dataclasses import dataclass
pd.set_option('display.max_rows', 500)
pd.set_option('display.max_columns', 500)
pd.set_option('display.width', 1000)
pd.set_option("display.float_format", "{:.2f}".format)
np.set_printoptions(suppress=True, precision=2)



#test specific imports
import math
from enum import Enum, StrEnum

import matplotlib.pyplot as plt
from matplotlib.container import BarContainer
import matplotlib.ticker as ticker
from typing import TYPE_CHECKING, List
if TYPE_CHECKING:
    from matplotlib.axes import Axes
    from matplotlib.patches import Rectangle

@dataclass
class BarContainerInfo:
    bar_width: float
    column_sums:  np.ndarray
    column_indexes: List[np.float64]

class GraphFormat(Enum):
    """ Formatting options for graph labels.
    Depending on the desired format will return the appropriate divider and pre/end cursors for adding to labels
    """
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

class FigureFontProperties(StrEnum):
    """Helper enum for accessing available fonts. 
    Properties are defined in matplotlib.font_manager.FontProperties
    """
    XXSMALL: str = "xx-small"
    XSMALL: str = "x-small"
    SMALL: str = "small"
    MED: str = "medium"
    LRG: str = "large"
    XLRG: str = "x-large"
    XXLRG: str = "xx-large"

class FloatPrecisionFormat(StrEnum):
    """ Available precision formatting to apply to graphed values """
    ZERO: str = "{:.0f}"
    ONE: str = "{:.1f}"
    TWO: str = "{:.2f}"

def _getWidthOffset(bar_width: float, column_count: int, index: int, \
    add_space: bool) -> float:
    """ Calculated the width offset that this BarContainer must be in order to 
    share the current column with other BarContainers.

    :param bar_width: The width of this BarContainer
    :type bar_width: float
    :param column_count: The number of BarContainers within a given column
    :type column_count: int
    :param index: Current index out of the total BarContainers shared in a
    column.
    :type index: int
    :param add_space: Adjusting sub BarContainers slightly right or left
    if spacing requested.
    :type add_space: bool
    :return: The proper offset width with all adjustments accounted for.
    :rtype: float
    """
    # shifts all indexes to start at -.5 and work up in .5 increments
    #   ex: 0->-.5, 1->0, 2->.5, 3->1, 4->1.5 ....
    if column_count % 2 != 0: # odd count
        shifted_index = math.floor(column_count / 2)
    else: #even count
        shifted_index = ((column_count/2) + (column_count/2-1)) / 2

    # multiplier depending on which side index falls from the middle index
    # TODO can this ever be 1?
    offset_multiplier: int = 1 if index > shifted_index \
        else -1 if index < shifted_index \
        else 0
    # additional spacing if requested
    #   results to no extra spacing if index is center or no spacing required
    spacing: int = -0.025 if (add_space and offset_multiplier==-1) \
        else 0.025 if (add_space and offset_multiplier==1) \
        else 0

    # half column side * how many sides * reflect which side + spacing
    wo = (bar_width / 2) * abs((shifted_index - index) / .5) * \
        offset_multiplier + spacing
        
    return wo

def addXYPlot(ax: Axes, dataframe: pd.DataFrame, colors: tuple, sub_column_index: int =0, sub_column_count: int =1, space: bool =False) -> BarContainerInfo:
    """ Add all BarContainers on the Axes for the provided DataFrame.

    :param ax: Axes that BarContainers will be added to
    :type ax: Axes
    :param dataframe: The filtered dataframe for this sub_column_index. Categorical data will be stacked for the given index across all columns.
    :type dataframe: pd.DataFrame
    :param colors: Tuple of colors that will be applied to the number of 
    :type colors: tuple
    :param sub_column_index: Current sub column index used if there are multiple sub columns, defaults to 0
    :type sub_column_index: int, optional
    :param sub_column_count: Total count of sub columns. Value of 1 would mean there are no sub columns, defaults to 1
    :type sub_column_count: int, optional
    :param space: Spacing added between sub columns, defaults to False
    :type space: bool, optional
    :raises IndexError: Improper sub_column_index and sub_column_count supplied
    :raises ValueError: Not enough colors supplied for the DataFrame categories
    :return: bar information needed for additional steps
    :rtype: BarContainerInfo
    """
    # error raised if improper parameters supplied
    if sub_column_index > sub_column_count - 1:
        raise IndexError("Sub column indexes are not provided correctly.")
    elif len(colors) != dataframe.shape[0]:
        raise ValueError("Improper category colors supplied for the provided DataFrame.")
    
    # reindex for filtered dataframes that would have different indexes
    #   drop is True to not add yet another index column
    dataframe = dataframe.reset_index(drop=True)
    # dataframe.iloc[:, 1:] = dataframe.iloc[:, 1:].astype(float) #ensure no exponent conversion
    np_array: np.ndarray = dataframe.iloc[:, 1:].to_numpy(dtype=np.float64) # remove category column and leave only values
    container: BarContainer = None # single assignment for x index access

    # sub column width, make smaller if multiple columns not evenly spread
    #   .8 is standard width
    width_sub = round(0.8/sub_column_count, 2)
    width_sub = width_sub-0.01 if sub_column_count%2!=0 else width_sub
    width_offset = _getWidthOffset(width_sub, sub_column_count, sub_column_index, space)
    # x axes positions as adjusted for number of sub column
    #   width offset contains positive/neg/zero value to shift depending on sub_column_index
    #   subtract one from dataframe to account for lose of category column
    x_positions: np.ndarray = np.add(np.arange(len(dataframe.columns)-1), width_offset)

    # add bars for each row to columns
    for row in dataframe.itertuples(index=True):

        # NOTE second row (after Index) will be the category key
        #   will be dynamic so must reference by index
        key = row[1] 
        # current categorical values
        current_row: np.ndarray = np_array[row.Index]
        # Sum all the rows after the current row (inclusive of the next rows)
        sums_after: np.ndarray = np.sum(np_array[row.Index+1:], axis=0) if row.Index < dataframe.shape[0]-1 else np.zeros(np_array.shape[1])
        # add the row categorized data to the axis
        #       store barcontainer for a single reference for x indexes
        if not container:
            container: BarContainer = ax.bar(x_positions, current_row, label=key, bottom=sums_after, width=width_sub, color=colors[row.Index])
        else:
            ax.bar(x_positions, current_row, label=key, bottom=sums_after, width=width_sub, color=colors[row.Index])


    return BarContainerInfo(
        bar_width=width_sub,
        column_sums=np.sum(np_array, axis=0),
        column_indexes=[rect.get_x() for rect in container]                  
    )


def autoLabel(ax: Axes, bar_info: BarContainerInfo , label_format: GraphFormat=GraphFormat.DEFAULT, precision: FloatPrecisionFormat=FloatPrecisionFormat.ONE, font: FigureFontProperties=FigureFontProperties.MED):
    '''Attach a text label above each bar in *rects*, displaying its height.
    Parameters:
        rects - the rectangles to plot
        ax - the axes plotting along
        format_val - string specifying millions, billions, percent etc
        totals - total of seperate rectangle values for height
        precision: string formatter: '{:.0f}': none, '{:.1f}': single point, '{:.2f}': double point
        font - changing font size
    Returns: None
    '''
    # iterate length of bar to add sums at proper index
    for i in range(len(bar_info.column_indexes)):
        # get string to place on bar
        formatted_string: str = label_format.getFormattedLabel(bar_info.column_sums[i], precision)
        # annotate all bars
        ax.annotate(formatted_string,
            xy=(bar_info.column_indexes[i]+ bar_info.bar_width / 2, bar_info.column_sums[i]),
            xytext=(0, 3),
            textcoords="offset points", 
            ha="center", va="bottom", fontsize=font.value)
        

# path to data
path2 = os.path.join(os.getcwd(), "tests", "joblib", "summary_df2.joblib")
df = joblib.load(path2) # cc type to money by year
df_service = df[df["CC_Category"]=="Serviceable"]
df_other = df[df["CC_Category"] != "Serviceable"]

fig, ax = plt.subplots() # Figure and Axes
colors = ("#4E64BA", "#FF0000", "#FFFF00", "#00FF00") # colors
formatter = GraphFormat.MILLIONS

service_bar_info: BarContainerInfo = addXYPlot(ax, df_service, tuple((colors[0],)), sub_column_index=0, sub_column_count=2, space=True)
other_bar_info: BarContainerInfo = addXYPlot(ax, df_other, colors[1:], sub_column_index=1, sub_column_count=2, space=True)

autoLabel(ax, service_bar_info, label_format=GraphFormat.MILLIONS, \
    precision=FloatPrecisionFormat.TWO, font=FigureFontProperties.XXSMALL)
autoLabel(ax, other_bar_info, label_format=formatter, \
    precision=FloatPrecisionFormat.TWO, font=FigureFontProperties.XXSMALL)

ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda value, pos: formatter.getFormattedLabel(value, FloatPrecisionFormat.ZERO)))
ax.set_ylabel("Assets ($M)")
ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
plt.xticks(np.arange(len(df_other.columns)-1), list(df_other.iloc[:, 1:].columns), fontsize=FigureFontProperties.XSMALL.value)
plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
plt.tight_layout(rect=[0,0,1,.97])
plt.title("Testing Title")

plt.show()