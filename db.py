import os
import mysql.connector
import pandas as pd 
from dotenv import load_dotenv

# Read the secret values from the .env file
load_dotenv()

def get_connection():
     """Log in to MySQL using the details from .env"""
     return mysql.connector.connect(
         host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "payments_db"),
    )
def run_query(sql):
    """Run a SQL query and return the result as a pandas table"""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(sql)
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
        return pd.DataFrame(rows, columns=columns)
    finally:
        conn.close()