import psycopg2
conn = psycopg2.connect(dbname='grupoband', user='postgres', password='postgres', host='localhost')
conn.autocommit = True
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS usuarios_sistema (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100),
    usuario VARCHAR(50) UNIQUE,
    senha VARCHAR(50),
    cargo VARCHAR(50),
    data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
""")
print('Tabela criada com sucesso.')
