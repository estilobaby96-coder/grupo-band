import psycopg2
from database import DB_CONFIG

def check():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        # Check if corretores exists
        cur.execute("SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = 'corretores')")
        exists = cur.fetchone()[0]
        print(f"Tabela corretores existe: {exists}")
        
        if exists:
            cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'corretores'")
            cols = cur.fetchall()
            print(f"Colunas de corretores: {cols}")
        
        # Check if lotes has corretor_id
        cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'lotes' AND column_name='corretor_id'")
        has_col = cur.fetchone() is not None
        print(f"Tabela lotes possui corretor_id: {has_col}")
        
        conn.close()
    except Exception as e:
        print(f"Erro: {e}")

if __name__ == "__main__":
    check()
