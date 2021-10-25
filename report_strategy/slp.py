from collections import OrderedDict

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.patches import Patch

from report_strategy._abstract_report import AbsReportStrategy
import report_strategy._figure_helper as fh

######### SLP / Ro METRICS ####################################################
# The following report strategies generate reports for SLP and Ro             #
# They include all SLP decisions and their affect on serviceable and total    #
#       assets                                                                #
###############################################################################


class SLP(object):
    ###########################################################################
    # standard setup for SLP reports                                          #
    ###########################################################################

    FORMAT = 'millions'
    PRECISION = '{:.1f}'
    Y_TITLE = 'Value of Assets Affected ($M)'

    def __init__(self):
        self._data = {'FY':list(), 'SLP_Evaluation':list(), 'DODIC':list(), \
            'Unit_Cost':list(), 'Total_Assets_Evaluated':list(), \
            'Serviceable_Assets_Evaluated':list(), 'Total_Cost':list()}

    def appendData(self, year, evaluation, dodic, dodic_cost, cost, serviceable=None, total=None):
        ''' append data for SLP supporting data output
        Args:
            year - (str) of 'FYXX' for fiscal year
            evaluation - (str) Establish, Extend, Reduce, etc..
            dodic - (str)
            dodic_cost - ()
            cost - (float) calculated cost
        Kwargs:
            serviceable - ()
            total - ()
        '''
        self._data['FY'].append(year)
        self._data['SLP_Evaluation'].append(evaluation)
        self._data['DODIC'].append(dodic)
        self._data['Unit_Cost'].append(dodic_cost)
        self._data['Total_Cost'].append(cost)

        if serviceable is not None:
            self._data['Serviceable_Assets_Evaluated'].append(serviceable)
        if total is not None:
            self._data['Total_Assets_Evaluated'].append(total)

    def delServiceableAssets(self):
        del self._data['Serviceable_Assets_Evaluated']

    def delTotalAssets(self):
        del self._data['Total_Assets_Evaluated']

    @property
    def data(self):
        return self._data


class SLPDecisionStrategy(AbsReportStrategy):
    ###########################################################################
    # SLP decisions pie chart                                                 #
    # Decisions include establish, extend, reduce, retain, revoke,            #
    #       and inconclusive                                                  #
    # Decisions without a value are removed from the chart                    #
    ###########################################################################

    def generate(self, id_, mm, mp, header, x_list):

        colors = fh.getColorsList(6)

        # FY, SLP Decision, Report ID, 
        output = {'FY':list(), 'SLP_Evaluation':list(), 'Report_ID':list()}
        # slp_dict = {'Establish': 0, 'Extend': 0, 'Retain': 0, 'Reduce': 0, 'Revoke': 0, 'Inconclusive': 0, 'N/A': 0}
        slp_dict = {'Establish': 0, 'Extend': 0, 'Retain': 0, 'Reduce': 0, 'Revoke': 0, 'Inconclusive': 0}
        slp_explode = {'Establish': 0.1, 'Extend': 0.1, 'Retain': 0, 'Reduce': 0, 'Revoke': 0, 'Inconclusive': 0}
        for fy in x_list:
            df = mm.indv[mm.indv['FY2_indv'] == fy] #dataframe at fiscal year

            
            #output data for reference
            #TODO modify if wanting to see reports not using SLP
            for _, v in df.iterrows():
                if not pd.isnull(v['SLP_Evaluation']): #not empty evaluation
                    evaluation = v['SLP_Evaluation']
                else:
                    evaluation = 'N/A'

                output['FY'].append(fy)
                output['SLP_Evaluation'].append(evaluation)
                output['Report_ID'].append(v['ID_indv'])

            #pie chart data
            slp = df['SLP_Evaluation'].value_counts(dropna=False) #slp decisions breakdown at FY
            for i, v in slp.iteritems(): #sum up slp decisions
                if not isinstance(i, float): #not NA
                    slp_dict[i] += int(v)

        #find empty categories and remove them
        del_keys = list()
        for k in slp_dict.keys():
            if slp_dict[k] == 0:
                del_keys.append(k)
        for index in del_keys:
            del slp_dict[index] #remove category data
            del slp_explode[index] #remove explosion in pie index

        labels = list(slp_dict.keys())
        sizes = list(slp_dict.values())
        explode = list(slp_explode.values()) #explode specific pie slices
        fig, ax = plt.subplots()
        ax.pie(sizes, explode=explode, labels=labels, autopct='%1.1f%%', colors=colors, shadow=True, startangle=90)
        ax.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.

        #set title
        title = header[1]
        fy1, fy2 = x_list[0], x_list[len(x_list)-1]
        if  fy1 == fy2: 
            title += ': '+fy1 #single fy
        else:
            title += ': '+fy1+' - '+fy2 #range added to title
        ax.set_title(title)

        output_df = pd.DataFrame(output, columns=output.keys())
        output_df = output_df.sort_values(by=['FY', 'SLP_Evaluation'])

        return (fig, header,  {'':output_df})


