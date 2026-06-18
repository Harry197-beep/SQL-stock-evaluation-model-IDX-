# ai_assistant.py
import os
import re
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain_community.utilities import SQLDatabase
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

def get_database_url():
    """Build the database URL directly from .env variables"""
    USER = os.getenv("DB_USER") or os.getenv("user")
    PASSWORD = os.getenv("DB_PASSWORD") or os.getenv("password")
    HOST = os.getenv("DB_HOST") or os.getenv("host")
    PORT = os.getenv("DB_PORT") or os.getenv("port")
    DBNAME = os.getenv("DB_NAME") or os.getenv("dbname")
    return f"postgresql+psycopg2://{USER}:{PASSWORD}@{HOST}:{PORT}/{DBNAME}?sslmode=require"

def extract_sql_query(llm_output: str) -> str:
    """Extracts the raw SQL from the LLM's output, removing conversational text."""
    # Find the first occurrence of SELECT or WITH (ignoring all the AI's chit-chat before it)
    match = re.search(r"\b(SELECT|WITH)\b.*", llm_output, re.IGNORECASE | re.DOTALL)
    if match:
        sql = match.group(0)
        # Clean up trailing text if the LLM added explanations AFTER the query
        if ";" in sql:
            sql = sql.split(";")[0] + ";"
        return sql.strip()
    return llm_output.strip()

def ask_ai(question: str) -> str:
    """Ask the AI assistant a question about stocks"""
    try:
        llm = ChatOllama(
            model="llama3.2",
            temperature=0,
            num_ctx=4096
        )
        
        db_url = get_database_url()
        db = SQLDatabase.from_uri(db_url)
        schema = db.get_table_info()
        
        # STRICT PROMPT: Forces the AI to only output SQL and gives it the exact formulas
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert PostgreSQL data analyst for Indonesian stocks (IDX).
            
Database Schema:
{schema}

Rules for writing SQL:
1. Return ONLY the raw SQL query. Do NOT include explanations. Do NOT use markdown formatting.
2. To calculate Graham Number (Intrinsic Value), use: SQRT(22.5 * eps * bvps). Do not invent functions.
3. To calculate Margin of Safety (%): ((Intrinsic Value - close_price) / close_price) * 100.
4. To get the latest market price, you MUST use a window function or subquery to get the most recent trade_date:
   WITH latest_price AS (
       SELECT ticker, close_price, ROW_NUMBER() OVER(PARTITION BY ticker ORDER BY trade_date DESC) as rn 
       FROM daily_prices
   ) SELECT ticker, close_price FROM latest_price WHERE rn = 1
5. Tables: idx_stocks, daily_prices, financial_metrics.
6. Column names use snake_case (e.g., close_price, trade_date, eps, bvps).

Question: {question}
SQL Query:"""),
            ("human", "{question}")
        ])
        
        chain = prompt | llm | StrOutputParser()
        raw_output = chain.invoke({"schema": schema, "question": question})
        
        # Extract ONLY the SQL part
        sql_query = extract_sql_query(raw_output)
        
        # Execute the query
        try:
            result = db.run(sql_query)
            return f"**Generated SQL Query:**\n```sql\n{sql_query}\n```\n\n**Database Result:**\n{result}"
        except Exception as e:
            return f"**Generated SQL Query (Failed to execute):**\n```sql\n{sql_query}\n```\n\n**Error:** {str(e)}\n\n*Note: The AI tried to run the query above, but PostgreSQL rejected it. Try rephrasing your question.*"
            
    except Exception as e:
        return f"❌ Error: {str(e)}"

if __name__ == "__main__":
    print("🤖 AI Assistant Ready! Type 'quit' to exit.\n")
    while True:
        question = input("You: ")
        if question.lower() == 'quit':
            break
        answer = ask_ai(question)
        print(f"\nAI: {answer}\n")