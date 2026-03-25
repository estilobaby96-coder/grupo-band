import psycopg2
from security_gate import get_db_url
from datetime import datetime, timedelta

def fix_access():
    print("Iniciando reparo de acesso dos corretores...")
    conn = psycopg2.connect(get_db_url())
    cur = conn.cursor()
    
    # 1. Busca corretores que não tem assinatura
    cur.execute("""
        SELECT id, nome FROM corretores 
        WHERE id NOT IN (SELECT corretor_id FROM assinaturas_corretor)
    """)
    faltantes = cur.fetchall()
    
    if not faltantes:
        print("Todos os corretores já possuem assinaturas.")
    else:
        print(f"Detectados {len(faltantes)} corretores sem acesso. Ativando...")
        expira = datetime.now() + timedelta(days=365)
        for cid, nome in faltantes:
            print(f" -> Ativando: {nome}")
            cur.execute("""
                INSERT INTO assinaturas_corretor (corretor_id, data_expiracao, status, valor_mensal)
                VALUES (%s, %s, 'Ativo', 0.00)
            """, (cid, expira))
        
        conn.commit()
        print("Reparo concluído com sucesso!")
        
    cur.close()
    conn.close()

if __name__ == "__main__":
    fix_access()
