

import numpy as np

import pandas as pd

# def clean_df(df,cols):
#     for col in cols:
#         df.dropna(inplace=True)
#         for col in cols :
#             df.drop_duplicates()

#         return df



# حذف الاوتلايرز 

cols=[
    'Post_Semester_GPA',
    'Pre_Semester_GPA',
    'Weekly_GenAI_Hours',
    'Traditional_Study_Hours',
    'Perceived_AI_Dependency',
    'Anxiety_Level_During_Exams',
    'Skill_Retention_Score']


# حذف الاوتلايرز 
# def clean_outliers(df, cols):
#     for col in cols:
#         q1 = df[col].quantile(0.25)
#         q3 = df[col].quantile(0.75)
#         iqr = q3 - q1
        
#         lower_bound = q1 - 1.5 * iqr
#         upper_bound = q3 + 1.5 * iqr
        
#         df = df[~((df[cols] < lower_bound) | (df[cols] > upper_bound)).any(axis=1)]

#         return df


#  Pipeline لكل الفانكشن

# كل الفانكشنات في الملف هذا 


def preprocessing_pipeline(df: pd.DataFrame):
    print("Preprocessing started...")
    print(f"Initial shape: {df.shape}")

    
    df = df.dropna()
    print(f"After dropping nulls: {df.shape}")


    print("Dropping columns...")
    df = df.drop(['Student_ID', 'moo', 'mompo'], axis=1) # حذف الاعمدة الي ملهاش لازمة 
    print(f"After Dropping columns: {df.shape}")    

    # cols=df.select_dtypes(include=["float","int64","int32"]).columns

    # df = clean_outliers(df,cols)   
    # print(f"After cleaning outliers: {df.shape}")

    
    print("Final shape:", df.shape)
    
    return df
