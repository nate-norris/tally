"""
TODO.
################# HELPER METHODS ################################
# module methods for graph creation                             #
# format numbers for user view, return graph colors, add graph  #
#   labels, table objects, etc                                  #
#################################################################

Created on 25 Nov 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""
from __future__ import annotations

from collections import OrderedDict
import math

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from .enum_colors import GraphColors
from ._data_plotresponse import PlotResponse
from ._data_barinfo import BarContainerInfo
from .enum_graphformat import GraphFormat
from .enum_floatprecision import FloatPrecisionFormat
from .enum_fontproperties import FigureFontProperties

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from matplotlib.figure import Figure
    from matplotlib.axes import Axes
    from matplotlib.container import BarContainer
    from matplotlib import pyplot



#TODO go through this entire class and fix

class FigureHelper:

    @staticmethod
    def newPlot(df: pd.DataFrame) -> PlotResponse:
        """ Create needed objects for the provided DataFrame

        :param df: DataFrame where columns will become x axes
        :type df: pd.DataFrame
        :return: response containing needed objects including Figure, Axes
            and indexed axes
        :rtype: PlotResponse
        """
        fig, ax = plt.subplots()
        # list of 0 to n-1 - primary key column count
        #   pop will return
        ind_x: list = list(range(len(df.columns)))
        ind_x.pop()
        # TODO see if you should just set as numpy array to start with
        # ind_x: np.array = np.arange(0, len(ind_x), 1) #split accepts different ind_x
        return PlotResponse(fig, ax, ind_x)

    @staticmethod
    def generateSummarizedPlotDataFrame(x_axis_column: str, y_axis_column: str, 
        sum_column: str, seek_df: pd.DataFrame, column_order: tuple[str]) \
        -> pd.DataFrame:
        """ Generate a summary DataFrame based off the supplied one. Will
        swap axis based off provied ones and gain a summed total of the
        specified column.

        :param x_axis_column: Column name for x axis alignment
        :type x_axis_column: str
        :param y_axis_column: Column name for y axis alignment
        :type y_axis_column: str
        :param sum_column: Column name to generate sum of
        :type sum_column: str
        :param seek_df: Provided DataFrame to generate summary from
        :type seek_df: pd.DataFrame
        :param column_order: ensure columns indexed correctly after pivot by
        ordering to this tuple
        :type colum_order: tuple[str]
        :return: Summarized DataFrame with new axis alignment.
        :rtype: pd.DataFrame
        """
        # group x and y provided columns into a table with a summarized column
        result_df = seek_df.groupby([y_axis_column, x_axis_column], 
            as_index=False)[sum_column].sum()
        # reorganize table where y and x axis are aligned in a new table
        pivot_df = result_df.pivot(index=y_axis_column, columns=x_axis_column, 
            values=sum_column)
        pivot_df = pivot_df.reset_index()
        # remove index label
        pivot_df.columns.name = None
        # set any missing values
        pivot_df = pivot_df.fillna(0)

        # column order wiping so reset
        # temporarily set index so not affected by column reordering
        pivot_df = pivot_df.set_index(y_axis_column)
        # ordered columns present in dataframe
        included_cols = [x for x in column_order if x in pivot_df.columns]
        # reorder columns, those not present are simply ommited
        pivot_df = pivot_df.reindex(columns=included_cols)
        # add indexes
        pivot_df = pivot_df.reset_index()
        
        return pivot_df
    
    @staticmethod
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
        width_offset = FigureHelper._getWidthOffset(width_sub, sub_column_count, sub_column_index, space)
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
        TODO update docstring once confirmed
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
    

    def addTable(min_df: pd.DataFrame, colors: tuple[str], label_format: GraphFormat=GraphFormat.DEFAULT, precision: FloatPrecisionFormat=FloatPrecisionFormat.ONE):
        """ Add a summary table of categorical data to a Figure

        :param min_df: DataFrame minimized to display category data in the table
        :type min_df: pd.DataFrame
        :param colors: colors matching graphed data
        :type colors: tuple[str]
        :param label_format: string formatting to apply to value, defaults to GraphFormat.DEFAULT
        :type label_format: GraphFormat, optional
        :param precision: string formatting for float precision, defaults to FloatPrecisionFormat.ONE
        :type precision: FloatPrecisionFormat, optional
        :raises ValueError: Incorrect rows to colors count
        """
        if min_df.shape[0] != len(colors):
            raise ValueError(f"Colors {colors} does not match the number of rows in the supplied DataFrame.")
        # print(min_df)
        rows_category = min_df.iloc[:, 0].tolist()
        columns_after_category = min_df.columns[1:].tolist()

        # copy of just values without category rows
        table_df = min_df.drop(min_df.columns[0], axis=1).copy()
        # apply formatting
        table_df = table_df.apply(lambda row: row.apply(lambda x: label_format.getFormattedLabel(x, precision)), axis=1)
        print('table df --------------')
        print(table_df)
        plt.table(cellText=table_df.values,
                    rowLabels=rows_category,
                    rowColours=colors,
                    rowLoc="center",
                    colLabels=columns_after_category,
                    colLoc="center",
                    cellLoc="center",
                    loc='bottom', bbox=[0.1, -0.45, 0.9, 0.3])
        
    def addNoRepeatLegend(plt: pyplot):
        """ Ensure no repeats on the current matplotlib.pyplot legend
        TODO think this needs ironing out.... try on legend that definitely will have repeats

        :param plt: The pyplot object handling legend creation
        :type plt: pyplot
        """
        handles, labels = plt.gca().get_legend_handles_labels()
        by_label = OrderedDict(zip(labels, handles))
        plt.legend(by_label.values(), by_label.keys(), bbox_to_anchor=(1.04,1), loc="upper left")


    ################################TODO working below

    # def addTableOrig(category_x_dict, category_keys, x_list, colors, format_val, precision='{:.1f}'):
    #     ''' add table to plot
    #     Params: 
    #         category_x_dict - category values for plotting
    #         category_keys - stacked keys
    #         x_list - x index values
    #         colors - list of colors
    #         format_val - string specifying millions, billions, etc
    #         precision - string formatter: '{}': none, '{:.1f}': single point, '{:.2f}': double point

    #     Returns: None
    #     '''
    #     data_list = list()
    #     for k, v in category_x_dict.items():
    #         if k != 'totals':
    #             data_list.append(list(v.values()))

    #     divider = 1_000_000 if format_val == 'millions' else 1_000_000_000 if format_val == 'billions' else 1
    #     if format_val == 'millions' or format_val == 'billions':
    #         precursor = '$'
    #         endcursor = ''
    #     elif format_val == 'percent':
    #         precursor = ''
    #         endcursor = '%'
    #     else:
    #         precursor = ''
    #         endcursor = ''

    #     r = 0
    #     for row in data_list:
    #         c = 0
    #         for val in row:
    #             divided = val/divider
    #             with_precision = precision.format(divided)
    #             if precision == '{:.0f}':
    #                 num = int(with_precision)
    #             else:
    #                 num = float(with_precision)
    #             with_commas = FigureHelper.addThousandSeparators(num)
    #             data_list[r][c] = precursor+with_commas+endcursor
    #             c += 1
    #         r += 1

    #     plt.table(cellText=data_list,
    #                 rowLabels=category_keys,
    #                 rowColours=colors,
    #                 rowLoc='center',
    #                 colLabels=x_list,
    #                 colLoc='center',
    #                 cellLoc='center',
    #                 loc='bottom', bbox=[0.1, -0.45, 0.9, 0.3])
    
#     def addXYPlotOrig(ax, category_x_dict, x_list, colors, ind_x, width=0.8, sub_column_index=0, sub_column_count=1, space=False):
#         ''' plot x y values on axes for all data points across x axes for columns containing multiple category types
#         Args: 
#             ax - (matplotlib.axes._subplots.AxesSubplot) current working axes
#             category_x_dict - (dict) categorical data to plot 
#                 ***must include 'totals'
#                 key: (str) 
#                     category keys for user, breaks down single column (or sub column) values
#                     will always include 'totals' key for each columns total value for sum
#                     of each column with labeling
#                 value: (dict)
#                     breakdown of each column in a category (key)
#                     will ordinarily be by FY or quarter
#                     key: (str) FY or quarter ordinarily
#                         corresponds directly to x_list defined below
#                     value: (float)
#             x_list - (list) of each column value along axis containing (str)
#                 ordinarily stores fiscal year 'FYXX' or quarter
#             colors - (list) containing (str)
#                 hex values for colors
#             ind_x - (list) containg (int)
#                 where each x_list string falls into index
#         Kwargs:
#             width - (float) specifies width of column
#                 all subcolumns will be portion of this width
#             sub_column_index - (int) index within current sub column. default is 0. 
#                 must not go beyond sub_column_count - 1
#             sub_column_count - (int) how many subcolumns within this specific column. default is 1
#         Returns:
#             <class 'matplotlib.container.BarContainer'>
#             BarContainer object with contain artists up to x_list length
#         '''
#         def getWidthOffsetOld(w, c, i, s):
#             ''' get value to add to bar chart for axes index
#             Params:
#                 w = (int) width
#                 c - (int) count of total sub columns
#                 i - (int) index in current sub column up to
#                     sub column count - 1
#             Returns:
#                 (float) of precision 2
#             '''
#             # calculated width offset
#             if c % 2 != 0: # odd count
#                 middle_index = math.floor(c / 2)
#             else: #even count
#                 middle_index = ((c/2) + (c/2-1)) / 2

#             # negatie, middle, or positive
#             if i > middle_index:
#                 nmp = 1
#             elif i < middle_index:
#                 nmp = -1
#             else:
#                 nmp = 0

#             # half column side * how many sides * reflect which side
#             wo = (w / 2) * abs((middle_index - i) / .5) * nmp
#             if s and nmp == -1:
#                 wo -= 0.025
#             elif s and nmp == 1:
#                 wo += 0.025
                
#             return wo

#         # incorrect sub index specified, should call exit to program
#         if sub_column_index > sub_column_count - 1:
#             raise IndexError

#         #TODO figure out how to make this small for single bars
#         if len(x_list) == 1:
#             width = 0.3

#         # sub column width, make smaller if beyond set column width in width
#         width_sub = float('{:.2f}'.format(width / sub_column_count))
#         if width_sub * sub_column_count > width:
#             width_sub -= 0.01
#         #x axes shape, NOTE modify here since ind_x can be altered
#         shape = len(ind_x) 
#         # update ind_x
#         if sub_column_count > 1:
#             ind_x = np.arange(len(ind_x)) #split accepts different ind_x
#         width_offset = getWidthOffsetOld(width_sub, sub_column_count, sub_column_index, space)
        
#         index = 0
#         rect_total = None #labeling totals nd array
#         for key, value in category_x_dict.items():
#             if key == 'totals': #exit if hitting totals key
#                 break
            
#             cat = np.array(list(value.values()), dtype=np.int64) #current primary category
#             # sum of lower categories by x for adding height
#             bottom_cats = np.zeros(shape=(shape,), dtype=np.int64)
#             offset = len(category_x_dict) - 1 #data length: (items for each x axes) ignore totals in dict
#             for i in range(index+1, offset): # starting after current category index and stopping before totals
#                 v_alt = list(list(category_x_dict.values())[i].values())
#                 bottom_cats += np.array(v_alt, dtype=np.int64)

#             ind = list()
#             for i in range(len(ind_x)):
#                 # print('calculated', ind_x[i]+width_offset/sub_column_count+spacer)
#                 num = float('{:.2f}'.format(ind_x[i]+width_offset))
#                 ind.append(num)

#             # not a single column bar created but for all bars in category type
#             if index == 0: # return heights for top of rectangle
#                 rect_total = ax.bar(ind, cat, width=width_sub, bottom=bottom_cats, color=colors[index], label=key)
#             else: #just add axes bar without rectangle height
#                 ax.bar(ind, cat, width=width_sub, color=colors[index], label=key, bottom=bottom_cats)

#             index += 1

#         return rect_total
    
    
#     @staticmethod
#     def generateFigure(df: pd.DataFrame) -> Figure:
#         # matplotlib.figure.Figure and matplotlib.axes.Axes objects
#         fig, ax = plt.subplots()

#         ind_x: list = list(range(len(df.columns))) # indexes for each column
#         colors: tuple = GraphColors.getColors(df.shape[0]) # colors for each unique row

#         # ax.bar(index, heights_list, width=0.8, bottom=)



# #         Year              FY/CY23        FY14        FY15        FY16
# # CC_Category
# # Inspection            NaN   484848.16         NaN         NaN
# # Maintenance           NaN  1779578.57 23476301.43 12548326.04
# # Serviceable   33577044.44 20952372.21 19509364.45 36775851.22
# # Unserviceable  2223651.92  3075318.28 78245602.56  2433209.52


#         return None

        
# #         fig, ax = plt.subplots()
# #         ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
# #         rect_total = fh.addXYPlot(ax, reclassTypes, x_list, colors, ind_x)
# #         fh.autoLabel(rect_total, ax, format_val=Reclass.FORMAT, totals=reclassTypes['totals'], precision=Reclass.PRECISION)#assign height labels to top rectangles
            
# #         ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatMillions))
# #         ax.set_ylabel(Reclass.Y_TITLE)
# #         ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
# #         plt.xticks(ind_x, x_list)
# #         plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
# #         plt.tight_layout(rect=[0,0,1,.97])
# #         plt.title(header[1])

# #         return (fig, header, {'': output_df})


#     def addThousandSeparators(number):
#         ''' adds thousand place comma separators
#         Params: int or double
#         Returns: string with comma separators '''
#         return ("{:,}".format(number))

#     #TODO auto calculate millions, billions, etc. separate dollars from value amount of individual count


#     def formatMillions(x, pos=None):
#         ''' axes format for millions
#             data passed by matplotlib.ticker is val
#             Args:
#                 x - (int) value to format
#             Kwargs:
#                 pos - need for ticker formating
#             Returns: 
#                 (str) dollar string formatted
#         '''
#         divided = int(x / 1_000_000)
#         separated = FigureHelper.addThousandSeparators(divided)
#         return '$'+separated

#     def formatMillionsShortened(x, pos=None):
#         ''' axes format for millions
#             data passed by matplotlib.ticker is val
#             Args:
#                 x - (int) value to format
#             Kwargs:
#                 pos - need for ticker formating
#             Returns: 
#                 (str) dollar string formatted
#         '''
#         shortened = '{:.2f}'.format(x / 1_000_000)
#         #remove last trailing 0 if present
#         if shortened[-1] == '0':
#             shortened = shortened[0:3]
#         return '$'+shortened

#     def formatPercent(x, pos=None):
#         ''' axes format for millions
#             data passed by matplotlib.ticker is val
#             Returns: 
#                 (str) dollar string formatted
#         '''
#         return '{:.0f}'.format(x)+"%"

#     def autoLabel(rects, ax, format_val=None, totals=None, precision='{:.1f}', font='medium'):
#         '''Attach a text label above each bar in *rects*, displaying its height.
#         Parameters:
#             rects - the rectangles to plot
#             ax - the axes plotting along
#             format_val - string specifying millions, billions, percent etc
#             totals - total of seperate rectangle values for height
#             precision: string formatter: '{:.0f}': none, '{:.1f}': single point, '{:.2f}': double point
#             font - changing font size
#         Returns: None
#         '''
#         divider = 1_000_000 if format_val == 'millions' else 1_000_000_000 if format_val == 'billions' else 1
#         if format_val == 'millions' or format_val == 'billions':
#             precursor = '$'
#             endcursor = ''
#         elif format_val == 'percent':
#             precursor = ''
#             endcursor = '%'
#         else:
#             precursor = ''
#             endcursor = ''

#         index = 0
#         for rect in rects:
#             height =  list(totals.values())[index] if totals else rect.get_height()

#             divided = height/divider
#             with_precision = precision.format(divided)
#             if precision == '{:.0f}':
#                 num = int(with_precision)
#             else:
#                 num = float(with_precision)
#             with_commas = FigureHelper.addThousandSeparators(num)
#             formatted_string = precursor+with_commas+endcursor

#             ax.annotate(formatted_string,
#                         xy=(rect.get_x() + rect.get_width() / 2, height),
#                         xytext=(0, 3),  # 3 points vertical offset
#                         textcoords="offset points",
#                         ha='center', va='bottom', fontsize=font)
#             index += 1


#     def getXInitial(category_keys, x_list, initial=0):
#         ''' initial values for x axes rectangles
#         Params: 
#             category_keys: (list) types within each rectangle
#             x_list: x axes types
#             initial: initial value added to storage
#         Returns:
#             dict containing dictionary of all categories and x axis alignment
#         '''
#         raise NotImplementedError
#         #TODO remove
#         category_main = dict() # holds dicts of categories with x axes as keys
        
#         for cat in category_keys:
#             category_main[cat] = dict()
#             for x in x_list:
#                 category_main[cat][x] = initial

#         # add totals for each category
#         total_vals = dict()
#         for x in x_list:
#             sum_ = 0
#             for cat, dictionary in category_main.items():
#                 sum_ += dictionary[x]
#             total_vals[x] = sum_
#         category_main['totals'] = total_vals

#         return category_main






#     def removeSeriesNullToList(series: pd.Series):
#         '''
#         Param: 
#             series - pandas.Series that has empty values (null, tab, new line, space, etc)
#         Returns:
#             list of values without null
#         '''

#         series = series.dropna() #drop Nan
#         list_s = [x.strip() for x in series if x] #turn all empty characters to empty string

#         return list_s

#     def flattenAllLists(long_list):
#         '''
#         Param: 
#             long_list - mutliple lists in list
#         Returns:
#             single flattened list of concatenated lists
#         '''

#         flat_list = [item for sublist in long_list for item in sublist]
#         return flat_list