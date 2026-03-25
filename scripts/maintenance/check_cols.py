import psycopg2
conn = psycopg2.connect(dbname='grupoband', user='postgres', password='postgres', host='localhost', port='5432')
cur = conn.cursor()
cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='contratos'")
cols = [c[0] for c in cur.fetchall()]
conn.close()
with open('cols.txt', 'w') as f:
    f.write(','.join(cols))
