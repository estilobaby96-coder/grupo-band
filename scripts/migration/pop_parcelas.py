import psycopg2
import datetime

conn = psycopg2.connect(dbname='grupoband', user='postgres', password='postgres', host='localhost', port='5432')
cur = conn.cursor()

# Encontrar o contrato da Monica
cur.execute("SELECT id, qtd_parcelas, valor_parcela, vencimento_inicial FROM contratos WHERE comprador_nome ILIKE '%MONICA%'")
res = cur.fetchone()

if res:
    c_id, qtd, valor, v_ini = res
    print(f"Contrato da Monica encontrado: ID {c_id}")
    
    # Criar parcelas
    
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
        
    try:
        d, m, y = map(int, str(v_ini).split('/'))
        data_base = datetime.date(y, m, d)
    except:
        data_base = datetime.date.today() + datetime.timedelta(days=30)
        
    if qtd == 0 or qtd is None: qtd = 12
    
    for i in range(1, int(qtd) + 1):
        data_venc = add_months(data_base, i - 1)
        cur.execute("""
            INSERT INTO parcelas (contrato_id, numero_parcela, data_vencimento, valor_parcela, status)
            VALUES (%s, %s, %s, %s, 'Pendente')
        """, (c_id, i, data_venc, float(valor or 0.0)))
        
    conn.commit()
    print("Parcelas inseridas com sucesso!")
else:
    print("Contrato não encontrado.")
cur.close()
conn.close()
