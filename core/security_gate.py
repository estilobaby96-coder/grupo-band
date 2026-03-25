import os
import datetime
from pathlib import Path

def load_env():
    """
    Carrega variáveis do arquivo .env localizado na raiz do projeto.
    """
    env_path = Path(__file__).parent / ".env"
    if not env_path.exists():
        return
    
    with open(env_path, "r") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ[key] = value

# Carrega ao importar o módulo
load_env()

def get_db_url():
    return os.getenv("NEON_URL")

def get_admin_credentials():
    return os.getenv("ADMIN_USER", "admin"), os.getenv("ADMIN_PASS", "admin")

def log_security_event(user_id: str, action: str, status: str, details: str = ""):
    """
    Registra um evento de segurança no arquivo de log global.
    Futuramente pode ser expandido para salvar no banco de dados.
    """
    log_path = Path(__file__).parent / "security_audit.log"
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] [USER:{user_id}] [ACTION:{action}] [STATUS:{status}] {details}\n"
    
    try:
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(log_entry)
    except Exception as e:
        print(f"Erro ao gravar log de auditoria: {e}")

def validate_input(text: str) -> bool:
    """
    Validação básica contra caracteres suspeitos (SQL Injection simple check).
    """
    suspicious = ["--", ";", "DROP ", "DELETE ", "UPDATE ", "INSERT "]
    for s in suspicious:
        if s in text.upper():
            return False
    return True