class SLPAllServiceableValueStrategy(AbsReportStrategy, SLP):
    ###########################################################################
    # SLP decisions (establish, extend, retain, reduce, revoke, inconclusive) #
    #       and the value of serviceable assets affected by those decisions   #
    # The value is calculated as the assets * the unit cost, this is          #
    #       different from procurement deferment                              #
    ###########################################################################
    def generate(self, id_, mm, mp, header, x_list):

        colors = fh.getColorsList(6)
        #keep separate from totals
        category_keys = ['Establish', 'Extend', 'Retain', 'Reduce', 'Revoke', 'Inconclusive']
        slp_types = fh.getXInitial(category_keys, x_list, initial=0) #totals added and initial value

        slp = SLP()
        slp.delTotalAssets()

        for _, v in mm.indv.iterrows():
            year = v['FY2_indv']
            if year not in x_list:
                continue
            evaluation = v['SLP_Evaluation'] #can be nan, N/A returns nan

            #add value of correct type to correct year
            if not pd.isnull(evaluation) and not pd.isnull(v['Cost_indv']): #if cost and SLP decision available
                value = v['Serviceable_Assets'] * v['Cost_indv'] 
                slp_types[evaluation][year] += value
                slp_types['totals'][year] += value

                slp.appendData(year, evaluation, v['DODIC'], v['Cost_indv'], \
                    value, serviceable=v['Serviceable_Assets'])
        

        fig, ax = plt.subplots()
        ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
        rect1 = fh.addXYPlot(ax, slp_types, x_list, colors, ind_x)

        fh.autoLabel(rect1, ax, format_val=SLP.FORMAT, totals=slp_types['totals'], \
            precision=SLP.PRECISION)#assign height labels to top rectangles
        fh.addTable(slp_types, category_keys, x_list, colors, SLP.FORMAT, precision=SLP.PRECISION) #table creation

        # ax.set
        plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
        plt.tight_layout(rect=[0.05,0,1,.97])
        plt.subplots_adjust(bottom=0.3)
        # plt.title(header[1], size=16, y=1.2) #dissapeared title
        plt.title(header[1])
        plt.xticks(ind_x, x_list)
        ax.set_ylabel(SLP.Y_TITLE)
        ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatMillions))

        output_df = pd.DataFrame(slp.data, columns=slp.data.keys())
        output_df = output_df.sort_values(by=['FY', 'SLP_Evaluation', 'DODIC'])

        return (fig, header, {'':output_df})


class SLPAllTotalValueStrategy(AbsReportStrategy, SLP):
    ###########################################################################
    # SLP decisions (establish, extend, retain, reduce, revoke, inconclusive) #
    #       and the value of total assets affected by those decisions         #
    # The value is calculated as the assets * the unit cost, this is          #
    #       different from procurement deferment                              #
    ###########################################################################
    def generate(self, id_, mm, mp, header, x_list):

        colors = fh.getColorsList(6)
        category_keys = ['Establish', 'Extend', 'Retain', 'Reduce', 'Revoke', 'Inconclusive']
        slp_types = fh.getXInitial(category_keys, x_list, initial=0)

        slp = SLP()
        slp.delServiceableAssets()
    
        for _, v in mm.indv.iterrows():
            year = v['FY2_indv']
            if year not in x_list:
                continue
            evaluation = v['SLP_Evaluation'] #can be nan, checked below for value
            
            if not pd.isnull(evaluation) and not pd.isnull(v['Cost_indv']):
                value = v['Total_Assets'] * v['Cost_indv'] 
                slp_types[evaluation][year] += value
                slp_types['totals'][year] += value

                slp.appendData(year, evaluation, v['DODIC'], v['Cost_indv'], \
                    value, total=v['Total_Assets'])

        fig, ax = plt.subplots()
        ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
        rect1 = fh.addXYPlot(ax, slp_types, x_list, colors, ind_x)

        fh.autoLabel(rect1, ax, format_val=SLP.FORMAT, totals=slp_types['totals'], \
            precision=SLP.PRECISION)#assign height labels to top rectangles
        fh.addTable(slp_types, category_keys, x_list, colors, SLP.FORMAT, precision=SLP.PRECISION) #table creation

        plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
        plt.tight_layout(rect=[0.05,0,1,.97])
        plt.subplots_adjust(bottom=0.3)
        plt.title(header[1])
        plt.xticks(ind_x, x_list)
        ax.set_ylabel(SLP.Y_TITLE)
        ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatMillions))

        output_df = pd.DataFrame(slp.data, columns=slp.data.keys())
        output_df = output_df.sort_values(by=['FY', 'SLP_Evaluation', 'DODIC'])

        return (fig, header, {'': output_df})


