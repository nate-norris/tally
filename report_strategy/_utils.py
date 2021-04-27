
from datetime import datetime
import pandas as pd


def splitDictByIndex(dictSplit, start=0, end=1):
    ''' splits a dictionary by index 
        Params:
            dictSplit: (dict) supplied dictionary
            start: (int) start index
            end: (int) end index
        Returns:
            (dict) modified dictionary with all key/values removed
                that are not in start/end range
    '''
    return dict(list(dictSplit.items())[start:end])

def getDictValByIndex(dictV, index):
    ''' splits a dictionary by index 
        Params:
            dictV: supplied dictionary
            index:
        Returns:
            dictionary value
    '''
    
    return list(list(dictV.values())[index].values())

def getDictKeyByValue(_dict, value):
    ''' get key at dictionary by value
    Args:
        _dict - (dict) 
        value - stored value to check for in dictionary
    Returns:
        dictionary key
    '''
    return list(_dict.keys())[list(_dict.values()).index(value)]

def getDictWithIncludedKeys(orig_dict, keys):
    ''' splits a dictionary by index 
        Params:
            orig_dict: original dictionary
            keys: list, the keys that should be included in return dict
        Returns:
            dictionary with removed keys/values not in keys
    '''
    keys_adjusted = [x for x in keys if x in orig_dict.keys()]
    new_dict = dict()
    for k in keys_adjusted:
        new_dict[k] = orig_dict[k]

    return new_dict

def addThousandSeparators(number):
    ''' adds thousand place comma separators
    Params: int or double
    Returns: string with comma separators '''
    return ("{:,}".format(number))

def getCurrentFiscalYear():
    ''' get current fiscal year
    Returns: (str) of fiscal year
        FY starts on Oct 1st
    '''
    date = datetime.today()
    year = date.year
    if date.month > 9: #fiscal year starts Oct 1
        year +=1 #increment fiscal year
    
    fiscal = "FY" + str(year % 100)
    return fiscal

def getCurrentDate():
    ''' get current time Year-Month-Day formatted
    Returns - string of current date
    '''
    return datetime.now().strftime("%m-%d-%Y")

def getCurrentDateTime():
    ''' get current datetime Year-Month-Day_Hour_Minute_Second formatted
    Returns - string of current datetime
    '''
    return datetime.now().strftime("%m-%d-%Y %H-%M-%S")

def getCurrentTime():
    ''' get current time Year-Month-Day_Hour_Minute_Second formatted
    Returns - string of current time
    '''
    return datetime.now().strftime("%H:%M:%S")

def convertColonPrintable(colonString):
    ''' standard ':' colons are not printable in directories and must be subsituted with an ascii replaceable char
    Param - colonString - string containing possible colons
    Returns - string with printable colon replaced
    '''
    colon = u'\uA789'
    return colonString.replace(':', colon)

def getColonPrintable():
    ''' standard ':' colons are not printable in directories and must be subsituted with an ascii replaceable char
    Returns - printable ascii colon
    '''
    return u'\uA789'

def removeSeriesNullToList(series):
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