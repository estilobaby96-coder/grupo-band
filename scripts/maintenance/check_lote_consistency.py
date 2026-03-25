import psycopg2
from security_gate import get_db_url
from psycopg2.extras import RealDictCursor

def check_consistency():
    conn = psycopg2.connect(get_db_url(), cursor_factory=RealDictCursor)
    cur = conn.cursor()
    
    loteamento_nome = "VIVENDA DAS FLORES - 3ª ETAPA"
    quadra_num = "1"
    lote_num = "1"
    
    print(f"--- Diagnóstico: {loteamento_nome} | Quadra {quadra_num} | Lote {lote_num} ---\n")
    
    # 1. Buscar o ID do Loteamento
    cur.execute("SELECT id FROM loteamentos WHERE nome ILIKE %s", (f"%{loteamento_nome}%",))
    lot_res = cur.fetchone()
    if not lot_res:
        print("Erro: Loteamento não encontrado.")
        return
    lid = lot_res['id']
    
    # 2. Buscar o ID da Quadra e do Lote
    cur.execute("""
        SELECT l.id, l.status, q.numero as quadra_nome, l.numero as lote_nome
        FROM lotes l
        JOIN quadras q ON l.quadra_id = q.id
        WHERE q.loteamento_id = %s AND q.numero ILIKE %s AND l.numero ILIKE %s
    """, (lid, f"%{quadra_num}%", f"%{lote_num}%"))
    lote_data = cur.fetchone()
    
    if not lote_data:
        print("Erro: Lote não encontrado no mapa.")
    else:
        print(f"Status Atual na tabela 'lotes': {lote_data['status']}")
        print(f"ID do Lote: {lote_data['id']}")

    # 3. Buscar Contratos vinculados a este loteamento e lote
    # Nota: A tabela contratos pode armazenar os números dos lotes como string (ex: '1') ou ter uma relação
    # Vou buscar pelo nome do comprador e loteamento para ter certeza
    print("\n--- Buscando Contratos Referentes ---")
    cur.execute("""
        SELECT id, numero_contrato, comprador_nome, status, lotes, data_venda
        FROM contratos 
        WHERE loteamento_id = %s AND (lotes ILIKE %s OR lotes ILIKE %s)
    """, (lid, f"%{lote_num}%", f"%Lote {lote_num}%"))
    contratos = cur.fetchall()
    
    if not contratos:
        print("Nenhum contrato encontrado para este lote!")
    else:
        for c in contratos:
            print(f"Contrato: {c['numero_contrato']} | Comprador: {c['comprador_nome']} | Status: {c['status']} | Lotes no Contrato: {c['lotes']}")

    # 4. Verificar Reservas
    print("\n--- Buscando Reservas Ativas ---")
    cur.execute("""
        SELECT * FROM reservas WHERE lote_id = %s AND status = 'Ativa'
    """, (lote_data['id'] if lote_data else 0,))
    reservas = cur.fetchall()
    if reservas:
        for r in reservas:
            print(f"Reserva Ativa detectada! Expira em: {r['data_expira']}")
    else:
        print("Nenhuma reserva ativa encontrada.")

    cur.close()
    conn.close()

if __name__ == "__main__":
    check_consistency()
