import os
import re
import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()

# Log in to Gemini with your API key
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = os.getenv("GEMINI_MODEL")
FALLBACK_MODEL = os.getenv("GEMINI_FALLBACK_MODEL")

# Description of our table, so the AI knows what's in the database
SCHEMA = """
Table: transactions
- transaction_id (VARCHAR): unique ID, e.g. 'TXN100001'
- txn_datetime (DATETIME): date and time of the payment
- customer_id (VARCHAR): e.g. 'CUST1053'
- merchant (VARCHAR): Swiggy, Zomato, Amazon, Flipkart, BigBasket, Myntra, IRCTC, Uber, Ola, BookMyShow, Reliance Digital, Croma
- payment_method (VARCHAR): UPI, Credit Card, Debit Card, Net Banking, Wallet
- bank (VARCHAR): HDFC, SBI, ICICI, Axis, Kotak, PNB
- city (VARCHAR): Delhi, Mumbai, Bengaluru, Pune, Jaipur, Hyderabad, Chennai, Kolkata
- amount (DECIMAL): payment amount in rupees
- status (VARCHAR): 'Success', 'Failed', 'Pending'
- settlement_status (VARCHAR): 'Settled', 'Unsettled', 'Not Applicable'
"""


def ask_ai(prompt):
    """Ask the AI, retrying if the server is busy, then trying the backup model"""
    models = [MODEL] + ([FALLBACK_MODEL] if FALLBACK_MODEL else [])
    last_error = None
    for model in models:
        for attempt in range(3):
            try:
                return client.models.generate_content(model=model, contents=prompt).text
            except errors.APIError as e:
                last_error = e
                if getattr(e, "code", None) in (500, 503):  # server busy: wait, then retry
                    time.sleep(2 * (attempt + 1))
                    continue
                raise  # other errors (wrong key, etc.): stop immediately
    raise last_error


def question_to_sql(question):
    """Send the question to the AI and get back a SQL query"""
    prompt = f"""You are an expert MySQL data analyst.
Write ONE MySQL SELECT query that answers the user's question, using only this table:
{SCHEMA}
Rules:
- Return only the SQL query. No explanation, no markdown.
- Only SELECT queries. Never INSERT, UPDATE, DELETE, DROP or ALTER.
- Use single quotes for text values, with the exact spelling shown above.
- Use clear column aliases with underscores, no spaces.
- Add LIMIT 100 unless the question asks for a total or a count.

Question: {question}
SQL:"""
    sql = ask_ai(prompt).strip()
    # Remove ```sql ... ``` if the AI adds it anyway
    sql = re.sub(r"^```(?:sql)?\s*|\s*```$", "", sql, flags=re.IGNORECASE).strip()
    return sql


def is_safe(sql):
    """Allow only read-only SELECT queries"""
    s = sql.strip().lower()
    if not (s.startswith("select") or s.startswith("with")):
        return False
    if ";" in s.rstrip(";"):  # block multiple queries joined together
        return False
    blocked = ["insert", "update", "delete", "drop", "alter", "truncate", "create", "grant"]
    words = re.findall(r"[a-z_]+", s)
    return not any(word in words for word in blocked)