import psycopg2
from database import DB_CONFIG

with open('schema_debug.txt', 'w') as f:
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        cur.execute("""
            SELECT column_name, is_nullable, column_default 
            FROM information_schema.columns 
            WHERE table_name = 'corretores'
        """)
        for row in cur.fetchall():
            f.write(f"COL: {row[0]} | NULLABLE: {row[1]} | DEFAULT: {row[2]}\n")
        conn.close()
    except Exception as e:
        f.write(str(e))
