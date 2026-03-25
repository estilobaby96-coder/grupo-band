import psycopg2
conn = psycopg2.connect(dbname='grupoband', user='postgres', password='postgres', host='localhost', port='5432')
cur = conn.cursor()
l_arr = ['13', '14', '29', '30', '31', '32']
cur.execute("SELECT q.nome, lt.numero, q.loteamento_id FROM lotes lt JOIN quadras q ON q.id = lt.quadra_id WHERE lt.numero = ANY(%s)", (l_arr,))
res = cur.fetchall()
print("Matched lots with ANY(%s):", res)

cur.execute("SELECT lt.numero, q.nome, q.loteamento_id FROM lotes lt JOIN quadras q ON q.id = lt.quadra_id WHERE lt.numero = '13'")
res2 = cur.fetchall()
print("Matched lots simply '13':", res2)
