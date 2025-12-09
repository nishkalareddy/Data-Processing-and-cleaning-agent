import pandas as pd
import json
import os
from dotenv import load_dotenv
from pydantic import BaseModel
from langgraph.graph import StateGraph, END
from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace

load_dotenv()
# -------------------------------
# Cleaning State
# -------------------------------
class CleaningState(BaseModel):
    input_text: str
    structured_response: str = ""

# -------------------------------
# JSON Loader With Auto-Repair
# -------------------------------
def safe_json_load(text: str):
    """
    Loads JSON from model.
    Returns {"error", "raw"} if invalid.
    """
    try:
        return json.loads(text)["cleaned_data"]
    except Exception:
        # attempt light fix
        txt = text.strip()

        if not txt.startswith("{"):
            txt = "{" + txt
        if not txt.endswith("}"):
            txt = txt + "}"

        try:
            return json.loads(txt).get("cleaned_data", [])
        except Exception:
            return [{"error": "Invalid JSON", "raw": text}]


# -------------------------------
# AI Agent
# -------------------------------
class AIAgent():

    def __init__(self):
        self.graph = self.create_graph()

    def create_graph(self):
        graph = StateGraph(CleaningState)

        def agent_logic(state: CleaningState) -> CleaningState:
            llm = HuggingFaceEndpoint(
                repo_id="meta-llama/Llama-3.1-8B-Instruct",
                task="chat-completions",
                huggingfacehub_api_token=""
            )
            model = ChatHuggingFace(llm=llm)

            response = model.invoke(
                state.input_text,
                max_tokens=2048,
                temperature=0.0
            )

            return CleaningState(
                input_text=state.input_text,
                structured_response=response.content
            )

        graph.add_node("cleaning_agent", agent_logic)
        graph.add_edge("cleaning_agent", END)
        graph.set_entry_point("cleaning_agent")

        return graph.compile()

    # -------------------------------
    # Main Data Processing Function
    # -------------------------------
    def process_data(self, df, batch_size=20):
        cleaned_rows = []
        for i in range(0, len(df), batch_size):
            df_batch = df.iloc[i:i + batch_size]
            prompt = f"""
                You are an AI Data Cleaning Agent.

                Analyze this dataset:
                {df_batch.to_string(index=False)}

                TASK:
                1. Identify missing values.
                2. Impute numerical values if needed using mean/median/mode.
                3. Remove duplicates.
                4. Clean formatting.


                OUTPUT RULES (STRICTly FOLLOW RULES):
                Return ONLY valid JSON.
                - JSON must be in this format: {{"cleaned_data": [ ... ]}}
                - Use ONLY double quotes.
                - Escape ALL internal double quotes inside values using \\"
                - No explanation.
                - No markdown.
                - Respond with a complete JSON object.
                """
            state = CleaningState(input_text=prompt)
            result = self.graph.invoke(state)
            # Normalize result
            if isinstance(result, dict):
                raw = result.get("structured_response", "").strip()
            else:
                raw = result.structured_response.strip()
            # Parse or repair JSON
            cleaned = safe_json_load(raw)
            cleaned_rows.extend(cleaned)
        return pd.DataFrame(cleaned_rows)
