import hashlib
import psycopg2
from psycopg2.extras import RealDictCursor
from security_gate import get_db_url

def verificar_senha(senha_digitada, senha_db):
    if senha_digitada == senha_db: return True
    hash_digitada = hashlib.sha256(senha_digitada.encode()).hexdigest()
    return hash_digitada == senha_db

def simulate_login(username, password):
    print(f"Tentando login para: {username}")
    conn = psycopg2.connect(get_db_url(), cursor_factory=RealDictCursor)
    cur = conn.cursor()
    
    # 1. Busca corretor
    cur.execute("SELECT id, nome, creci, senha FROM corretores WHERE username = %s", (username,))
    user = cur.fetchone()
    
    if not user:
        print("ERRO: Usuário não encontrado no banco.")
        return
    
    # 2. Verifica senha
    if not verificar_senha(password, user['senha']):
        print(f"ERRO: Senha incorreta. Digitada: {password}, DB: {user['senha']}")
        return
    else:
        print("OK: Senha validada.")

    # 3. Verifica assinatura (O passo que corrigi)
    cur.execute("SELECT status FROM assinaturas_corretor WHERE corretor_id = %s", (user['id'],))
    assinatura = cur.fetchone()
    
    if not assinatura:
        print("ERRO: Registro de assinatura não encontrado!")
    elif assinatura['status'] not in ['Ativo', 'trial']:
        print(f"ERRO: Assinatura inativa. Status: {assinatura['status']}")
    else:
        print(f"OK: Assinatura válida ({assinatura['status']})")
        print(f"LOGIN SUCESSO para: {user['nome']}")

    cur.close()
    conn.close()

if __name__ == "__main__":
    simulate_login("123", "abc")
