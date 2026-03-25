import psycopg2, psycopg2.extras
conn = psycopg2.connect(dbname='grupoband', user='postgres', password='postgres', host='localhost', port='5432')
cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
cur.execute("SELECT * FROM parcelas")
res = cur.fetchall()
print(f"Total parcelas: {len(res)}")
if res:
    print(res[0])
