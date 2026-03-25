import psycopg2
conn = psycopg2.connect(dbname='grupoband', user='postgres', password='postgres', host='localhost', port='5432')
cur = conn.cursor()

lotes_str = '13, 14, 29, 30, 31, 32'
l_arr = [x.strip() for x in lotes_str.replace(' e ', ',').split(',') if x.strip()]

cur.execute("""
    SELECT q.numero, lt.numero, lt.status 
    FROM lotes lt 
    JOIN quadras q ON q.id=lt.quadra_id 
    WHERE lt.numero = ANY(%s) 
    AND q.loteamento_id = 2 
    AND lt.status='Vendido'
""", (l_arr,))
print(cur.fetchall())
