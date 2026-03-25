import psycopg2
from security_gate import get_db_url
from psycopg2.extras import RealDictCursor

def cleanup_test_data():
    print("--- INICIANDO LIMPEZA DE DADOS DE TESTE ---")
    conn = psycopg2.connect(get_db_url(), cursor_factory=RealDictCursor)
    cur = conn.cursor()
    
    try:
        # 1. Deletar Parcelas (Dependem de contratos)
        # Nota: Usamos EXCEPTIONS silenciosas por causa de tabelas que podem não existir no Neon atual
        def safe_delete(table):
            try:
                cur.execute(f"DELETE FROM {table}")
                print(f" -> Tabela '{table}' limpa: {cur.rowcount} registros.")
            except:
                conn.rollback()
                print(f" -> Tabela '{table}' não encontrada ou erro ao limpar.")

        safe_delete("parcelas")
        safe_delete("vendas")
        safe_delete("propostas_corretor")
        safe_delete("reservas")
        safe_delete("contratos")
        safe_delete("agendamentos")
        safe_delete("agenda_corretor")
        safe_delete("historico_status_lote")

        # 6. Resetar Status de Todos os Lotes para 'Disponível'
        cur.execute("UPDATE lotes SET status = 'Disponível'")
        print(f" -> Status de todos os lotes resetados para 'Disponível'.")

        # 7. Resetar numeração de contratos nos loteamentos para 01/2026
        cur.execute("UPDATE loteamentos SET next_contrato = '01/2026'")
        print(f" -> Numeração de próximos contratos resetada para '01/2026'.")

        conn.commit()
        print("\n--- LIMPEZA CONCLUÍDA COM SUCESSO! ---")
    except Exception as e:
        conn.rollback()
        print(f"\nERRO DURANTE A LIMPEZA: {e}")
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    cleanup_test_data()
