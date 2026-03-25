import sys
import os
sys.path.append(r'c:\Users\bande\Desktop\portalband')
from operacional_system.pdf_gen import gerar_contrato_pdf
import psycopg2
from psycopg2.extras import RealDictCursor
from security_gate import get_db_url

def reprocess_id(cid):
    conn = psycopg2.connect(get_db_url(), cursor_factory=RealDictCursor)
    cur = conn.cursor()
    cur.execute('SELECT * FROM contratos WHERE id = %s', (cid,))
    c = cur.fetchone()
    if not c:
        print(f"ID {cid} not found")
        return
    cur.execute('SELECT nome as loteamento_nome FROM loteamentos WHERE id = %s', (c['loteamento_id'],))
    l = cur.fetchone()
    c.update(l)
    print(f"Generating for {c['comprador_nome']}...")
    try:
        pdf_path = gerar_contrato_pdf(c)
        if pdf_path:
            cur.execute('UPDATE contratos SET pdf_path = %s WHERE id = %s', (pdf_path, cid))
            conn.commit()
            print(f"Success: {pdf_path}")
        else:
            print("Failed to generate PDF")
    except Exception as e:
        print(f"Error: {e}")
    conn.close()

if __name__ == "__main__":
    reprocess_id(24)
