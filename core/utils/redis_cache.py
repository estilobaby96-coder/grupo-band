import redis
import json
import os

# Configuração Redis (Pode ser movido para .env/security_gate)
REDIS_HOST = 'localhost'
REDIS_PORT = 6379
REDIS_DB = 0

try:
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, decode_responses=True)
except Exception as e:
    print(f"Aviso: Não foi possível conectar ao Redis: {e}")
    r = None

def get_cached_disponibilidade(loteamento_id):
    if not r: return None
    data = r.get(f"disponibilidade:{loteamento_id}")
    return json.loads(data) if data else None

def set_cached_disponibilidade(loteamento_id, data, ex=300):
    """Cache por 5 minutos (300s)"""
    if not r: return
    r.set(f"disponibilidade:{loteamento_id}", json.dumps(data), ex=ex)

def invalidate_cache(loteamento_id):
    if not r: return
    r.delete(f"disponibilidade:{loteamento_id}")
