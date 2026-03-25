import jwt
import datetime
import os
import hashlib
from typing import Optional, Dict
from passlib.context import CryptContext

# Configuration
# SECRET_KEY should be in .env. Using a strong default for security.
SECRET_KEY = os.getenv("SECRET_KEY", "bandeirantes_master_key_777_v4_elite_ultra")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 # 24 hours

# Password Hashing context
# Supports bcrypt and legacy sha256 (for migration)
pwd_context = CryptContext(schemes=["bcrypt", "sha256_crypt"], deprecated="auto")

def create_access_token(data: dict, expires_delta: Optional[datetime.timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.datetime.utcnow() + expires_delta
    else:
        expire = datetime.datetime.utcnow() + datetime.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Optional[dict]:
    try:
        # Note: If using PyJWT, use jwt.decode. If using python-jose, same name but different exceptions.
        # This code assumes PyJWT or python-jose based on current main.py
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except Exception as e:
        print(f"JWT decode error: {e}")
        return None

def hash_senha(senha: str) -> str:
    """Hashes a password using bcrypt (standard for 2025)."""
    return pwd_context.hash(senha)

def verify_senha(plain_password: str, hashed_password: str) -> bool:
    """Verifies plain password against stored hash, supporting multiple algorithms."""
    # 1. Check for legacy direct match (plain text) - NOT recommended but kept for migration
    if plain_password == hashed_password:
        return True
    
    # 2. Check using SHA-256 (legacy project standard)
    legacy_sha = hashlib.sha256(plain_password.encode()).hexdigest()
    if legacy_sha == hashed_password:
        return True
        
    # 3. Check using Passlib (Bcrypt)
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        return False

# PERMISSION SYSTEM
# Roles: 'Admin', 'Operador', 'Corretor'
def check_permission(user_role: str, action: str) -> bool:
    permissions = {
        'Admin': ['all'],
        'Operador': ['venda', 'cobranca', 'lotes_view', 'contratos_view', 'cancelar'],
        'Corretor': ['venda', 'lotes_view', 'meus_contratos', 'minha_comissao']
    }
    
    user_perms = permissions.get(user_role, [])
    if 'all' in user_perms:
        return True
    return action in user_perms
