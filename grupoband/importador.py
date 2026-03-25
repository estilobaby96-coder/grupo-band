import os
import re
import psycopg2
from psycopg2 import sql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

DADOS_PATH = "dados.txt"

def create_database():
    print("Conectando ao PostgreSQL (servidor principal)...")
    # Tenta conectar com postgres/postgres ou similares. Preencha com sua senha real.
    conn = psycopg2.connect(
        dbname="postgres",
        user="postgres",
        password="postgres",
        host="localhost",
        port="5432"
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()
    
    cursor.execute("SELECT 1 FROM pg_catalog.pg_database WHERE datname = 'grupoband'")
    exists = cursor.fetchone()
    if not exists:
        print("Criando banco de dados 'grupoband'...")
        cursor.execute("CREATE DATABASE grupoband")
    else:
        print("Banco de dados 'grupoband' já existe.")
        
    cursor.close()
    conn.close()

def parse_and_insert():
    print("Conectando ao banco 'grupoband'...")
    conn = psycopg2.connect(
        dbname="grupoband",
        user="postgres",
        password="postgres",
        host="localhost",
        port="5432"
    )
    cursor = conn.cursor()

    print("Recriando tabelas (dropando as antigas)...")
    cursor.execute("""
        DROP TABLE IF EXISTS lotes CASCADE;
        DROP TABLE IF EXISTS quadras CASCADE;
        DROP TABLE IF EXISTS loteamentos CASCADE;
        
        CREATE TABLE IF NOT EXISTS loteamentos (
            id SERIAL PRIMARY KEY,
            nome VARCHAR(255) NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS quadras (
            id SERIAL PRIMARY KEY,
            loteamento_id INTEGER REFERENCES loteamentos(id) ON DELETE CASCADE,
            numero VARCHAR(50) NOT NULL,
            UNIQUE(loteamento_id, numero)
        );
        CREATE TABLE IF NOT EXISTS lotes (
            id SERIAL PRIMARY KEY,
            quadra_id INTEGER REFERENCES quadras(id) ON DELETE CASCADE,
            numero VARCHAR(50) NOT NULL,
            area_m2 NUMERIC(10, 2) NOT NULL,
            UNIQUE(quadra_id, numero)
        );
    """)
    conn.commit()

    if not os.path.exists(DADOS_PATH):
        print(f"Erro: Arquivo {DADOS_PATH} não encontrado.")
        return

    with open(DADOS_PATH, "r", encoding="utf-8") as f:
        linhas = f.readlines()

    curr_loteamento_id = None
    curr_quadra_id = None

    for linha in linhas:
        linha = linha.strip()
        if not linha:
            continue
        
        # Identificar Loteamento
        # Ex: "Loteamento VIVENDA DAS FLORES - 3ª ETAPA:"
        if linha.startswith("Loteamento"):
            nome_lot = linha.replace("Loteamento", "").strip().strip(":")
            cursor.execute("SELECT id FROM loteamentos WHERE nome = %s", (nome_lot,))
            res = cursor.fetchone()
            if res:
                curr_loteamento_id = res[0]
            else:
                cursor.execute("INSERT INTO loteamentos (nome) VALUES (%s) RETURNING id", (nome_lot,))
                curr_loteamento_id = cursor.fetchone()[0]
            print(f"Loteamento: {nome_lot}")
            continue

        # Identificar Quadra
        # Ex: "QUADRA 01"
        m_quadra = re.match(r"^QUADRA\s+(.+)$", linha, re.IGNORECASE)
        if m_quadra:
            num_quadra = m_quadra.group(1).strip()
            cursor.execute("SELECT id FROM quadras WHERE loteamento_id = %s AND numero = %s", (curr_loteamento_id, num_quadra))
            res = cursor.fetchone()
            if res:
                curr_quadra_id = res[0]
            else:
                cursor.execute("INSERT INTO quadras (loteamento_id, numero) VALUES (%s, %s) RETURNING id", (curr_loteamento_id, num_quadra))
                curr_quadra_id = cursor.fetchone()[0]
            print(f"  Quadra: {num_quadra}")
            continue
            
        # Ignorar "Total: XX lotes"
        if linha.startswith("Total:"):
            continue

        # Identificar Lote e Metragem
        # Ex: "Lote 01: 340,00 m²"
        m_lote = re.match(r"^Lote\s+(.+?):\s+([\d\.,]+)\s*m²$", linha, re.IGNORECASE)
        if m_lote:
            num_lote = m_lote.group(1).strip()
            metragem_str = m_lote.group(2).replace(".", "").replace(",", ".")
            area_m2 = float(metragem_str)
            
            cursor.execute("SELECT id FROM lotes WHERE quadra_id = %s AND numero = %s", (curr_quadra_id, num_lote))
            res = cursor.fetchone()
            if not res:
                cursor.execute("INSERT INTO lotes (quadra_id, numero, area_m2) VALUES (%s, %s, %s)", (curr_quadra_id, num_lote, area_m2))

    conn.commit()
    cursor.close()
    conn.close()
    print("Dados inseridos com sucesso!")

if __name__ == "__main__":
    try:
        create_database()
        parse_and_insert()
    except Exception as e:
        print(f"Ocorreu um erro: {e}")