class SLPAllServiceableVsTotalValueStrategy(AbsReportStrategy, SLP):
    ###########################################################################
    # SLP decisions (establish, extend, retain, reduce, revoke, inconclusive) #
    #       and the value of serviceable vs total assets affected by          #
    #       those decisions                                                   #
    # The value is calculated as the assets * the unit cost, this is          #
    #       different from procurement deferment                              #
    # No table breakdown is included                                          #
    ###########################################################################
    def generate(self, id_, mm, mp, header, x_list):

        colors = fh.getColorsList(6)

        category_keys = ['Establish', 'Extend', 'Retain', 'Reduce', 'Revoke', 'Inconclusive']
        slp_serviceable_types = fh.getXInitial(category_keys, x_list, initial=0)
        slp_total_types = fh.getXInitial(category_keys, x_list, initial=0)

        slp = SLP()
        for _, v in mm.indv.iterrows():
            year = v['FY2_indv']
            if year not in x_list:
                continue
            evaluation = v['SLP_Evaluation'] #can be nan, checked below for value
            
            #add value of correct type to correct year
            if not pd.isnull(evaluation) and not pd.isnull(v['Cost_indv']):
                value1 = v['Serviceable_Assets'] * v['Cost_indv']
                value2 = v['Total_Assets'] * v['Cost_indv']
                slp_serviceable_types[evaluation][year] += value1
                slp_serviceable_types['totals'][year] += value1
                slp_total_types[evaluation][year] += value2
                slp_total_types['totals'][year] += value2

                slp.appendData(year, evaluation, v['DODIC'], v['Cost_indv'], \
                    v['Cost_indv'], serviceable=v['Serviceable_Assets'], total=v['Total_Assets'])

        fig, ax = plt.subplots()
        ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
        width = 0.7
        rect1 = fh.addXYPlot(ax, slp_serviceable_types, x_list, colors, ind_x, width=width, \
            sub_column_index=0, sub_column_count=2, space=True)
        rect2 = fh.addXYPlot(ax, slp_total_types, x_list, colors, ind_x, width=width, \
            sub_column_index=1, sub_column_count=2, space=True)

        fh.autoLabel(rect1, ax, format_val=SLP.FORMAT, totals=slp_serviceable_types['totals'], \
            precision=SLP.PRECISION, font='x-small')#assign height labels to top rectangles
        fh.autoLabel(rect2, ax, format_val=SLP.FORMAT, totals=slp_total_types['totals'], \
            precision=SLP.PRECISION, font='x-small')#assign height labels to top rectangles
       
        plt.subplots_adjust(bottom=0.3)
        plt.xticks(ind_x, x_list)
        ax.set_ylabel(SLP.Y_TITLE)
        ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatMillions))
        plt.title(header[1])
        #format legend no repeats
        handles, labels = plt.gca().get_legend_handles_labels()
        by_label = OrderedDict(zip(labels, handles))
        plt.legend(by_label.values(), by_label.keys(), bbox_to_anchor=(1.04,1), loc="upper left")
        plt.tight_layout(rect=[0,0,1,.97])

        output_df = pd.DataFrame(slp.data, columns=slp.data.keys())
        output_df = output_df.sort_values(by=['FY', 'SLP_Evaluation', 'DODIC'])

        return (fig, header, {'': output_df})

