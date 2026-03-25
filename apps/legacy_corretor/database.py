import psycopg2
from psycopg2 import extras
import os
import sys
from pathlib import Path

# Garante que a raiz do projeto esteja no path para importar security_gate
root_path = str(Path(__file__).parent.parent)
if root_path not in sys.path:
    sys.path.append(root_path)

from core.database import get_db_connection

def get_connection():
    return get_db_connection()

def fetch_loteamentos():
    conn = get_connection()
    cur = conn.cursor(cursor_factory=extras.RealDictCursor)
    query = """
        SELECT 
            l.id, 
            l.nome,
            COUNT(DISTINCT q.id) AS total_quadras,
            COUNT(DISTINCT lo.id) AS total_lotes,
            COALESCE(SUM(lo.area_m2), 0) AS area_total_m2
        FROM loteamentos l
        LEFT JOIN quadras q ON q.loteamento_id = l.id
        LEFT JOIN lotes lo ON lo.quadra_id = q.id
        GROUP BY l.id, l.nome
        ORDER BY l.nome ASC
    """
    cur.execute(query)
    data = cur.fetchall()
    cur.close()
    conn.close()
    return data

def add_loteamento(nome):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO loteamentos (nome) VALUES (%s) RETURNING id", (nome,))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return new_id

def update_loteamento(l_id, nome):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE loteamentos SET nome = %s WHERE id = %s", (nome, l_id))
    conn.commit()
    cur.close()
    conn.close()

def delete_loteamento(l_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM loteamentos WHERE id = %s", (l_id,))
    conn.commit()
    cur.close()
    conn.close()

# Quadras
def fetch_quadras(loteamento_id):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=extras.RealDictCursor)
    cur.execute("SELECT * FROM quadras WHERE loteamento_id = %s ORDER BY numero ASC", (loteamento_id,))
    data = cur.fetchall()
    cur.close()
    conn.close()
    return data

def add_quadra(loteamento_id, numero):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO quadras (loteamento_id, numero) VALUES (%s, %s) RETURNING id", (loteamento_id, numero))
    new_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return new_id

def update_quadra(q_id, numero):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE quadras SET numero = %s WHERE id = %s", (numero, q_id))
    conn.commit()
    cur.close()
    conn.close()

def delete_quadra(q_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM quadras WHERE id = %s", (q_id,))
    conn.commit()
    cur.close()
    conn.close()

# Lotes
def fetch_lotes(quadra_id):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=extras.RealDictCursor)
    cur.execute("SELECT * FROM lotes WHERE quadra_id = %s ORDER BY numero ASC", (quadra_id,))
    data = cur.fetchall()
    cur.close()
    conn.close()
    return data

def add_lote(quadra_id, numero, area_m2, frente_pista=False):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO lotes (quadra_id, numero, area_m2, preco_m2, frente_pista) VALUES (%s, %s, %s, 0.00, %s)", (quadra_id, numero, area_m2, frente_pista))
    conn.commit()
    cur.close()
    conn.close()

def update_lote(lot_id, numero, area_m2, frente_pista=False):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE lotes SET numero = %s, area_m2 = %s, frente_pista = %s WHERE id = %s", (numero, area_m2, frente_pista, lot_id))
    conn.commit()
    cur.close()
    conn.close()

def delete_lote(lot_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM lotes WHERE id = %s", (lot_id,))
    conn.commit()
    cur.close()
    conn.close()

def update_preco_lote(lote_id, novo_preco_m2, pct_ajuste=0.0):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=extras.RealDictCursor)
    
    # Get current price
    cur.execute("SELECT preco_m2 FROM lotes WHERE id = %s", (lote_id,))
    res = cur.fetchone()
    if res:
        preco_anterior = float(res['preco_m2'] or 0)
        
        # Insert into history
        cur.execute("""
            INSERT INTO historico_precos_lote (lote_id, preco_m2_anterior, preco_m2_novo, percentual_ajuste) 
            VALUES (%s, %s, %s, %s)
        """, (lote_id, preco_anterior, novo_preco_m2, pct_ajuste))
        
        # Update lote
        cur.execute("UPDATE lotes SET preco_m2 = %s WHERE id = %s", (novo_preco_m2, lote_id))
        
    conn.commit()
    cur.close()
    conn.close()

