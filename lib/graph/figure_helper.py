"""
TODO.

Created on 25 Nov 2024

:author: norris14597mil
:copyright: Expeditionary Systems Engineering Division © 2024
:license: BSD 3-Clause
"""

from collections import OrderedDict
import math

import pandas as pd

import numpy as np
import matplotlib.pyplot as plt


################# HELPER METHODS ################################
# module methods for graph creation                             #
# format numbers for user view, return graph colors, add graph  #
#   labels, table objects, etc                                  #
#################################################################
#TODO go through this entire class and fix

class FigureHelper:

    @staticmethod
    def generateSummarizedPlotDataFrame(x_axis_column: str, y_axis_column: str, 
        sum_column: str, seek_df: pd.DataFrame) -> pd.DataFrame:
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
        :return: Summarized DataFrame with new axis alignment.
        :rtype: pd.DataFrame
        """
        # group x and y provided columns into a table with a summarized column
        result_df = seek_df.groupby([y_axis_column, x_axis_column], as_index=False)[sum_column].sum()
        # reorganize table where y and x axis are aligned in a new table
        pivot_df = result_df.pivot(index=y_axis_column, columns=x_axis_column, values=sum_column)
        # add indexes
        pivot_df = pivot_df.reset_index()
        # remove index label
        pivot_df.columns.name = None
        # set any missing values
        pivot_df = pivot_df.fillna(0)
        return pivot_df

    def addThousandSeparators(number):
        ''' adds thousand place comma separators
        Params: int or double
        Returns: string with comma separators '''
        return ("{:,}".format(number))

    #TODO auto calculate millions, billions, etc. separate dollars from value amount of individual count
    def addLegend(plt):
        handles, labels = plt.gca().get_legend_handles_labels()
        by_label = OrderedDict(zip(labels, handles))
        plt.legend(by_label.values(), by_label.keys(), bbox_to_anchor=(1.04,1), loc="upper left")

    def formatMillions(x, pos=None):
        ''' axes format for millions
            data passed by matplotlib.ticker is val
            Args:
                x - (int) value to format
            Kwargs:
                pos - need for ticker formating
            Returns: 
                (str) dollar string formatted
        '''
        divided = int(x / 1_000_000)
        separated = FigureHelper.addThousandSeparators(divided)
        return '$'+separated

    def formatMillionsShortened(x, pos=None):
        ''' axes format for millions
            data passed by matplotlib.ticker is val
            Args:
                x - (int) value to format
            Kwargs:
                pos - need for ticker formating
            Returns: 
                (str) dollar string formatted
        '''
        shortened = '{:.2f}'.format(x / 1_000_000)
        #remove last trailing 0 if present
        if shortened[-1] == '0':
            shortened = shortened[0:3]
        return '$'+shortened

    def formatPercent(x, pos=None):
        ''' axes format for millions
            data passed by matplotlib.ticker is val
            Returns: 
                (str) dollar string formatted
        '''
        return '{:.0f}'.format(x)+"%"

    def autoLabel(rects, ax, format_val=None, totals=None, precision='{:.1f}', font='medium'):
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
        divider = 1_000_000 if format_val == 'millions' else 1_000_000_000 if format_val == 'billions' else 1
        if format_val == 'millions' or format_val == 'billions':
            precursor = '$'
            endcursor = ''
        elif format_val == 'percent':
            precursor = ''
            endcursor = '%'
        else:
            precursor = ''
            endcursor = ''

        index = 0
        for rect in rects:
            height =  list(totals.values())[index] if totals else rect.get_height()

            divided = height/divider
            with_precision = precision.format(divided)
            if precision == '{:.0f}':
                num = int(with_precision)
            else:
                num = float(with_precision)
            with_commas = FigureHelper.addThousandSeparators(num)
            formatted_string = precursor+with_commas+endcursor

            ax.annotate(formatted_string,
                        xy=(rect.get_x() + rect.get_width() / 2, height),
                        xytext=(0, 3),  # 3 points vertical offset
                        textcoords="offset points",
                        ha='center', va='bottom', fontsize=font)
            index += 1


    def getXInitial(category_keys, x_list, initial=0):
        ''' initial values for x axes rectangles
        Params: 
            category_keys: (list) types within each rectangle
            x_list: x axes types
            initial: initial value added to storage
        Returns:
            dict containing dictionary of all categories and x axis alignment
        '''
        category_main = dict() # holds dicts of categories with x axes as keys
        
        for cat in category_keys:
            category_main[cat] = dict()
            for x in x_list:
                category_main[cat][x] = initial

        # add totals for each category
        total_vals = dict()
        for x in x_list:
            sum_ = 0
            for cat, dictionary in category_main.items():
                sum_ += dictionary[x]
            total_vals[x] = sum_
        category_main['totals'] = total_vals

        return category_main

    def addXYPlot(ax, category_x_dict, x_list, colors, ind_x, width=0.8, sub_column_index=0, sub_column_count=1, space=False):
        ''' plot x y values on axes for all data points across x axes for columns containing multiple category types
        Args: 
            ax - (matplotlib.axes._subplots.AxesSubplot) current working axes
            category_x_dict - (dict) categorical data to plot 
                ***must include 'totals'
                key: (str) 
                    category keys for user, breaks down single column (or sub column) values
                    will always include 'totals' key for each columns total value for sum
                    of each column with labeling
                value: (dict)
                    breakdown of each column in a category (key)
                    will ordinarily be by FY or quarter
                    key: (str) FY or quarter ordinarily
                        corresponds directly to x_list defined below
                    value: (float)
            x_list - (list) of each column value along axis containing (str)
                ordinarily stores fiscal year 'FYXX' or quarter
            colors - (list) containing (str)
                hex values for colors
            ind_x - (list) containg (int)
                where each x_list string falls into index
        Kwargs:
            width - (float) specifies width of column
                all subcolumns will be portion of this width
            sub_column_index - (int) index within current sub column. default is 0. 
                must not go beyond sub_column_count - 1
            sub_column_count - (int) how many subcolumns within this specific column. default is 1
        Returns:
            <class 'matplotlib.container.BarContainer'>
            BarContainer object with contain artists up to x_list length
        '''
        def getWidthOffset(w, c, i, s):
            ''' get value to add to bar chart for axes index
            Params:
                w = (int) width
                c - (int) count of total sub columns
                i - (int) index in current sub column up to
                    sub column count - 1
            Returns:
                (float) of precision 2
            '''
            # calculated width offset
            if c % 2 != 0: # odd count
                middle_index = math.floor(c / 2)
            else: #even count
                middle_index = ((c/2) + (c/2-1)) / 2

            # negatie, middle, or positive
            if i > middle_index:
                nmp = 1
            elif i < middle_index:
                nmp = -1
            else:
                nmp = 0

            # half column side * how many sides * reflect which side
            wo = (w / 2) * abs((middle_index - i) / .5) * nmp
            if s and nmp == -1:
                wo -= 0.025
            elif s and nmp == 1:
                wo += 0.025
                
            return wo

        # incorrect sub index specified, should call exit to program
        if sub_column_index > sub_column_count - 1:
            raise IndexError

        #TODO figure out how to make this small for single bars
        if len(x_list) == 1:
            width = 0.3

        # sub column width, make smaller if beyond set column width in width
        width_sub = float('{:.2f}'.format(width / sub_column_count))
        if width_sub * sub_column_count > width:
            width_sub -= 0.01
        #x axes shape, NOTE modify here since ind_x can be altered
        shape = len(ind_x) 
        # update ind_x
        if sub_column_count > 1:
            ind_x = np.arange(len(ind_x)) #split accepts different ind_x
        width_offset = getWidthOffset(width_sub, sub_column_count, sub_column_index, space)
        
        index = 0
        rect_total = None #labeling totals nd array
        for key, value in category_x_dict.items():
            if key == 'totals': #exit if hitting totals key
                break
            
            cat = np.array(list(value.values()), dtype=np.int64) #current primary category
            # sum of lower categories by x for adding height
            bottom_cats = np.zeros(shape=(shape,), dtype=np.int64)
            offset = len(category_x_dict) - 1 #data length: (items for each x axes) ignore totals in dict
            for i in range(index+1, offset): # starting after current category index and stopping before totals
                v_alt = list(list(category_x_dict.values())[i].values())
                bottom_cats += np.array(v_alt, dtype=np.int64)

            ind = list()
            for i in range(len(ind_x)):
                # print('calculated', ind_x[i]+width_offset/sub_column_count+spacer)
                num = float('{:.2f}'.format(ind_x[i]+width_offset))
                ind.append(num)

            # not a single column bar created but for all bars in category type
            if index == 0: # return heights for top of rectangle
                rect_total = ax.bar(ind, cat, width=width_sub, bottom=bottom_cats, color=colors[index], label=key)
            else: #just add axes bar without rectangle height
                ax.bar(ind, cat, width=width_sub, color=colors[index], label=key, bottom=bottom_cats)

            index += 1

        return rect_total

    def addTable(category_x_dict, category_keys, x_list, colors, format_val, precision='{:.1f}'):
        ''' add table to plot
        Params: 
            category_x_dict - category values for plotting
            category_keys - stacked keys
            x_list - x index values
            colors - list of colors
            format_val - string specifying millions, billions, etc
            precision - string formatter: '{}': none, '{:.1f}': single point, '{:.2f}': double point

        Returns: None
        '''
        data_list = list()
        for k, v in category_x_dict.items():
            if k != 'totals':
                data_list.append(list(v.values()))

        divider = 1_000_000 if format_val == 'millions' else 1_000_000_000 if format_val == 'billions' else 1
        if format_val == 'millions' or format_val == 'billions':
            precursor = '$'
            endcursor = ''
        elif format_val == 'percent':
            precursor = ''
            endcursor = '%'
        else:
            precursor = ''
            endcursor = ''

        r = 0
        for row in data_list:
            c = 0
            for val in row:
                divided = val/divider
                with_precision = precision.format(divided)
                if precision == '{:.0f}':
                    num = int(with_precision)
                else:
                    num = float(with_precision)
                with_commas = FigureHelper.addThousandSeparators(num)
                data_list[r][c] = precursor+with_commas+endcursor
                c += 1
            r += 1

        plt.table(cellText=data_list,
                    rowLabels=category_keys,
                    rowColours=colors,
                    rowLoc='center',
                    colLabels=x_list,
                    colLoc='center',
                    cellLoc='center',
                    loc='bottom', bbox=[0.1, -0.45, 0.9, 0.3])


    def removeSeriesNullToList(series: pd.Series):
        '''
        Param: 
            series - pandas.Series that has empty values (null, tab, new line, space, etc)
        Returns:
            list of values without null
        '''

        series = series.dropna() #drop Nan
        list_s = [x.strip() for x in series if x] #turn all empty characters to empty string

        return list_s

    def flattenAllLists(long_list):
        '''
        Param: 
            long_list - mutliple lists in list
        Returns:
            single flattened list of concatenated lists
        '''

        flat_list = [item for sublist in long_list for item in sublist]
        return flat_list