import psycopg2
from security_gate import get_db_url
from psycopg2.extras import RealDictCursor

def sync_database():
    print("Iniciando Sincronização Global de Status de Lotes...")
    conn = psycopg2.connect(get_db_url(), cursor_factory=RealDictCursor)
    cur = conn.cursor()
    
    # 1. Resolver caso específico VIVENDA DAS FLORES 3 - Q1 - L1
    cur.execute("""
        UPDATE lotes 
        SET status = 'Vendido' 
        WHERE id IN (
            SELECT l.id 
            FROM lotes l
            JOIN quadras q ON l.quadra_id = q.id
            JOIN loteamentos lt ON q.loteamento_id = lt.id
            WHERE lt.nome ILIKE '%VIVENDA DAS FLORES - 3ª ETAPA%'
              AND q.numero = '1'
              AND l.numero = '1'
        )
    """)
    print(f"Lote específico (Vivenda 3, Q1, L1) atualizado para 'Vendido'.")

    # 2. Sincronização Geral: Marcar como Vendido todos com Contrato Ativo
    # Nota: Contratos antigos podem não ter o lote_id direto, vou buscar os que tem lote_id preenchido.
    # Mas no sistema do cliente, muitos contratos usam os campos 'unidade', 'quadra' etc.
    # Vou focar nos que tem vínculo de ID se existir, ou fazer por nome se necessário.
    
    # Vamos verificar se a tabela contratos tem lote_id
    cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='contratos' AND column_name='lote_id'")
    has_lote_id = cur.fetchone()
    
    if has_lote_id:
        cur.execute("""
            UPDATE lotes 
            SET status = 'Vendido' 
            WHERE id IN (SELECT lote_id FROM contratos WHERE status = 'Ativo')
              AND status != 'Vendido'
        """)
        print(f"Status de lotes sincronizados via 'lote_id' em contratos ativos: {cur.rowcount} alterados.")
    else:
        print("Tabela contratos não possui link direto 'lote_id'. Sincronização por nome de quadra/lote necessária.")
        # Como o sistema do cliente é complexo, vou varrer os contratos ativos e tentar achar o lote
        cur.execute("SELECT id, quadra, lotes, loteamento_id FROM contratos WHERE status = 'Ativo'")
        contratos = cur.fetchall()
        for c in contratos:
            # Tentar achar o lote no mapa
            cur.execute("""
                UPDATE lotes l
                SET status = 'Vendido'
                FROM quadras q
                WHERE l.quadra_id = q.id
                  AND q.loteamento_id = %s
                  AND q.numero = %s
                  AND l.numero = %s
                  AND l.status != 'Vendido'
            """, (c['loteamento_id'], c['quadra'], c['lotes']))
            if cur.rowcount > 0:
                print(f" -> Lote {c['lotes']} Q{c['quadra']} sincronizado para 'Vendido'.")

    # 3. Marcar como Reservado os que tem reserva ativa e não estão vendidos
    cur.execute("""
        UPDATE lotes 
        SET status = 'Reservado' 
        WHERE id IN (SELECT lote_id FROM reservas WHERE status = 'Ativa' AND data_expira > NOW())
          AND status = 'Disponível'
    """)
    print(f"Status de lotes sincronizados com Reservas Ativas: {cur.rowcount} alterados.")

    conn.commit()
    cur.close()
    conn.close()
    print("Sincronização concluída!")

if __name__ == "__main__":
    sync_database()
