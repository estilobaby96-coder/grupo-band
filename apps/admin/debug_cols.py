import psycopg2
from database import DB_CONFIG

try:
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'corretores'")
    for row in cur.fetchall():
        print(row[0])
    conn.close()
except Exception as e:
    print(e)
