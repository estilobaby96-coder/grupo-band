import psycopg2
from psycopg2 import extras
import os
import sys
from pathlib import Path

# Garante que a raiz do projeto esteja no path para importar security_gate
# apps/operacional/database.py -> apps -> root
root_path = str(Path(__file__).parent.parent.parent)
if root_path not in sys.path:
    sys.path.append(root_path)

from core.database import get_db_connection, DatabaseSession
from core.services import inventory, auth, sales

def get_connection():
    return get_db_connection()

from core.auth import verify_senha

def verificar_login(usuario, senha):
    return auth.verificar_login_sistema(usuario, senha)

def fetch_loteamentos():
    return inventory.fetch_loteamentos()

def fetch_quadras(l_id):
    return inventory.fetch_quadras(l_id)

def fetch_lotes(q_id):
    return inventory.fetch_lotes(q_id)

def fetch_corretores():
    return auth.fetch_corretores()

def fetch_propostas_pendentes():
    return sales.fetch_propostas_pendentes()

def aprovacao_proposta(p_id):
    sales.approve_proposta(p_id)

def update_status_lote(lote_id, status, corretor_id=None, usuario_id=None, obs=None):
    inventory.update_status_lote(lote_id, status, corretor_id, usuario_id, obs)

def reservar_lote(lote_id, cliente, corretor_id, dias_vencimento=3, obs=None, usuario_id=None):
    inventory.reservar_lote(lote_id, cliente, corretor_id, dias_vencimento, obs, usuario_id)

def fetch_lote_by_id(lote_id):
    return inventory.fetch_lote_by_id(lote_id)

def update_next_contrato(loteamento_id, next_num):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE loteamentos SET next_contrato = %s WHERE id = %s", (next_num, loteamento_id))
    conn.commit()
    cur.close()
    conn.close()

def save_contrato(data):
    return sales.save_contrato(data)

def fetch_contratos(usuario=None):
    return sales.fetch_contratos()

def fetch_contratos_por_corretor(corretor_id):
    import psycopg2.extras as extras
    conn = get_connection()
    cur = conn.cursor(cursor_factory=extras.RealDictCursor)
    query = """
        SELECT c.*, l.nome as loteamento_nome
        FROM contratos c
        LEFT JOIN loteamentos l ON l.id = c.loteamento_id
        WHERE c.corretor_id = %s
        ORDER BY c.data_venda DESC
    """
    cur.execute(query, (corretor_id,))
    res = cur.fetchall()
    cur.close()
    conn.close()
    return res

def fetch_contratos_financeiro():
    import psycopg2.extras as extras
    conn = get_connection()
    cur = conn.cursor(cursor_factory=extras.RealDictCursor)
    query = """
        SELECT c.*, l.nome as loteamento_nome, COALESCE(c.status, 'Ativo') as status_contrato,
               COUNT(p.id) as total_parcelas,
               SUM(CASE WHEN p.status = 'Paga' THEN 1 ELSE 0 END) as parcelas_pagas,
               SUM(CASE WHEN p.status = 'Paga' THEN p.valor_parcela ELSE 0 END) as valor_pago,
               SUM(CASE WHEN p.status = 'Pendente' AND p.data_vencimento < CURRENT_DATE THEN 1 ELSE 0 END) as parcelas_atrasadas,
               SUM(CASE WHEN p.status = 'Pendente' AND p.data_vencimento < CURRENT_DATE THEN p.valor_parcela ELSE 0 END) as valor_atrasado,
               SUM(CASE WHEN p.status = 'Pendente' AND p.data_vencimento >= CURRENT_DATE THEN p.valor_parcela ELSE 0 END) as valor_a_vencer,
               MAX(CASE WHEN p.numero_parcela <= 25 THEN p.data_vencimento ELSE NULL END) as fim_comissao
        FROM contratos c
        LEFT JOIN loteamentos l ON l.id = c.loteamento_id
        LEFT JOIN parcelas p ON p.contrato_id = c.id
        GROUP BY c.id, l.nome
        ORDER BY parcelas_atrasadas DESC, c.data_venda DESC
    """
    try:
        cur.execute(query)
        res = cur.fetchall()
    except Exception as e:
        print("Erro SQL em fetch_contratos_financeiro:", e)
        res = []
    cur.close()
    conn.close()
    return res

