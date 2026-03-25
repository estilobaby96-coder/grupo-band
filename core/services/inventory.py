import psycopg2
from psycopg2 import extras
from core.database import get_db_connection, DatabaseSession, release_db_connection

def fetch_loteamentos():
    """Returns all loteamentos with counts of quadras and lotes."""
    with DatabaseSession() as cur:
        query = """
            SELECT 
                l.id, 
                l.nome,
                l.next_contrato,
                COUNT(DISTINCT q.id) AS total_quadras,
                COUNT(DISTINCT lo.id) AS total_lotes,
                COALESCE(SUM(lo.area_m2), 0) AS area_total_m2
            FROM loteamentos l
            LEFT JOIN quadras q ON q.loteamento_id = l.id
            LEFT JOIN lotes lo ON lo.quadra_id = q.id
            GROUP BY l.id, l.nome, l.next_contrato
            ORDER BY l.nome ASC
        """
        cur.execute(query)
        return cur.fetchall()

def add_loteamento(nome):
    with DatabaseSession() as cur:
        cur.execute("INSERT INTO loteamentos (nome) VALUES (%s) RETURNING id", (nome,))
        return cur.fetchone()['id']

def update_loteamento(l_id, nome):
    with DatabaseSession() as cur:
        cur.execute("UPDATE loteamentos SET nome = %s WHERE id = %s", (nome, l_id))

def delete_loteamento(l_id):
    with DatabaseSession() as cur:
        cur.execute("DELETE FROM loteamentos WHERE id = %s", (l_id,))

# Quadras
def fetch_quadras(loteamento_id):
    with DatabaseSession() as cur:
        cur.execute("SELECT * FROM quadras WHERE loteamento_id = %s ORDER BY numero ASC", (loteamento_id,))
        return cur.fetchall()

def add_quadra(loteamento_id, numero):
    with DatabaseSession() as cur:
        cur.execute("INSERT INTO quadras (loteamento_id, numero) VALUES (%s, %s) RETURNING id", (loteamento_id, numero))
        return cur.fetchone()['id']

def update_quadra(q_id, numero):
    with DatabaseSession() as cur:
        cur.execute("UPDATE quadras SET numero = %s WHERE id = %s", (numero, q_id))

def delete_quadra(q_id):
    with DatabaseSession() as cur:
        cur.execute("DELETE FROM quadras WHERE id = %s", (q_id,))

# Lotes
def fetch_lotes(quadra_id):
    """Returns lotes in a quadra, sorted numerically."""
    with DatabaseSession() as cur:
        # Cast to numeric for natural sort: 1, 2, 10 instead of 1, 10, 2
        query = """
            SELECT * FROM lotes 
            WHERE quadra_id = %s 
            ORDER BY CAST(REGEXP_REPLACE(numero, '[^0-9]', '', 'g') AS INTEGER)
        """
        cur.execute(query, (quadra_id,))
        return cur.fetchall()

def fetch_lote_by_id(lote_id):
    with DatabaseSession() as cur:
        query = """
            SELECT l.*, c.nome as corretor_nome, rc.nome as reserva_corretor_nome,
                   q.numero as quadra_numero, lot.nome as loteamento_nome
            FROM lotes l
            JOIN quadras q ON q.id = l.quadra_id
            JOIN loteamentos lot ON lot.id = q.loteamento_id
            LEFT JOIN corretores c ON c.id = l.corretor_id
            LEFT JOIN corretores rc ON rc.id = l.reserva_corretor_id
            WHERE l.id = %s
        """
        cur.execute(query, (lote_id,))
        return cur.fetchone()

def update_status_lote(lote_id, status, corretor_id=None, usuario_id=None, obs=None):
    with DatabaseSession() as cur:
        # Get current status for audit
        cur.execute("SELECT status FROM lotes WHERE id = %s", (lote_id,))
        res = cur.fetchone()
        old_status = res['status'] if res else 'Desconhecido'

        if status == 'Vendido' and corretor_id:
            cur.execute("UPDATE lotes SET status = %s, corretor_id = %s WHERE id = %s", (status, corretor_id, lote_id))
        elif status == 'Disponível':
            cur.execute("""
                UPDATE lotes SET 
                    status = 'Disponível', 
                    corretor_id = NULL,
                    reserva_cliente = NULL,
                    reserva_data = NULL,
                    reserva_vencimento = NULL,
                    reserva_obs = NULL,
                    reserva_corretor_id = NULL
                WHERE id = %s
            """, (lote_id,))
        else:
            cur.execute("UPDATE lotes SET status = %s WHERE id = %s", (status, lote_id))
        
        # Register in audit history
        cur.execute("""
            INSERT INTO historico_status_lote (lote_id, status_anterior, status_novo, usuario_id, observacao)
            VALUES (%s, %s, %s, %s, %s)
        """, (lote_id, old_status, status, usuario_id, obs))

def update_preco_lote(lote_id, novo_preco_m2, pct_ajuste=0.0):
    with DatabaseSession() as cur:
        cur.execute("SELECT preco_m2 FROM lotes WHERE id = %s", (lote_id,))
        res = cur.fetchone()
        preco_anterior = float(res['preco_m2'] or 0) if res else 0.0
        
        # History
        cur.execute("""
            INSERT INTO historico_precos_lote (lote_id, preco_m2_anterior, preco_m2_novo, percentual_ajuste) 
            VALUES (%s, %s, %s, %s)
        """, (lote_id, preco_anterior, novo_preco_m2, pct_ajuste))
        
        cur.execute("UPDATE lotes SET preco_m2 = %s WHERE id = %s", (novo_preco_m2, lote_id))

def reservar_lote(lote_id, cliente, corretor_id, dias_vencimento=3, obs=None, usuario_id=None):
    from datetime import datetime, timedelta
    vencimento = datetime.now() + timedelta(days=dias_vencimento)
    
    with DatabaseSession() as cur:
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
        
        cur.execute("""
            INSERT INTO historico_status_lote (lote_id, status_anterior, status_novo, usuario_id, observacao)
            VALUES (%s, 'Disponível', 'Reservado', %s, %s)
        """, (lote_id, usuario_id, f"Reserva para {cliente}"))

def update_precos_massa_loteamento(loteamento_id, percentual, filtro="Todos"):
    with DatabaseSession() as cur:
        # Dynamic SQL construction is safe here as constants, 
        # but using boolean logic in SQL is cleaner for "Senior" standard.
        cur.execute("""
            SELECT l.id, l.preco_m2 FROM lotes l
            JOIN quadras q ON l.quadra_id = q.id
            WHERE q.loteamento_id = %s 
              AND (%s = 'Todos' 
                   OR (%s = 'Frente a Pista' AND l.frente_pista = TRUE)
                   OR (%s = 'Demais Lotes' AND (l.frente_pista = FALSE OR l.frente_pista IS NULL)))
        """, (loteamento_id, filtro, filtro, filtro))
        lotes = cur.fetchall()
        
        for lote in lotes:
            p_ant = float(lote['preco_m2'] or 0)
            if p_ant > 0:
                p_nov = p_ant * (1 + (percentual / 100))
                cur.execute("""
                    INSERT INTO historico_precos_lote (lote_id, preco_m2_anterior, preco_m2_novo, percentual_ajuste) 
                    VALUES (%s, %s, %s, %s)
                """, (lote['id'], p_ant, p_nov, percentual))
                cur.execute("UPDATE lotes SET preco_m2 = %s WHERE id = %s", (p_nov, lote['id']))
        return len(lotes)
