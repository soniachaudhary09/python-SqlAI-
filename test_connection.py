from db import run_query

df = run_query(""" 
    Select status, COUNT(*) as total_transactions
     from transactions 
      group by status;
       """ )

print(df)