class SLPProcurementDefermentOriginalStrategy(AbsReportStrategy, SLP):
    ###########################################################################
    # SLP decisions (establish and extend) and the value of deferred          #
    #       procurement cost saved to PM Ammo by ammo identification          #
    #                                                                         #
    # The procurement value is calculated as follows...                       #
    #                                                                         #
    # [unit_cost_at_time_of_report] * [serviceable_assets]                    #
    ###########################################################################

    def generate(self, id_, mm, mp, header, x_list):
        colors = fh.getColorsList(2)
        category_keys = ['Establish', 'Extend']
        slp_types = fh.getXInitial(category_keys, x_list, initial=0)

        slp = SLP()
        slp.delTotalAssets() # not needed

        for _, v in mm.indv.iterrows():
            
            # determine correct row
            year = v['FY2_indv']
            evaluation = v['SLP_Evaluation'] #can be nan, checked below for value
            if evaluation not in category_keys or year not in x_list:
                continue #next row if not looking at establish, extend, or included FYs

            #add value of correct type to correct year
            unit_cost = v['Cost_indv']
            if not pd.isnull(evaluation) and not pd.isnull(unit_cost): #

                #ADDED BELOW
                calculated = unit_cost * v['Serviceable_Assets']

                #ADDED 
                slp_types[evaluation][year] += calculated
                slp_types['totals'][year] += calculated

                slp.appendData(year, evaluation, v['DODIC'], v['Cost_indv'], \
                    calculated, serviceable=v['Serviceable_Assets'])
        
        fig, ax = plt.subplots()
        ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
        rect1 = fh.addXYPlot(ax, slp_types, x_list, colors, ind_x)

        fh.autoLabel(rect1, ax, format_val=SLP.FORMAT, totals=slp_types['totals'], precision=SLP.PRECISION)#assign height labels to top rectangles
        fh.addTable(slp_types, category_keys, x_list, colors, SLP.FORMAT, precision=SLP.PRECISION) #table creation

        plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
        plt.tight_layout(rect=[0.05,0,1,.97])
        plt.subplots_adjust(bottom=0.3)
        plt.title(header[1])
        plt.xticks(ind_x, x_list)
        ax.set_ylabel(SLP.Y_TITLE)
        ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatMillions))

        output_df = pd.DataFrame(slp.data, columns=slp.data.keys())
        output_df = output_df.sort_values(by=['FY', 'SLP_Evaluation', 'DODIC'])

        return (fig, header, {'': output_df})

class SLPProcurementDefermentYearExtensionStrategy(AbsReportStrategy, SLP):
    ###########################################################################
    # SLP decisions (establish and extend) and the value of deferred          #
    #       procurement cost saved to PM Ammo by ammo identification          #
    #                                                                         #
    # The procurement value is calculated as follows...                       #
    #                                                                         #
    # [unit_cost_at_time_of_report] / [SLP_prior] * [serviceable_assets] *    #
    #       ([SLP_current] - [SLP_prior])                                     #
    # equates to .....                                                        #
    # [current_cost_per_year_for_DODIC] * [assets_affected]                   #
    #       * (years_of_extension)                                            #
    ###########################################################################

    def generate(self, id_, mm, mp, header, x_list):
        colors = fh.getColorsList(2)
        
        category_keys = ['Establish', 'Extend']
        slp_types = fh.getXInitial(category_keys, x_list, initial=0)

        slp = SLP()
        slp.delTotalAssets()
        slp.data['SLP_old'] = list()
        slp.data['SLP_new'] = list()
        # add calculated value for cost here

        for _, v in mm.indv.iterrows():
            
            # determine correct row
            year = v['FY2_indv']
            evaluation = v['SLP_Evaluation'] #can be nan, checked below for value
            if evaluation not in category_keys or year not in x_list:
                continue #next row if not looking at establish, extend, or included FYs

            #add value of correct type to correct year
            unit_cost = v['Cost_indv']
            if not pd.isnull(evaluation) and not pd.isnull(unit_cost): #

                #ADDED BELOW
                slp_new = v['SLP']
                assets = v['Serviceable_Assets']
                if evaluation == 'Extend':
                    slp_old = v['SLP_Initial']
                    calculated = (unit_cost/slp_old) * (slp_new-slp_old) \
                        * assets
                else:
                    slp_old = None
                    calculated = unit_cost * assets

                #ADDED 
                slp_types[evaluation][year] += calculated
                slp_types['totals'][year] += calculated

                slp.appendData(year, evaluation, v['DODIC'], v['Cost_indv'], \
                    calculated, serviceable=v['Serviceable_Assets'])
                slp.data['SLP_old'].append(slp_old)
                slp.data['SLP_new'].append(slp_new)
        
        fig, ax = plt.subplots()
        ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
        rect1 = fh.addXYPlot(ax, slp_types, x_list, colors, ind_x)

        fh.autoLabel(rect1, ax, format_val=SLP.FORMAT, totals=slp_types['totals'], precision=SLP.PRECISION)#assign height labels to top rectangles
        fh.addTable(slp_types, category_keys, x_list, colors, SLP.FORMAT, precision=SLP.PRECISION) #table creation

        # display funding by FY
        funding_y_lim = ax.get_ylim()[1] + ax.get_ylim()[1] * .1 #placement of funding
        funding_by_fy_dict = mp.getFundingByFy(x_list) #fy:funding dollars
        # annotate labels
        for i, v in enumerate(funding_by_fy_dict.items()):
            plt.annotate(fh.formatMillionsShortened(v[1]), (i, funding_y_lim), \
                textcoords='offset points', xytext=(0,0), ha='center', \
                backgroundcolor='white', bbox={'facecolor':'white', \
                'edgecolor':'black', 'boxstyle':'round'})

        # add funding to legend
        handles, labels = plt.gca().get_legend_handles_labels()
        funding_box = Patch(facecolor='white', edgecolor='black')
        handles.append(funding_box)
        labels.append('Funding')
        by_label = OrderedDict(zip(labels, handles))
        plt.legend(by_label.values(), by_label.keys(), bbox_to_anchor=(1.04,1), loc="upper left")

        plt.tight_layout(rect=[0.05,0,1,.97])
        plt.subplots_adjust(bottom=0.3)
        plt.title(header[1])
        plt.xticks(ind_x, x_list)
        ax.set_ylabel(SLP.Y_TITLE)
        # extra padding added for funding
        ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.17+ax.get_ylim()[1]))
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatMillions))

        output_df = pd.DataFrame(slp.data, columns=slp.data.keys())
        output_df = output_df.sort_values(by=['FY', 'SLP_Evaluation', 'DODIC'])

        return (fig, header, {'': output_df})


