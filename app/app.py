import streamlit as st 
import requests 
import pandas as pd
import json 
from io import StringIO 

# FasAPI Backend URL 
FasAPI_URL="http://127.0.0.1:8000"

#Streamlit UI Configuration
st.set_page_config(page_title="AI-Powered Data cleaning",layout="wide")

#Sidebar- Data Source Selection
st.sidebar.header("Data Source Selection")
data_source=st.sidebar.radio(
    "Select Data Source:",
    ["CSV/Excel","Database Query"]
    index=0
)
st.markdown("""
# **AI-Powered Data Cleaning**
*Clean your data effortlessly using AI-Powered rocessing!*
"""
)
if data_source=="CSV/Excel":
    st.subheader("Upload File for Cleaning")
    uploaded_file=st.file_uploader("choose a CSV or Excel file",type=['csv','xlsx'])
    if uploaded_file is not None:
        file_extension=uploaded_file.name.split(".")[-1]
        if file_extension=="csv":
            df=pd.read_csv(uploaded_file)
        else:
            df=pd.read_excel(uploaded_file)
        st.write("Raw data preview")
        st.dataFrame(df)
        if st.button("clean data"):
            files={"file":(uploaded_file.name,uploaded_file.getvalue())}
            response=requests.post(f"{FasAPI_URL}/clean-data,files=files")
            if response.status_code==200:
                st.subheader("Raw API response")
                st.join(response.json()) 
                try:
                    cleaned_data_raw=response.json()["cleaned_data"]
                    if isinstance(cleaned_data_raw,str):
                        cleaned_data=pd.DataFrame(json.loads(cleaned_data_raw))
                    else:
                        cleaned_data=pd.DataFrame(cleaned_data_raw)
                    st.subheader("Cleaned Data:")
                    st.dataframe(cleaned_data)
                except Exception as e:
                    st.error(f"Error converting response to DataFrame:{e}")
            else:
                st.error("Failed to clean data")
elif data_source=="Database Query":
    st.subheader("Enter Database Query")
    db_url=st.text_input("Database Connection URL:","postgresql://postgres:1947@localhost:5432/demo")
    query=st.text_area("Enter SQL Query:","SELECT * FROM user;")
    if st.button("Fetch and clean data"):
        response=request.post(f"{FasAPI_URL}/clean_db",json={"db_url":db_url,"query":query})
        if response.status_code==200:
            st.subheader("Raw API Response")
            st.json(response.json())
            try:
                cleaned_data_raw=response.json()["cleaned_data"]
                if isinstance(cleaned_data_raw,str):
                    cleaned_data=pd.DataFrame(json.loads(cleaned_data_raw))
                else:
                    cleaned_data=pd.dataFrame(cleaned_data_raw)
                st.subheader("Cleaned Data:")
                st.dataframe(cleaned_data)
            except Exception as e:
                st.error("Error converting response to DataFrame:{e}")

        else:
            st.error("Failed to fetch/clean data from database.")
