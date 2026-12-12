from ai_helper import question_to_sql, is_safe
from db import run_query

questions = [
    "How many transactions are there for each status?",
    "What is the total amount of successful payments?",
    "Which payment method has the most failed transactions?",
]

for q in questions:
    print("=" * 60)
    print("QUESTION:", q)
    sql = question_to_sql(q)
    print("AI SQL:\n", sql)

    if not is_safe(sql):
        print("BLOCKED: query is not a safe SELECT")
        continue

    print("RESULT:")
    print(run_query(sql))

   