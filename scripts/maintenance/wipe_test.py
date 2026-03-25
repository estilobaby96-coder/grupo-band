import psycopg2

conn = psycopg2.connect(dbname='grupoband', user='postgres', password='postgres', host='localhost', port='5432')
cur = conn.cursor()

# Detonar todos os contratos/vendas antigas de teste da base
cur.execute("TRUNCATE TABLE contratos RESTART IDENTITY CASCADE;")

# Liberar todos os lotes que estavam presos por essas vendas de teste
cur.execute("UPDATE lotes SET status = 'Disponível' WHERE status = 'Vendido' OR status = 'Reservado';")

conn.commit()
cur.close()
conn.close()
print("Limpeza completa da base de Vendas executada.")