class SLPProcurementDefermentOffAssetsStrategy(AbsReportStrategy, SLP):
    #############################################################################
    # SLP decision (establish and extend) and the value of deferred             #
    #       procurement cost saved to PM Ammo by applying slp                   #
    #                                                                           #
    # The procurement value is calculated as follows...                         #
    #                                                                           #
    # YOU HAVE ASSETS WITH NO PREVIOUS SLP (Establish)							#
	# for assets whose age < slp:												#
	# 	saved = (unit_cost / age) * (slp - age) * specific_assets				#
	# for assets whose age >= slp:												#
	# 	no calculation # these assets will be lost								#
	#																			#
	#																			#
	# YOU HAVE ASSETS WITH PREVIOUS SLP (Extend)								#
	# for assets whose age is <= than previous slp:								#
	#	old slp used for cost per year 											#
	# 	saved = (unit_cost / old_slp) * (slp_new - slp_old) * specific_assets 	#
	# for assets whose age is > slp_old and <= slp_new: 						#
	# 	(assets would have dropped off had extend not occured)					#
	# 	saved = specific_assets * unit_cost										#
	# for assets whose age is > slp_new:										#
	# 	no calculation # these assets will be lost								#
	#																			#
    #############################################################################

    def generate(self, id_, mm, mp, header, x_list):
        colors = fh.getColorsList(2)
        category_keys = ['Establish', 'Extend']
        slp_types = fh.getXInitial(category_keys, x_list, initial=0)

        # data display
        slp = SLP()
        # not viewing serviceable and total assets only specific calculated
        slp.delServiceableAssets()
        slp.delTotalAssets()
        slp.data['SLP_old'] = list()
        slp.data['SLP_new'] = list()
   
        # add calculated value for cost here
        for _, v in mm.indv.iterrows():
            
            # determine correct row
            year = v['FY2_indv']
            evaluation = v['SLP_Evaluation'] #can be nan, checked below for value
            if evaluation not in category_keys or year not in x_list:
                continue #next row if not looking at establish, extend, or included FYs

            #add value of correct type to correct year
            calculated = v['SLP_Saved']
            if not pd.isnull(evaluation) and not pd.isnull(calculated):
                #ADDED 
                slp_types[evaluation][year] += calculated
                slp_types['totals'][year] += calculated

                slp.appendData(year, evaluation, v['DODIC'], v['Cost_indv'], \
                   calculated)
                slp.data['SLP_old'].append(v['SLP_Initial'])
                slp.data['SLP_new'].append(v['SLP'])

        
        fig, ax = plt.subplots()
        ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
        rect1 = fh.addXYPlot(ax, slp_types, x_list, colors, ind_x)

        fh.autoLabel(rect1, ax, format_val=SLP.FORMAT, totals=slp_types['totals'], precision=SLP.PRECISION)#assign height labels to top rectangles
        fh.addTable(slp_types, category_keys, x_list, colors, SLP.FORMAT, precision=SLP.PRECISION) #table creation


        # display funding by FY
        funding_y_lim = ax.get_ylim()[1] + ax.get_ylim()[1] * .1 #placement of funding
        funding_by_fy_dict = mp.getFundingByFy(x_list) #fy:funding dollars
        # annotate labels
        for i, v in enumerate(funding_by_fy_dict.items()):
            plt.annotate(fh.formatMillionsShortened(v[1]), (i, funding_y_lim), \
                textcoords='offset points', xytext=(0,0), ha='center', \
                backgroundcolor='white', bbox={'facecolor':'white', \
                'edgecolor':'black', 'boxstyle':'round'})

        # add funding to legend
        handles, labels = plt.gca().get_legend_handles_labels()
        funding_box = Patch(facecolor='white', edgecolor='black')
        handles.append(funding_box)
        labels.append('Funding')
        by_label = OrderedDict(zip(labels, handles))
        plt.legend(by_label.values(), by_label.keys(), bbox_to_anchor=(1.04,1), loc="upper left")


        plt.tight_layout(rect=[0.05,0,1,.97])
        plt.subplots_adjust(bottom=0.3)
        plt.title(header[1])
        plt.xticks(ind_x, x_list)
        ax.set_ylabel(SLP.Y_TITLE)
        ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.17+ax.get_ylim()[1]))
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatMillions))

        output_df = pd.DataFrame(slp.data, columns=slp.data.keys())
        output_df = output_df.sort_values(by=['FY', 'SLP_Evaluation', 'DODIC'])

        return (fig, header, {'': output_df})