def update_status_lote(lote_id, status, corretor_id=None):
    conn = get_connection()
    cur = conn.cursor()
    if status == 'Vendido' and corretor_id:
        cur.execute("UPDATE lotes SET status = %s, corretor_id = %s WHERE id = %s", (status, corretor_id, lote_id))
    elif status == 'Disponível':
        # Reset corretor_id when lot becomes available again
        cur.execute("UPDATE lotes SET status = %s, corretor_id = NULL WHERE id = %s", (status, lote_id))
    else:
        cur.execute("UPDATE lotes SET status = %s WHERE id = %s", (status, lote_id))
    conn.commit()
    cur.close()
    conn.close()

def fetch_historico_precos(lote_id):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=extras.RealDictCursor)
    cur.execute("SELECT * FROM historico_precos_lote WHERE lote_id = %s ORDER BY data_alteracao DESC", (lote_id,))
    data = cur.fetchall()
    cur.close()
    conn.close()
    return data

def update_precos_massa_loteamento(loteamento_id, percentual, filtro="Todos"):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=extras.RealDictCursor)
    
    cond_frente_pista = ""
    if filtro == "Frente a Pista":
        cond_frente_pista = " AND l.frente_pista = TRUE "
    elif filtro == "Demais Lotes":
        cond_frente_pista = " AND (l.frente_pista = FALSE OR l.frente_pista IS NULL) "
        
    query = f"""
        SELECT l.id, l.preco_m2 
        FROM lotes l
        JOIN quadras q ON l.quadra_id = q.id
        WHERE q.loteamento_id = %s {cond_frente_pista}
    """
    
    cur.execute(query, (loteamento_id,))
    lotes_afetados = cur.fetchall()
    
    for lote in lotes_afetados:
        preco_atual = float(lote['preco_m2'] or 0)
        if preco_atual > 0:
            novo_preco = preco_atual * (1 + (percentual / 100))
            
            # Insere histórico
            cur.execute("""
                INSERT INTO historico_precos_lote (lote_id, preco_m2_anterior, preco_m2_novo, percentual_ajuste) 
                VALUES (%s, %s, %s, %s)
            """, (lote['id'], preco_atual, novo_preco, percentual))
            
            # Atualiza lote
            cur.execute("UPDATE lotes SET preco_m2 = %s WHERE id = %s", (novo_preco, lote['id']))
            
    conn.commit()
    cur.close()
    conn.close()
    return len(lotes_afetados)

# Usuários do Sistema
def fetch_usuarios():
    conn = get_connection()
    cur = conn.cursor(cursor_factory=extras.RealDictCursor)
    cur.execute("SELECT * FROM usuarios_sistema ORDER BY nome ASC")
    data = cur.fetchall()
    cur.close()
    conn.close()
    return data

def add_usuario(nome, usuario, senha, cargo):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO usuarios_sistema (nome, usuario, senha, cargo) VALUES (%s, %s, %s, %s)", (nome, usuario, senha, cargo))
    conn.commit()
    cur.close()
    conn.close()

def update_usuario(u_id, nome, usuario, senha, cargo):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE usuarios_sistema SET nome = %s, usuario = %s, senha = %s, cargo = %s WHERE id = %s", (nome, usuario, senha, cargo, u_id))
    conn.commit()
    cur.close()
    conn.close()

