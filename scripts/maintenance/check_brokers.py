import psycopg2
from psycopg2.extras import RealDictCursor
import hashlib

url = "postgresql://neondb_owner:npg_ZVwrI4tDibY9@ep-shiny-smoke-anq69twm-pooler.c-6.us-east-1.aws.neon.tech/neondb?sslmode=require"
conn = psycopg2.connect(url, cursor_factory=RealDictCursor)
cur = conn.cursor()
cur.execute("SELECT username, nome, senha FROM corretores WHERE username = '123';")
row = cur.fetchone()
if row:
    print(f"User: {row['username']}, Nome: {row['nome']}, Senha: {row['senha']}")
else:
    print("Broker not found")
cur.close()
conn.close()