class SLPIdentifiedUnhealthyStrategy(AbsReportStrategy, SLP):
    ''' generate SLP returned value for procurement deferment: establish and extend '''

    def generate(self, id_, mm, mp, header, x_list):
        colors = fh.getColorsList(1)
        
        category_keys = ['Revoke']
        slp_types = fh.getXInitial(category_keys, x_list, initial=0)

        slp = SLP()
        slp.delTotalAssets()
        for _, v in mm.indv.iterrows():
            year = v['FY2_indv']
            evaluation = v['SLP_Evaluation'] #can be nan, checked below for value
            if evaluation not in category_keys or year not in x_list:
                continue #exit if not looking at establish, extend, or included FYs

            if not pd.isnull(evaluation) and not pd.isnull(v['Cost_indv']):
                value = v['Serviceable_Assets'] * v['Cost_indv']
                slp_types[evaluation][year] += value
                slp_types['totals'][year] += value

                slp.appendData(year, evaluation, v['DODIC'], v['Cost_indv'], \
                    value, serviceable=v['Serviceable_Assets'])

        fig, ax = plt.subplots()
        ind_x = [x for x, _ in enumerate(x_list)] #list index used for bars
        rect1 = fh.addXYPlot(ax, slp_types, x_list, colors, ind_x)

        fh.autoLabel(rect1, ax, format_val=SLP.FORMAT, totals=slp_types['totals'], precision=SLP.PRECISION)#assign height labels to top rectangles

        plt.legend(bbox_to_anchor=(1.0,1), loc="upper left")
        plt.tight_layout(rect=[0.05,0,1,.97])
        plt.title(header[1])
        plt.xticks(ind_x, x_list)
        ax.set_ylabel(SLP.Y_TITLE)
        ax.set_ylim(ymin=0, ymax=int(ax.get_ylim()[1]*.05+ax.get_ylim()[1]))
        ax.yaxis.set_major_formatter(ticker.FuncFormatter(fh.formatMillions))

        output_df = pd.DataFrame(slp.data, columns=slp.data.keys())
        output_df = output_df.sort_values(by=['FY', 'SLP_Evaluation', 'DODIC'])

        return (fig, header, {'': output_df})