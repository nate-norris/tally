import joblib
import os

import pandas as pd
import joblib
import numpy as np

pd.set_option('display.max_rows', 500)
pd.set_option('display.max_columns', 500)
pd.set_option('display.width', 1000)
# pd.set_option("display.float_format", "{:.2f}".format)
# np.set_printoptions(suppress=True, precision=2)
year_labels = ["FY16", "FY17", "FY18", "FY19", "FY20", "FY21", "FY22", "FY/CY23", "CY24"]
path = os.path.join(os.getcwd(), "tests", "joblib", "df_eval.joblib")
eval_df = joblib.load(path)

# remove any non SLP decision rows
all_ordered_decisions = ["Establish", "Extend", "Retain", "Reduce", "Revoke", "Inconclusive"]
eval_df = eval_df[eval_df["SLP_Evaluation"].notna()]
unique_values: np.ndarray = pd.concat((eval_df["SLP_Evaluation"],)).unique()
sorted_unique_values = [val for val in all_ordered_decisions if val in unique_values]

# colors: tuple = GraphColors.getColors(len(sorted_unique_values))

# dataframe for planned graph with pivot table
#   observed False confirms okay with categorical data that does not 
#   exist on the Categorized test type column
count_df = pd.pivot_table(eval_df, index="SLP_Evaluation", 
    columns="Year_indv", aggfunc="size", fill_value=0, 
    observed=True)
# ensure proper order for assessment types in rows
count_df = count_df.reindex(
    index=sorted_unique_values, fill_value=0)
# convert index into a column
count_df = count_df.reset_index(drop=False) 
count_df.columns.name = None # remove label from column
# count_df["Total"] = count_df.sum(axis=1) # sum up all years
count_df["Total"] = count_df.iloc[:, 1:].sum(axis=1)

print(count_df)

# t = count_df["SLP_Evaluation"].to_list()
# print(t)





