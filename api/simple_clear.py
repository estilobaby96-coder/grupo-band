import psycopg2
DATABASE_URL = "postgresql://neondb_owner:npg_ZVwrI4tDibY9@ep-shiny-smoke-anq69twm-pooler.c-6.us-east-1.aws.neon.tech/neondb?sslmode=require"
conn = psycopg2.connect(DATABASE_URL)
cur = conn.cursor()
try:
    cur.execute("DELETE FROM parcelas")
    print("Parcelas deleted")
    cur.execute("DELETE FROM contratos")
    print("Contratos deleted")
    cur.execute("UPDATE lotes SET status = 'Disponível'")
    print("Status updated")
    cur.execute("UPDATE lotes SET comprador_nome = NULL")
    print("comprador_nome cleared")
    cur.execute("UPDATE lotes SET data_venda = NULL")
    print("data_venda cleared")
    conn.commit()
    print("All committed")
except Exception as e:
    print(f"ERROR: {e}")
    conn.rollback()
conn.close()
