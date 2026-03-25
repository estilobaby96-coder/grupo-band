import os
import psycopg2
from psycopg2 import pool, extras
from pathlib import Path
from typing import Optional

# Setup environment loading
def load_env():
    env_path = Path(__file__).parent.parent / ".env"
    if not env_path.exists():
        return
    
    with open(env_path, "r") as f:
        for line in f:
            if line.strip() and not line.startswith("#") and "=" in line:
                key, value = line.strip().split("=", 1)
                os.environ[key] = value

load_env()

DATABASE_URL = os.getenv("NEON_URL")

# Create a thread-safe connection pool for Neon (PostgreSQL)
try:
    # Using ThreadedConnectionPool for better stability in multi-threaded environments (like FastAPI)
    _pool = pool.ThreadedConnectionPool(1, 20, dsn=DATABASE_URL)
except Exception as e:
    print(f"CRITICAL: Error initializing DB Pool: {e}")
    _pool = None

def get_db_connection():
    """Gets a connection from the pool or creates a new one as fallback."""
    if _pool:
        try:
            return _pool.getconn()
        except pool.PoolError:
            print("WARNING: DB Pool exhausted. Creating direct connection.")
            return psycopg2.connect(DATABASE_URL)
    return psycopg2.connect(DATABASE_URL)

def release_db_connection(conn):
    """Returns a connection to the pool or closes it if it was a fallback."""
    if _pool and conn:
        try:
            _pool.putconn(conn)
        except Exception:
            conn.close()
    elif conn:
        conn.close()

class DatabaseSession:
    """
    Context manager for database operations.
    Usage:
        with DatabaseSession() as cur:
            cur.execute("SELECT...")
            res = cur.fetchall()
    """
    def __init__(self, use_dict_cursor=True):
        self.conn = None
        self.cursor_factory = extras.RealDictCursor if use_dict_cursor else None

    def __enter__(self):
        self.conn = get_db_connection()
        return self.conn.cursor(cursor_factory=self.cursor_factory)

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.conn:
            if exc_type:
                # Check if connection is still alive before rollback
                if not self.conn.closed:
                    self.conn.rollback()
            else:
                if not self.conn.closed:
                    self.conn.commit()
            release_db_connection(self.conn)

def get_db_url():
    """Return the raw DB URL."""
    return DATABASE_URL
