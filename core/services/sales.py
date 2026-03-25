import datetime
from core.database import DatabaseSession

def add_months(sourcedate, months):
    import calendar
    month = sourcedate.month - 1 + months
    year = sourcedate.year + month // 12
    month = month % 12 + 1
    day = sourcedate.day
    max_day = calendar.monthrange(year, month)[1]
    return datetime.date(year, month, day if day <= max_day else max_day)

def check_duplicate_contrato(num_contrato):
    with DatabaseSession() as cur:
        cur.execute("SELECT id FROM contratos WHERE numero_contrato = %s", (num_contrato,))
        return cur.fetchone() is not None

def save_contrato(data):
    with DatabaseSession() as cur:
        cur.execute("""
            INSERT INTO contratos (
                numero_contrato, loteamento_id, lotes, valor_total, sinal_entrada, 
                qtd_parcelas, valor_parcela, vencimento_inicial, comprador_nome, 
                comprador_cpf, comprador_telefone, comprador_cep, comprador_logradouro, 
                comprador_numero, comprador_bairro, comprador_cidade, vendedor_usuario, 
                corretor_id, metragem, data_venda, quadra, comprador_email, metragem_unitaria
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            ) RETURNING id
        """, (
            data.get('numero_contrato'), data.get('loteamento_id'), data.get('lotes'),
            data.get('valor_total'), data.get('sinal_entrada'), data.get('qtd_parcelas'),
            data.get('valor_parcela'), data.get('vencimento_inicial'), data.get('comprador_nome'),
            data.get('comprador_cpf'), data.get('comprador_telefone'), data.get('comprador_cep'),
            data.get('comprador_logradouro'), data.get('comprador_numero'), data.get('comprador_bairro'),
            data.get('comprador_cidade'), data.get('vendedor_usuario'), data.get('corretor_id'),
            data.get('metragem'), data.get('data_venda'), data.get('quadra'),
            data.get('comprador_email'), data.get('metragem_unitaria')
        ))
        c_id = cur.fetchone()['id']
        
        # Generation of Installments (Parcelas)
        qtd = int(data.get('qtd_parcelas', 1))
        valor_parc = float(data.get('valor_parcela', 0.0))
        vi_str = str(data.get('vencimento_inicial', '')).strip()
        
        try:
            d, m, y = map(int, vi_str.split('/'))
            data_base = datetime.date(y, m, d)
        except:
            data_base = datetime.date.today() + datetime.timedelta(days=30)
            
        for i in range(1, qtd + 1):
            data_venc = add_months(data_base, i - 1)
            cur.execute("""
                INSERT INTO parcelas (contrato_id, numero_parcela, data_vencimento, valor_parcela, status)
                VALUES (%s, %s, %s, %s, 'Pendente')
            """, (c_id, i, data_venc, valor_parc))
        
        # Update Loteamento next num if it was the last one
        return c_id

def fetch_contratos(corretor_id=None, query=""):
    with DatabaseSession() as cur:
        where = ""
        params = []
        if corretor_id:
            where = " WHERE c.corretor_id = %s "
            params.append(corretor_id)
        
        if query:
            connector = " AND " if where else " WHERE "
            where += f"{connector} (c.comprador_nome ILIKE %s OR c.numero_contrato ILIKE %s)"
            params.extend([f"%{query}%", f"%{query}%"])

        cur.execute(f"""
            SELECT c.*, l.nome as loteamento_nome, 
                   COALESCE(c.status, 'Ativo') as status_contrato,
                   (SELECT COUNT(*) FROM parcelas WHERE contrato_id = c.id) as total_parcelas,
                   (SELECT COUNT(*) FROM parcelas WHERE contrato_id = c.id AND status = 'Paga') as parcelas_pagas
            FROM contratos c 
            LEFT JOIN loteamentos l ON l.id = c.loteamento_id 
            {where}
            ORDER BY c.data_venda DESC
        """, tuple(params))
        return cur.fetchall()

def fetch_propostas_pendentes():
    with DatabaseSession() as cur:
        cur.execute("""
            SELECT p.*, l.nome as loteamento_nome
            FROM propostas_corretor p
            LEFT JOIN loteamentos l ON l.id = p.loteamento_id
            WHERE p.status = 'Aguardando Operacional'
            ORDER BY p.data_envio ASC
        """)
        return cur.fetchall()

def approve_proposta(p_id):
    with DatabaseSession() as cur:
        cur.execute("UPDATE propostas_corretor SET status = 'Aprovado / Contrato Gerado' WHERE id = %s", (p_id,))

def fetch_comissoes_por_periodo(mes, ano):
    with DatabaseSession() as cur:
        query = """
            SELECT 
                p.*, c.numero_contrato, c.comprador_nome, c.corretor_id,
                corr.nome as corretor_nome, l.nome as loteamento_nome
            FROM parcelas p
            JOIN contratos c ON c.id = p.contrato_id
            LEFT JOIN corretores corr ON corr.id = c.corretor_id
            LEFT JOIN loteamentos l ON l.id = c.loteamento_id
            WHERE 
                p.status = 'Paga' 
                AND EXTRACT(MONTH FROM p.data_pagamento) = %s 
                AND EXTRACT(YEAR FROM p.data_pagamento) = %s
                AND p.numero_parcela <= 25
            ORDER BY p.data_pagamento ASC
        """
        cur.execute(query, (mes, ano))
        return cur.fetchall()
