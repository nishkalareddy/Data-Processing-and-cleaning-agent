import os
import requests
import pandas as pd
from sqlalchemy import create_engine
DATA_DIR=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../data")
class DataIngestion:
    def __init__(self,db_url=None):
        self.engine=create_engine(db_url) if db_url else None
    def load_csv(self,file_name):
        try:
            file_path=os.path.join(DATA_DIR,file_name)
            df = pd.read_csv(file_path)
            print(df)
        except Exception as e:
            print(e)
    def load_excel(self,file_name,sheet_name=0):
        try:
            file_path=os.path.join(DATA_DIR,file_name)
            df=pd.read_excel(file_path,sheet_name=sheet_name)
            print(df)
        except Exception as e:
            print(e)
    def load_database(self,query):
        if not self.engine:
            return None
        try:
            df=pd.read_sql(uery,self.engine)
            return df
        except Exception as e:
            print("Error while loading data from database")
            return None
    

obj=DataIngestion()
obj.load_excel("sample.xlsx")