def delete_usuario(u_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM usuarios_sistema WHERE id = %s", (u_id,))
    conn.commit()
    cur.close()
    conn.close()

# Corretores
def fetch_corretores():
    conn = get_connection()
    cur = conn.cursor(cursor_factory=extras.RealDictCursor)
    cur.execute("SELECT * FROM corretores ORDER BY nome ASC")
    res = cur.fetchall()
    cur.close()
    conn.close()
    return res

def fetch_comissoes_por_periodo(mes, ano, internal_only=True):
    """
    Busca todas as parcelas PAGAS cujo VENCIMENTO cai no mês/ano (Reference Month).
    Inclui também o Sinal/Entrada (Adesão/Ativação) dos contratos vendidos no período.
    """
    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    
    filter_clausula = "IS NULL" if internal_only else "IS NOT NULL"
    
    # 1. Buscar Parcelas (1 a 25) cujo vencimento é no mês selecionado e estão pagas
    query_parc = f"""
    SELECT 
        p.*, 
        c.numero_contrato, 
        c.comprador_nome, 
        c.corretor_id,
        corr.nome as corretor_nome,
        l.nome as loteamento_nome,
        'Parcela' as tipo_item
    FROM parcelas p
    JOIN contratos c ON c.id = p.contrato_id
    LEFT JOIN corretores corr ON corr.id = c.corretor_id
    LEFT JOIN loteamentos l ON l.id = c.loteamento_id
    WHERE 
        EXTRACT(MONTH FROM p.data_vencimento) = %s 
        AND EXTRACT(YEAR FROM p.data_vencimento) = %s
        AND p.numero_parcela <= 25
        AND c.corretor_id {filter_clausula}
    ORDER BY p.data_vencimento ASC
    """
    cur.execute(query_parc, (mes, ano))
    res_parc = cur.fetchall()

    # 2. Buscar Sinal/Entrada (Ativação) dos contratos daquele mês
    query_sinais = f"""
    SELECT 
        c.id as contrato_id,
        c.numero_contrato,
        c.comprador_nome,
        c.sinal_entrada as valor_parcela,
        c.data_venda as data_pagamento,
        c.data_venda as data_vencimento,
        c.corretor_id,
        corr.nome as corretor_nome,
        l.nome as loteamento_nome,
        0 as numero_parcela,
        'Sinal/Entrada' as forma_pagamento,
        '-' as banco_recebimento,
        'Sinal/Ativação' as tipo_item
    FROM contratos c
    LEFT JOIN corretores corr ON corr.id = c.corretor_id
    LEFT JOIN loteamentos l ON l.id = c.loteamento_id
    WHERE 
        EXTRACT(MONTH FROM c.data_venda) = %s 
        AND EXTRACT(YEAR FROM c.data_venda) = %s
        AND c.sinal_entrada > 0
        AND c.corretor_id {filter_clausula}
    """
    cur.execute(query_sinais, (mes, ano))
    res_sinais = cur.fetchall()

    res_total = list(res_parc) + list(res_sinais)
    
    cur.close()
    conn.close()
    return res_total

def fetch_detalhes_comissao_contrato(contrato_id):
    """
    Retorna as datas previstas de início e fim da comissão (1ª a 25ª parcela).
    """
    conn = get_connection()
    cur = conn.cursor(cursor_factory=extras.RealDictCursor)
    
    query = """
    SELECT 
        MIN(data_vencimento) as inicio,
        MAX(data_vencimento) as fim
    FROM parcelas 
    WHERE contrato_id = %s AND numero_parcela <= 25
    """
    cur.execute(query, (contrato_id,))
    res = cur.fetchone()
    cur.close()
    conn.close()
    return res

def fetch_comissoes_geral(internal_only=True):
    """
    Busca todas as comissoes pagas na história (Parcelas 1-25 + Sinais).
    """
    conn = get_connection()
    cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
    
    filter_clausula = "IS NULL" if internal_only else "IS NOT NULL"
    
    query = f"""
    SELECT 
        p.id,
        p.contrato_id,
        c.numero_contrato,
        c.comprador_nome,
        p.valor_parcela,
        p.data_pagamento,
        p.data_vencimento,
        p.numero_parcela,
        p.forma_pagamento,
        p.banco_recebimento,
        c.corretor_id,
        corr.nome as corretor_nome,
        'Parcela' as tipo_item
    FROM parcelas p
    JOIN contratos c ON c.id = p.contrato_id
    LEFT JOIN corretores corr ON corr.id = c.corretor_id
    WHERE 
        p.status = 'Paga' 
        AND p.numero_parcela <= 25
        AND c.corretor_id {filter_clausula}
    UNION ALL
    SELECT 
        c.id,
        c.id as contrato_id,
        c.numero_contrato,
        c.comprador_nome,
        c.sinal_entrada as valor_parcela,
        c.data_venda as data_pagamento,
        c.data_venda as data_vencimento,
        0 as numero_parcela,
        'Sinal/Entrada' as forma_pagamento,
        '-' as banco_recebimento,
        c.corretor_id,
        corr.nome as corretor_nome,
        'Sinal/Ativação' as tipo_item
    FROM contratos c
    LEFT JOIN corretores corr ON corr.id = c.corretor_id
    WHERE 
        c.sinal_entrada > 0
        AND c.corretor_id {filter_clausula}
    ORDER BY data_vencimento DESC
    """
    cur.execute(query)
    res = cur.fetchall()
    cur.close()
    conn.close()
    return res

def add_corretor(nome, creci):
    try:
        conn = get_connection()
        cur = conn.cursor()
        # username and senha are required in this existing table. Let's use creci as username.
        cur.execute("INSERT INTO corretores (nome, creci, username, senha) VALUES (%s, %s, %s, %s)", 
                   (nome, creci, creci, 'band@123'))
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Erro ao cadastrar corretor: {e}")
        raise e

def update_corretor(c_id, nome, creci):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE corretores SET nome = %s, creci = %s WHERE id = %s", (nome, creci, c_id))
    conn.commit()
    cur.close()
    conn.close()

def delete_corretor(c_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM corretores WHERE id = %s", (c_id,))
    conn.commit()
    cur.close()
    conn.close()

def fetch_contratos_cancelados(loteamento_id=None, busca=""):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=extras.RealDictCursor)
    query = """
        SELECT c.*, l.nome as loteamento_nome, u.nome as nome_operador,
               (SELECT SUM(valor_parcela) FROM parcelas WHERE contrato_id = c.id AND status = 'Paga') as total_pago,
               (SELECT COUNT(id) FROM parcelas WHERE contrato_id = c.id AND status = 'Paga') as qtd_pagas
        FROM contratos c
        LEFT JOIN loteamentos l ON l.id = c.loteamento_id
        LEFT JOIN usuarios_sistema u ON u.id = c.operador_cancelamento_id
        WHERE c.status = 'Cancelado'
    """
    params = []
    if loteamento_id:
        query += " AND c.loteamento_id = %s"
        params.append(loteamento_id)
    if busca:
        query += " AND (c.comprador_nome ILIKE %s OR c.numero_contrato ILIKE %s)"
        params.extend([f"%{busca}%", f"%{busca}%"])
        
    query += " ORDER BY c.data_cancelamento DESC"
    cur.execute(query, tuple(params))
    res = cur.fetchall()
    cur.close()
    conn.close()
    return res

def fetch_detalhes_contrato_cancelado(contrato_id):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=extras.RealDictCursor)
    # Contrato
    cur.execute("""
        SELECT c.*, l.nome as loteamento_nome, u.nome as nome_operador
        FROM contratos c
        LEFT JOIN loteamentos l ON l.id = c.loteamento_id
        LEFT JOIN usuarios_sistema u ON u.id = c.operador_cancelamento_id
        WHERE c.id = %s
    """, (contrato_id,))
    contrato = cur.fetchone()
    
    # Parcelas
    cur.execute("SELECT * FROM parcelas WHERE contrato_id = %s ORDER BY numero_parcela ASC", (contrato_id,))
    parcelas = cur.fetchall()
    
    cur.close()
    conn.close()
    return contrato, parcelas