def fetch_parcelas(contrato_id):
    import psycopg2.extras as extras
    conn = get_connection()
    cur = conn.cursor(cursor_factory=extras.RealDictCursor)
    cur.execute("SELECT * FROM parcelas WHERE contrato_id = %s ORDER BY numero_parcela ASC", (contrato_id,))
    res = cur.fetchall()
    cur.close()
    conn.close()
    return res

def update_parcela_pagamento(parcela_id, forma_pagamento, banco_recebimento):
    import datetime
    conn = get_connection()
    cur = conn.cursor()
    hoje = datetime.date.today()
    cur.execute('''
        UPDATE parcelas 
        SET status = 'Paga', data_pagamento = %s, forma_pagamento = %s, banco_recebimento = %s
        WHERE id = %s
    ''', (hoje, forma_pagamento, banco_recebimento, parcela_id))
    conn.commit()
    cur.close()
    conn.close()

def update_telefone_whatsapp(contrato_id, novo_telefone):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE contratos SET telefone_whatsapp = %s WHERE id = %s", (novo_telefone, contrato_id))
    conn.commit()
    cur.close()
    conn.close()

def fetch_comissoes_por_periodo(mes, ano):
    return sales.fetch_comissoes_por_periodo(mes, ano)

def fetch_detalhes_comissao_contrato(contrato_id):
    return sales.fetch_detalhes_comissao_contrato(contrato_id)
def cancelar_contrato(contrato_id, operador_id, motivo="Cancelamento solicitado", metodo="Sistema", ordem_judicial=False):
    import datetime
    conn = get_connection()
    cur = conn.cursor()
    hoje = datetime.datetime.now()
    
    try:
        # 1. Buscar dados do contrato para saber os lotes
        cur.execute("SELECT lotes, loteamento_id FROM contratos WHERE id = %s", (contrato_id,))
        c_p = cur.fetchone()
        if not c_p:
            return False, "Contrato não encontrado."
        
        lotes_str = str(c_p[0])
        l_id = c_p[1]
        import re
        # Extrair apenas os números dos lotes (removendo "Lte", etc)
        l_arr = [x.strip() for x in re.split(',| e ', lotes_str) if x.strip()]
        l_numbers = []
        for l in l_arr:
            m = re.search(r'\d+', l)
            if m: l_numbers.append(m.group())
            else: l_numbers.append(l) # fallback
            
        # 2. Atualizar o Contrato
        cur.execute("""
            UPDATE contratos 
            SET status = 'Cancelado', 
                data_cancelamento = %s, 
                motivo_cancelamento = %s, 
                metodo_cancelamento = %s, 
                operador_cancelamento_id = %s, 
                ordem_judicial = %s
            WHERE id = %s
        """, (hoje, motivo, metodo, operador_id, ordem_judicial, contrato_id))
        
        # 3. Atualizar os Lotes
        novo_status = 'Bloqueado' if ordem_judicial else 'Disponível'
        
        # Encontrar os IDs dos lotes baseado no numero e loteamento
        # (Filtra por Vendido para evitar liberar lotes errados se houver duplicidade em quadras diferentes, 
        # embora o ideal fosse ter a quadra_id no contrato).
        cur.execute("""
            UPDATE lotes 
            SET status = %s 
            WHERE id IN (
                SELECT lt.id 
                FROM lotes lt
                JOIN quadras q ON q.id = lt.quadra_id
                WHERE q.loteamento_id = %s 
                AND (lt.numero = ANY(%s) OR lt.numero ILIKE ANY(%s))
                AND lt.status IN ('Vendido', 'Reservado')
            )
        """, (novo_status, l_id, l_numbers, [f"%{n}%" for n in l_numbers]))
        
        conn.commit()
        cur.close()
        conn.close()
        return True, "Contrato cancelado com sucesso."
        
    except Exception as e:
        conn.rollback()
        cur.close()
        conn.close()
        return False, str(e)
