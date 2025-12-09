import sys
import os
import pandas as pd
import io
import aiohttp
from fastapi import FastAPI, UploadFile, File, Query, HTTPException
from sqlalchemy import create_engine
from pydantic import BaseModel
import requests
sys.path.append(os.path.abspath(os.path.dirname(__file__)))
from scripts.DataCleaning import DataCleaning
from scripts.AiAgent import AIAgent
app=FastAPI()
ai_agent=AIAgent()
data_cleaning=DataCleaning()
#----- csv/Excel cleaning Endpoint -----------
@app.post("/clean-data")
async def clean_data(file: UploadFile = File(...)):
    """Receives file from UI ,cleans it using rule-based & AI methods, and returns cleaned JSON."""
    try:
        contents= await file.read()
        file_extension=file.filename.split(".")[-1]
        if file_extension == "csv":
            text = contents.decode("utf-8", errors="ignore")
            df = pd.read_csv(
                io.StringIO(text),
                sep=",",
                header=None,
                engine="python",     # very tolerant
                on_bad_lines="skip", # skip malformed rows
                dtype=str            # treat everything as string
            )
        elif file_extension == "xlsx":
            df = pd.read_excel(io.BytesIO(contents))
        else:
            raise HTTPException(status_code=400,detail="Unsupported file format. use CSV or Excel")
        # Step 1: Rule-Based cleaning
        df_cleaned=data_cleaning.clean_data(df)
        #step 2: AI-powered cleaning
        df_ai_cleaned= ai_agent.process_data(df_cleaned)
        #Ensure AI output is a DataFrame
        if isinstance(df_ai_cleaned,str):
            from io import StringIO
            df_ai_cleaned=pd.read_csv(StringIO(df_ai_cleaned))
        return {"cleaned_data": df_ai_cleaned.to_dict(orient="records")}
    except Exception as e:
        raise HTTPException(status_code=500,detail=f"Error Processing File:{str(e)}")

# -------------------- Database Query cleaning Endpoint -----------
class DBQuery(BaseModel):
    db_url:str
    query:str

@app.post("/clean_db")
async def clean_db(query: DBQuery):
    try:
        engine=create_engine(query.db_url)
        df=pd.read_sql(query.query,engine)
        # Step 1: Rule-Based Cleaning 
        df_cleaned=data_cleaning.clean_data(df)

        #Step 2: AI-Powered Cleaning
        df_ai_cleaned=ai_agent.process_data(df_cleaned)

        #Convert AI cleaned data to DataFrame
        if isinstance(df_ai_cleaned,str):
            from io import StringIO
            df_ai_cleaned=pd.read_csv(stringIO(df_ai_cleaned))
        return {"cleaned_data": df_ai_cleaned.to_dict(orient="records")}
    except Exception as e:
        raise HTTPException(status_code=500,detail=f"Error Processing File:{str(e)}")
if __name__=="main":
    import uvicorn
    uvicorn.run(app,host="127.0.0.1",port=8000,reload=True)
    