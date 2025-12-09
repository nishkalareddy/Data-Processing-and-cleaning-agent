from DataCleaning import DataCleaning
from DataIngestion import DataIngestion
from AiAgent import AIAgent

DB_USER="postgres"
DB_PASSWORD=""
DB_HOST="localhost"
DB_PORT="5432"
DB_NAME="demo"

DB_URL=f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

ingestion=DataIngestion()
cleaner=DataCleaning()
ai_agent=AIAgent()

### Load and clean CSV data
df_csv=ingestion.load_csv("sampledata.csv")
if df_csv is not None:
    df_csv=cleaner.clean_data(df_csv)
    df_csv=ai_agent.process_data(df_csv)
## Load and clean excel data
df_excel=ingestion.load_excel("sample.xlsx")
if df_excel is not None:
    df_excel=cleaner.clean_data(df_excel)
    df_excel=ai_agent.process_data(df_excel)

df_db=ingestion.load_database("SELECT * FROM users")
if df_db is not None:
    df_db=cleaner.clean_data(df_db)
    df_db=ai_agent.process_data(df_db)
    