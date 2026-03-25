import psycopg2
DATABASE_URL = "postgresql://neondb_owner:npg_ZVwrI4tDibY9@ep-shiny-smoke-anq69twm-pooler.c-6.us-east-1.aws.neon.tech/neondb?sslmode=require"
conn = psycopg2.connect(DATABASE_URL)
cur = conn.cursor()

def run_step(sql, msg):
    try:
        cur.execute(sql)
        conn.commit()
        print(f"SUCCESS: {msg}")
    except Exception as e:
        conn.rollback()
        print(f"FAILED: {msg} -> {e}")

run_step("DELETE FROM parcelas", "Clear Parcelas")
run_step("DELETE FROM contratos", "Clear ContratoS")
run_step("UPDATE lotes SET status = 'Disponível'", "Reset Status 'Disponível'")
run_step("UPDATE lotes SET comprador_nome = NULL", "Clear comprador_nome")
run_step("UPDATE lotes SET data_venda = NULL", "Clear data_venda")

conn.close()
