import psycopg2
import hashlib
import sys
from pathlib import Path

# Adiciona raiz ao path para pegar security_gate
root_path = str(Path(__file__).parent)
if root_path not in sys.path:
    sys.path.append(root_path)

from security_gate import get_db_url

def hash_senha(senha):
    return hashlib.sha256(senha.encode()).hexdigest()

def migrate_passwords():
    print("--- INICIANDO MIGRAÇÃO PARA HASH (BLINDAGEM) ---")
    conn = psycopg2.connect(get_db_url())
    cur = conn.cursor()
    
    # 1. Usuários do Sistema
    cur.execute("SELECT id, senha FROM usuarios_sistema")
    users = cur.fetchall()
    for uid, senha in users:
        # Se não tiver 64 caracteres (sha256), provavelmente é texto plano
        if len(senha) != 64:
            nova_senha = hash_senha(senha)
            cur.execute("UPDATE usuarios_sistema SET senha = %s WHERE id = %s", (nova_senha, uid))
            print(f"Usuário ID {uid}: Senha Blindada.")
            
    # 2. Corretores
    cur.execute("SELECT id, senha FROM corretores")
    corretores = cur.fetchall()
    for cid, senha in corretores:
        if senha and len(senha) != 64:
            nova_senha = hash_senha(senha)
            cur.execute("UPDATE corretores SET senha = %s WHERE id = %s", (nova_senha, cid))
            print(f"Corretor ID {cid}: Senha Blindada.")
            
    conn.commit()
    cur.close()
    conn.close()
    print("\n🚀 TODAS AS SENHAS FORAM BLINDADAS COM SUCESSO!")

if __name__ == "__main__":
    migrate_passwords()
