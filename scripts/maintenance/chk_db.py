import psycopg2
conn = psycopg2.connect(dbname='grupoband', user='postgres', password='postgres', host='localhost', port='5432')
cur = conn.cursor()
cur.execute("SELECT id, comprador_nome, comprador_cpf, numero_contrato FROM contratos WHERE comprador_cpf = '005.676.653-05'")
for r in cur.fetchall():
    print(r)
cur.close()
conn.close()
