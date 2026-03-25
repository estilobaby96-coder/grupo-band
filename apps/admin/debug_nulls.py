import psycopg2
from database import DB_CONFIG

try:
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute("""
        SELECT column_name, is_nullable, column_default 
        FROM information_schema.columns 
        WHERE table_name = 'corretores'
    """)
    for row in cur.fetchall():
        print(row)
    conn.close()
except Exception as e:
    print(e)
