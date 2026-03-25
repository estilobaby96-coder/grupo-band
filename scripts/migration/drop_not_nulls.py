import psycopg2
conn = psycopg2.connect(dbname='grupoband', user='postgres', password='postgres', host='localhost', port='5432')
cur = conn.cursor()

cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='contratos' AND is_nullable='NO'")
cols = [r[0] for r in cur.fetchall() if r[0] != 'id']

for col in cols:
    print("Dropping NOT NULL for:", col)
    cur.execute(f"ALTER TABLE contratos ALTER COLUMN {col} DROP NOT NULL")

conn.commit()
conn.close()
