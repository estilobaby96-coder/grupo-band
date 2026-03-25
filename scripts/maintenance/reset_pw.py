import psycopg2
import hashlib

url = "postgresql://neondb_owner:npg_ZVwrI4tDibY9@ep-shiny-smoke-anq69twm-pooler.c-6.us-east-1.aws.neon.tech/neondb?sslmode=require"
conn = psycopg2.connect(url)
cur = conn.cursor()
new_pw = "123"
hashed = hashlib.sha256(new_pw.encode()).hexdigest()
cur.execute("UPDATE corretores SET senha = %s WHERE username = '123';", (hashed,))
conn.commit()
print(f"Password for 123 updated to {new_pw} (hash: {hashed})")
cur.close()
conn.close()
