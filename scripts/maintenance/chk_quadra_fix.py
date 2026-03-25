import psycopg2
conn = psycopg2.connect(dbname='grupoband', user='postgres', password='postgres', host='localhost', port='5432')
cur = conn.cursor()

cliente_obj = {'lotes': '13, 14, 29, 30, 31, 32', 'loteamento_id': 2}
lotes_str = str(cliente_obj.get('lotes', ''))
l_arr = [x.strip() for x in lotes_str.replace(' e ', ',').split(',') if x.strip()]

print(l_arr)
cur.execute("SELECT q.numero FROM lotes lt JOIN quadras q ON q.id = lt.quadra_id WHERE lt.numero = ANY(%s) AND q.loteamento_id = %s", (l_arr, cliente_obj['loteamento_id']))
q_names = set(r[0] for r in cur.fetchall())
print(q_names)
