import psycopg2
from psycopg2 import extras

conn = psycopg2.connect(dbname='grupoband', user='postgres', password='postgres', host='localhost')
conn.autocommit = True
cur = conn.cursor(cursor_factory=extras.RealDictCursor)

# Reset all to False initially
cur.execute("UPDATE lotes SET frente_pista = FALSE")

# Set the ones
frente_pista = {
    '45': ['13', '14', '15', '16'],
    '50': ['14', '15', '16', '17', '18'],
    '60': ['01', '02', '03', '04', '05', '1', '2', '3', '4', '5'],
    '65': ['01', '02', '03', '04', '1', '2', '3', '4'],
    '71': ['01', '02', '03', '04', '1', '2', '3', '4'],
    '77': ['01', '02', '03', '04', '05', '1', '2', '3', '4', '5'],
    '83': ['01', '02', '03', '04', '05', '1', '2', '3', '4', '5'],
    '84': ['01', '02', '03', '04', '05', '1', '2', '3', '4', '5'],
    '85': ['01', '02', '03', '04', '05', '1', '2', '3', '4', '5'],
    '91': ['01', '02', '03', '04', '1', '2', '3', '4']
}

cur.execute("SELECT l.id as lote_id, q.numero as q_num, l.numero as l_num FROM lotes l JOIN quadras q ON l.quadra_id = q.id JOIN loteamentos lot ON q.loteamento_id = lot.id WHERE lot.nome ILIKE '%VIVENDA DAS FLORES III%2%ETAPA%'")
for row in cur.fetchall():
    q_n = str(row['q_num']).strip()
    l_n = str(row['l_num']).strip()
    
    if q_n in frente_pista and l_n in frente_pista[q_n]:
        cur.execute("UPDATE lotes SET frente_pista = TRUE WHERE id = %s", (row['lote_id'],))

print("Flag 'frente_pista' set successfully to True for selected lots.")
