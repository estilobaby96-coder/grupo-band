import psycopg2
DATABASE_URL = "postgresql://neondb_owner:npg_ZVwrI4tDibY9@ep-shiny-smoke-anq69twm-pooler.c-6.us-east-1.aws.neon.tech/neondb?sslmode=require"
conn = psycopg2.connect(DATABASE_URL)
cur = conn.cursor()
cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'lotes'")
print(cur.fetchall())
conn.close()
