import psycopg2
from psycopg2 import extras
import os
import sys
from pathlib import Path

import sys
import os
from pathlib import Path

# Adiciona o diretorio raiz do portal para carregar scripts
# apps/admin/database.py -> apps -> root
root_path = str(Path(__file__).parent.parent.parent)
if root_path not in sys.path:
    sys.path.append(root_path)

from core.database import get_db_connection, DatabaseSession
from core.services import inventory, auth

def get_connection():
    return get_db_connection()

def fetch_loteamentos():
    return inventory.fetch_loteamentos()

def add_loteamento(nome):
    return inventory.add_loteamento(nome)

def update_loteamento(l_id, nome):
    inventory.update_loteamento(l_id, nome)

def delete_loteamento(l_id):
    inventory.delete_loteamento(l_id)

# Quadras
def fetch_quadras(loteamento_id):
    return inventory.fetch_quadras(loteamento_id)

def add_quadra(loteamento_id, numero):
    return inventory.add_quadra(loteamento_id, numero)

def update_quadra(q_id, numero):
    inventory.update_quadra(q_id, numero)

def delete_quadra(q_id):
    inventory.delete_quadra(q_id)

# Lotes
from core.utils.redis_cache import get_cached_disponibilidade, set_cached_disponibilidade

def fetch_lotes(quadra_id):
    return inventory.fetch_lotes(quadra_id)

def add_lote(quadra_id, numero, area_m2, frente_pista=False):
    inventory.add_lote(quadra_id, numero, area_m2, frente_pista)

def update_lote(lot_id, numero, area_m2, frente_pista=False):
    inventory.update_lote(lot_id, numero, area_m2, frente_pista)

def delete_lote(lot_id):
    inventory.delete_lote(lot_id)

def fetch_lote_by_id(lote_id):
    return inventory.fetch_lote_by_id(lote_id)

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

def update_status_lote(lote_id, status, corretor_id=None, usuario_id=None, obs=None):
    conn = get_connection()
    cur = conn.cursor(cursor_factory=extras.RealDictCursor)
    
    # Busca status atual para o histórico
    cur.execute("SELECT status FROM lotes WHERE id = %s", (lote_id,))
    res = cur.fetchone()
    old_status = res['status'] if res else 'Desconhecido'

    if status == 'Vendido' and corretor_id:
        cur.execute("UPDATE lotes SET status = %s, corretor_id = %s WHERE id = %s", (status, corretor_id, lote_id))
    elif status == 'Disponível':
        # Reset total ao voltar para disponível
        cur.execute("""
            UPDATE lotes SET 
                status = %s, 
                corretor_id = NULL,
                reserva_cliente = NULL,
                reserva_data = NULL,
                reserva_vencimento = NULL,
                reserva_obs = NULL,
                reserva_corretor_id = NULL
            WHERE id = %s
        """, (status, lote_id))
    else:
        cur.execute("UPDATE lotes SET status = %s WHERE id = %s", (status, lote_id))
    
    # Registrar no histórico de auditoria
    cur.execute("""
        INSERT INTO historico_status_lote (lote_id, status_anterior, status_novo, usuario_id, observacao)
        VALUES (%s, %s, %s, %s, %s)
    """, (lote_id, old_status, status, usuario_id, obs))
    
    conn.commit()
    cur.close()
    conn.close()

def reservar_lote(lote_id, cliente, corretor_id, dias_vencimento=3, obs=None, usuario_id=None):
    conn = get_connection()
    cur = conn.cursor()
    
    from datetime import datetime, timedelta
    vencimento = datetime.now() + timedelta(days=dias_vencimento)
    
    cur.execute("""
        UPDATE lotes SET 
            status = 'Reservado',
            reserva_cliente = %s,
            reserva_data = CURRENT_TIMESTAMP,
            reserva_vencimento = %s,
            reserva_corretor_id = %s,
            reserva_obs = %s
        WHERE id = %s
    """, (cliente, vencimento, corretor_id, obs, lote_id))
    
    # Auditoria
    cur.execute("""
        INSERT INTO historico_status_lote (lote_id, status_anterior, status_novo, usuario_id, observacao)
        VALUES (%s, 'Disponível', 'Reservado', %s, %s)
    """, (lote_id, usuario_id, f"Reserva para {cliente}"))
    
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

from core.auth import verify_senha as verificar_senha, hash_senha

def verificar_login(usuario, senha):
    return auth.verificar_login_sistema(usuario, senha)

def add_usuario(nome, usuario, senha, cargo):
    auth.add_usuario(nome, usuario, senha, cargo)

def update_usuario(u_id, nome, usuario, senha, cargo):
    auth.update_usuario(u_id, nome, usuario, senha, cargo)

def delete_usuario(u_id):
    auth.delete_usuario(u_id)

# Corretores
def fetch_corretores():
    return auth.fetch_corretores()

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

def fetch_corretores():
    conn = get_connection()
    cur = conn.cursor(cursor_factory=extras.RealDictCursor)
    cur.execute("SELECT * FROM corretores ORDER BY nome ASC")
    res = cur.fetchall()
    cur.close()
    conn.close()
    return res

def add_corretor(nome, creci, cpf=None, whatsapp=None, username=None, senha=None):
    return auth.add_corretor(nome, creci, cpf, whatsapp, username, senha)

def update_corretor(c_id, nome, creci, cpf=None, whatsapp=None, username=None, senha=None):
    auth.update_corretor(c_id, nome, creci, cpf, whatsapp, username, senha)

def delete_corretor(c_id):
    auth.delete_corretor(c_id)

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
