import psycopg2
conn = psycopg2.connect(dbname='grupoband', user='postgres', password='postgres', host='localhost', port='5432')
cur = conn.cursor()
cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'lotes' ORDER BY ordinal_position")
cols = [r[0] for r in cur.fetchall()]
print("Colunas da tabela LOTES:")
for c in cols:
    print(f"  - {c}")
cur.execute("SELECT * FROM lotes LIMIT 2")
rows = cur.fetchall()
for r in rows:
    print("\nLote:", dict(zip(cols, r)))
cur.close()
conn.close()
