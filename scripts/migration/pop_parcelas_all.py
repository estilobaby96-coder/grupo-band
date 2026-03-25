import psycopg2
import datetime

conn = psycopg2.connect(dbname='grupoband', user='postgres', password='postgres', host='localhost', port='5432')
cur = conn.cursor()

# Find all contracts that have NO parcelas generated yet
cur.execute("""
    SELECT c.id, c.qtd_parcelas, c.valor_parcela, c.vencimento_inicial, c.comprador_nome 
    FROM contratos c
    LEFT JOIN parcelas p ON p.contrato_id = c.id
    WHERE p.id IS NULL
""")
missing = cur.fetchall()

def add_months(sourcedate, months):
    month = sourcedate.month - 1 + months
    year = sourcedate.year + month // 12
    month = month % 12 + 1
    day = sourcedate.day
    import calendar
    max_day = calendar.monthrange(year, month)[1]
    if day > max_day:
        day = max_day
    return datetime.date(year, month, day)

for res in missing:
    c_id, qtd, valor, v_ini, nome = res
    print(f"Gerando parcelas pendentes para: {nome} (ID {c_id})")
    
    try:
        d, m, y = map(int, str(v_ini).split('/'))
        data_base = datetime.date(y, m, d)
    except:
        data_base = datetime.date.today() + datetime.timedelta(days=30)
        
    if not qtd or int(qtd) <= 0:
        qtd = 12
        
    for i in range(1, int(qtd) + 1):
        data_venc = add_months(data_base, i - 1)
        cur.execute("""
            INSERT INTO parcelas (contrato_id, numero_parcela, data_vencimento, valor_parcela, status)
            VALUES (%s, %s, %s, %s, 'Pendente')
        """, (c_id, i, data_venc, float(valor or 0.0)))

conn.commit()
print("Todas as parcelas pendentes foram criadas!")
cur.close()
conn.close()
