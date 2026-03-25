import psycopg2

conn = psycopg2.connect(
    dbname="grupoband",
    user="postgres",
    password="postgres",
    host="localhost",
    port="5432"
)
cur = conn.cursor()

cur.execute("SELECT count(*) FROM loteamentos")
l_count = cur.fetchone()[0]
print(f"Loteamentos: {l_count}")

cur.execute("SELECT count(*) FROM quadras")
q_count = cur.fetchone()[0]
print(f"Quadras: {q_count}")

cur.execute("SELECT count(*) FROM lotes")
lot_count = cur.fetchone()[0]
print(f"Lotes: {lot_count}")

cur.close()
conn.close()
