import psycopg2
DATABASE_URL = "postgresql://neondb_owner:npg_ZVwrI4tDibY9@ep-shiny-smoke-anq69twm-pooler.c-6.us-east-1.aws.neon.tech/neondb?sslmode=require"
conn = psycopg2.connect(DATABASE_URL)
cur = conn.cursor()
cur.execute("SELECT count(*) FROM contratos")
print(f"Contratos: {cur.fetchone()[0]}")
cur.execute("SELECT count(*) FROM parcelas")
print(f"Parcelas: {cur.fetchone()[0]}")
cur.execute("SELECT id FROM lotes WHERE status != 'Disponível'")
print(f"Lotes não disponíveis: {len(cur.fetchall())}")
conn.close()
