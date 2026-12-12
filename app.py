import pandas as pd
import plotly.express as px
import streamlit as st

from ai_helper import question_to_sql, is_safe
from db import run_query

# ---------- Page setup ----------
st.set_page_config(page_title="Ask My Payments", page_icon="💳", layout="wide")
st.title("💳 Ask My Payments")
st.caption("Ask a question about payment transactions in plain English. "
           "AI writes the SQL, MySQL gives the answer.")

# ---------- Example questions ----------
examples = [
    "How many transactions are there for each status?",
    "Which payment method has the most failed transactions?",
    "Total successful amount by merchant",
    "Find duplicate charges: same customer, merchant and amount",
]


def use_example(text):
    st.session_state.question = text


st.write("**Try an example:**")
cols = st.columns(len(examples))
for col, ex in zip(cols, examples):
    col.button(ex, on_click=use_example, args=(ex,))

# ---------- Question box ----------
question = st.text_input(
    "Your question",
    key="question",
    placeholder="e.g. Which city has the highest total payment amount?",
)

if st.button("Ask", type="primary") and question:

    # 1. AI writes the SQL
    with st.spinner("AI is writing the SQL..."):
        try:
            sql = question_to_sql(question)
        except Exception as e:
            st.error(f"AI error: {e}")
            st.stop()

    st.subheader("Generated SQL")
    st.code(sql, language="sql")

    # 2. Safety check
    if not is_safe(sql):
        st.error("Blocked: only read-only SELECT queries are allowed.")
        st.stop()

    # 3. Run the SQL on MySQL
    try:
        df = run_query(sql)
    except Exception as e:
        st.error(f"SQL error: {e}")
        st.stop()

    # 4. Show the result
    st.subheader("Result")
    if df.empty:
        st.info("The query ran, but no rows matched.")
    else:
        st.dataframe(df)

        # 5. Draw a chart when the result is "label + number"
        if len(df.columns) == 2 and len(df) > 1:
            label_col, value_col = df.columns
            df[value_col] = pd.to_numeric(df[value_col], errors="coerce")
            if df[value_col].notna().all():
                fig = px.bar(df, x=label_col, y=value_col, text_auto=True)
                st.plotly_chart(fig)