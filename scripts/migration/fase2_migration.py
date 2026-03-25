import psycopg2
from security_gate import get_db_url

def migration():
    print("--- INICIANDO MIGRAÇÃO FASE 2 ---")
    conn = psycopg2.connect(get_db_url())
    cur = conn.cursor()
    
    # 1. Novas colunas em corretores
    columns_to_add = [
        ("cpf", "VARCHAR(14)"),
        ("whatsapp", "VARCHAR(20)"),
        ("senha_view", "TEXT")
    ]
    
    for col, type in columns_to_add:
        try:
            cur.execute(f"ALTER TABLE corretores ADD COLUMN {col} {type}")
            print(f"Coluna {col} adicionada.")
        except Exception as e:
            print(f"Aviso: {col} não adicionada ({e}).")
            conn.rollback() # Limpa o erro se a coluna já existir
            
    # 2. Preparação Multi-Tenancy (Tabela de Empresas)
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS companies (
                id SERIAL PRIMARY KEY,
                nome VARCHAR(255) NOT NULL,
                cnpj VARCHAR(18) UNIQUE,
                subdominio VARCHAR(50) UNIQUE,
                plano VARCHAR(50) DEFAULT 'basic',
                status VARCHAR(20) DEFAULT 'ativo',
                criado_em TIMESTAMP DEFAULT NOW()
            )
        """)
        print("Tabela 'companies' criada.")
        
        # Inserir empresa padrão (Bandeirantes)
        cur.execute("INSERT INTO companies (nome, subdominio) VALUES ('Grupo Bandeirantes', 'bandeirantes') ON CONFLICT DO NOTHING")
    except Exception as e:
        print(f"Erro ao criar companies: {e}")
        conn.rollback()

    # 3. Adicionar company_id em tabelas principais (começando por corretores e loteamentos)
    tables = ['corretores', 'loteamentos', 'usuarios_sistema', 'contratos', 'lotes', 'quadras']
    for table in tables:
        try:
            cur.execute(f"ALTER TABLE {table} ADD COLUMN company_id INTEGER REFERENCES companies(id)")
            cur.execute(f"UPDATE {table} SET company_id = (SELECT id FROM companies LIMIT 1)")
            print(f"Coluna company_id adicionada e populada em {table}.")
        except Exception as e:
            print(f"Aviso: company_id em {table} não adicionada ({e}).")
            conn.rollback()

    conn.commit()
    cur.close()
    conn.close()
    print("\n🚀 MIGRAÇÃO CONCLUÍDA COM SUCESSO!")

if __name__ == "__main__":
    migration()
