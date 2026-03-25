from core.database import DatabaseSession
from core.auth import verify_senha, hash_senha

def verificar_login_sistema(usuario, senha):
    """Verifies a system user (Admin/Operador)."""
    with DatabaseSession() as cur:
        cur.execute("SELECT * FROM usuarios_sistema WHERE usuario = %s", (usuario,))
        user = cur.fetchone()
    
    if user and verify_senha(senha, user['senha']):
        return user
    return None

def fetch_usuarios():
    with DatabaseSession() as cur:
        cur.execute("SELECT * FROM usuarios_sistema ORDER BY nome ASC")
        return cur.fetchall()

def add_usuario(nome, usuario, senha, cargo):
    with DatabaseSession() as cur:
        cur.execute("INSERT INTO usuarios_sistema (nome, usuario, senha, cargo) VALUES (%s, %s, %s, %s)", 
                   (nome, usuario, hash_senha(senha), cargo))

def update_usuario(u_id, nome, usuario, senha, cargo):
    with DatabaseSession() as cur:
        if senha:
            cur.execute("""
                UPDATE usuarios_sistema SET nome = %s, usuario = %s, senha = %s, cargo = %s 
                WHERE id = %s
            """, (nome, usuario, hash_senha(senha), cargo, u_id))
        else:
            cur.execute("""
                UPDATE usuarios_sistema SET nome = %s, usuario = %s, cargo = %s 
                WHERE id = %s
            """, (nome, usuario, cargo, u_id))

def delete_usuario(u_id):
    with DatabaseSession() as cur:
        cur.execute("DELETE FROM usuarios_sistema WHERE id = %s", (u_id,))

# Brokers
def verificar_login_corretor(username, senha):
    """Verifies a broker user."""
    with DatabaseSession() as cur:
        # Some brokers might have username or creci as login
        cur.execute("SELECT * FROM corretores WHERE username = %s OR creci = %s", (username, username))
        broker = cur.fetchone()
        
    if broker and verify_senha(senha, broker['senha']):
        return broker
    return None

def fetch_corretores():
    with DatabaseSession() as cur:
        cur.execute("SELECT * FROM corretores ORDER BY nome ASC")
        return cur.fetchall()

def add_corretor(nome, creci, cpf=None, whatsapp=None, username=None, senha=None):
    from datetime import datetime, timedelta
    senha_hash = hash_senha(senha) if senha else None
    
    with DatabaseSession() as cur:
        cur.execute("""
            INSERT INTO corretores (nome, creci, cpf, whatsapp, username, senha, senha_view) 
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """, (nome, creci, cpf, whatsapp, username or creci, senha_hash, senha))
        new_id = cur.fetchone()['id']
        
        # Trial signature (365 days default as before)
        expira = datetime.now() + timedelta(days=365)
        cur.execute("""
            INSERT INTO assinaturas_corretor (corretor_id, data_expiracao, status, valor_mensal)
            VALUES (%s, %s, 'Ativo', 0.00)
        """, (new_id, expira))
        return new_id

def update_corretor(c_id, nome, creci, cpf=None, whatsapp=None, username=None, senha=None):
    with DatabaseSession() as cur:
        if senha:
            cur.execute("""
                UPDATE corretores SET nome=%s, creci=%s, cpf=%s, whatsapp=%s, username=%s, senha=%s, senha_view=%s 
                WHERE id=%s
            """, (nome, creci, cpf, whatsapp, username, hash_senha(senha), senha, c_id))
        else:
            cur.execute("""
                UPDATE corretores SET nome=%s, creci=%s, cpf=%s, whatsapp=%s, username=%s 
                WHERE id=%s
            """, (nome, creci, cpf, whatsapp, username, c_id))

def delete_corretor(c_id):
    with DatabaseSession() as cur:
        cur.execute("DELETE FROM corretores WHERE id = %s", (c_id,))
