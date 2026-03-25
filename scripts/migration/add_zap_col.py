import psycopg2
conn = psycopg2.connect(dbname='grupoband', user='postgres', password='postgres', host='localhost', port='5432')
cur = conn.cursor()
cur.execute("ALTER TABLE contratos ADD COLUMN IF NOT EXISTS telefone_whatsapp VARCHAR(30) DEFAULT NULL")
conn.commit()
print("Coluna telefone_whatsapp adicionada com sucesso!")
cur.close()
conn.close()
