import sys
import os
sys.path.append(r"c:\Users\bande\Desktop\portalband")
import psycopg2
from mobile_corretor.api.security_gate import get_db_url

def check_statuses():
    try:
        conn = psycopg2.connect(get_db_url())
        cur = conn.cursor()
        cur.execute("SELECT status, COUNT(*) FROM parcelas GROUP BY status")
        rows = cur.fetchall()
        print(f"Parcelas statuses: {rows}")
        
        cur.execute("SELECT status, COUNT(*) FROM contratos GROUP BY status")
        rows = cur.fetchall()
        print(f"Contratos statuses: {rows}")
        
        conn.close()
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_statuses()
