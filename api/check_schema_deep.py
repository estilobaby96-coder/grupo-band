import psycopg2
DATABASE_URL = "postgresql://neondb_owner:npg_ZVwrI4tDibY9@ep-shiny-smoke-anq69twm-pooler.c-6.us-east-1.aws.neon.tech/neondb?sslmode=require"
conn = psycopg2.connect(DATABASE_URL)
cur = conn.cursor()
cur.execute("SELECT table_schema, table_name FROM information_schema.tables WHERE table_name = 'lotes'")
print(f"Tables found: {cur.fetchall()}")

cur.execute("SELECT table_schema, column_name FROM information_schema.columns WHERE table_name = 'lotes' ORDER BY table_schema")
print(f"Columns: {cur.fetchall()}")
conn.close()
