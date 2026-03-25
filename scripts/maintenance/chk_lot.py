import psycopg2
conn = psycopg2.connect(dbname='grupoband', user='postgres', password='postgres', host='localhost', port='5432')
cur = conn.cursor()
cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'loteamentos'")
print("Loteamentos Columns:", [r[0] for r in cur.fetchall()])
cur.execute("SELECT id, nome, next_contrato FROM loteamentos")
for r in cur.fetchall():
    print(r)
cur.close()
conn.close()
