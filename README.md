# 💳 Ask My Payments: AI-Powered Text-to-SQL App

Ask questions about payment transactions in **plain English**, with no SQL needed.
The app uses **Google Gemini** to turn your question into a **MySQL** query, checks that the query is safe, runs it, and shows the answer as a **table and chart**.

![App home page](screenshots/home.png)

---

## 📌 Why I Built This

In payment reconciliation work, people often need quick answers like *"How many payments failed today?"* or *"Were any customers charged twice?"* Getting these answers usually means asking someone who knows SQL.

This app lets **anyone** ask these questions directly, and the AI writes the SQL for them.

---

## ✨ Features

- 🗣️ **Plain English to SQL**: Google Gemini writes the MySQL query from your question
- 🛡️ **Safety check**: only read-only `SELECT` queries are allowed; anything that could change or delete data is blocked
- 🔁 **Reliable AI calls**: automatic retry and a backup model if the AI service is busy
- 📊 **Automatic charts**: results are shown as a table, plus a bar chart when the data fits
- 👀 **Transparent**: the generated SQL is always shown, so users can see exactly what ran
- 💡 **Example questions**: one-click buttons for a quick demo
- 🔒 **Secure credentials**: the database password and API key are kept in a `.env` file that is never uploaded

---

## 🛠️ Tech Stack

| Area | Tools |
|---|---|
| Language | Python |
| Database | MySQL 8, MySQL Workbench |
| AI | Google Gemini API (`google-genai`) |
| Web app | Streamlit |
| Charts | Plotly |
| Data handling | pandas |
| Config | python-dotenv |

---

## 🧠 How It Works

```
User types a question
        ↓
Gemini gets the question + table structure → writes a SQL query
        ↓
Safety check: is it a read-only SELECT?
        ↓
MySQL runs the query
        ↓
Streamlit shows the SQL, result table and chart
```

**Why send the table structure to the AI?** The AI has never seen this database. Giving it the table name, column names and exact values (like `'Success'`, `'Failed'`) helps it write correct queries.

---

## 📸 Screenshots

**Transactions by status, with chart**
![Status chart](screenshots/status_chart.png)

**Total successful amount by merchant**
![Merchant chart](screenshots/merchant_chart.png)

**Finding duplicate charges**
![Duplicate charges](screenshots/duplicates.png)

**Safety check blocking a harmful request**
![Blocked query](screenshots/blocked.png)

---

## ✅ How I Tested the AI

Before connecting the AI, I wrote the SQL queries **by hand** in MySQL Workbench to create an **answer key**. Then I asked the AI the same questions and compared the results.

| Question | Expected answer | AI result |
|---|---|---|
| Transactions per status | Success 1059, Failed 126, Pending 49 | ✅ Match |
| Total successful amount | ₹45,42,305.19 | ✅ Match |
| Payment method with most failures | UPI (57) | ✅ Match |

**Lesson:** AI output should never be trusted blindly. Knowing SQL myself let me verify every answer.

---

## 🗂️ Project Structure

```
├── Data/
│   └── Transaction_Data.csv   # 1,234 sample payment transactions
├── screenshots/               # images used in this README
├── app.py                     # Streamlit web app
├── ai_helper.py               # Gemini prompt, retry logic, SQL safety check
├── db.py                      # MySQL connection and query runner
├── create_table.sql           # database and table setup
├── test_connection.py         # checks the Python–MySQL connection
├── test_ai.py                 # checks AI answers against the answer key
├── list_models.py             # lists available Gemini models
├── requirements.txt           # Python libraries
└── .gitignore                 # keeps .env out of GitHub
```

---

## 🚀 Run It on Your Computer

**1. Set up the database**
- Install MySQL Server and MySQL Workbench
- Run `create_table.sql` in Workbench
- Import `Data/Transaction_Data.csv` into the `transactions` table (Table Data Import Wizard)

**2. Install the Python libraries**
```bash
pip install -r requirements.txt
```

**3. Create a `.env` file** in the project folder:
```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=payments_db
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_main_model_name
GEMINI_FALLBACK_MODEL=your_backup_model_name
```
Get a free Gemini API key at [Google AI Studio](https://aistudio.google.com/apikey). Run `python list_models.py` to see which model names you can use.

**4. Start the app**
```bash
streamlit run app.py
```
Then open http://localhost:8501 in your browser.

---

## 💬 Example Questions to Try

- How many transactions are there for each status?
- Which payment method has the most failed transactions?
- Total successful amount by merchant
- Which city has the highest total payment amount?
- Find duplicate charges: same customer, merchant and amount
- How many payments are still unsettled?

---

## 🔮 Future Improvements

- Use a read-only MySQL user for extra security
- Save a history of questions and answers
- Support follow-up questions ("now show only UPI")
- Deploy online so anyone can try it

---

## 🔒 Security Notes

- Passwords and API keys live only in `.env`, which is listed in `.gitignore`
- Every AI-generated query is checked before it runs; only single, read-only `SELECT` queries are allowed
- The data in this project is sample data, not real customer data
