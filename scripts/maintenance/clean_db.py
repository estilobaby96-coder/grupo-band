import psycopg2

def clean_test_data():
    try:
        conn = psycopg2.connect(dbname='grupoband', user='postgres', password='postgres', host='localhost', port='5432')
        cur = conn.cursor()
        
        print("Limpando dados de teste (Contratos e Parcelas)...")
        
        # Ordem importa por causa das FKs
        cur.execute("TRUNCATE TABLE parcelas RESTART IDENTITY CASCADE;")
        cur.execute("TRUNCATE TABLE contratos RESTART IDENTITY CASCADE;")
        
        # Opcional: Voltar o status dos lotes para 'Disponível'
        cur.execute("UPDATE lotes SET status = 'Disponível';")
        
        # Opcional: Resetar os contadores de contrato dos loteamentos para o valor base?
        # Vou deixar como está por enquanto para não bagunçar a numeração se o usuário já tiver uma lógica.
        
        conn.commit()
        print("✅ Banco de dados limpo com sucesso! Contratos e Parcelas removidos.")
        
        cur.close()
        conn.close()
    except Exception as e:
        print("Erro ao limpar banco:", e)

if __name__ == "__main__":
    clean_test_data()
