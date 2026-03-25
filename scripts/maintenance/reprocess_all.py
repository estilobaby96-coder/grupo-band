import sys
import os
sys.path.append(r'c:\Users\bande\Desktop\portalband')
from operacional_system.pdf_gen import gerar_contrato_pdf
import psycopg2
from psycopg2.extras import RealDictCursor
from security_gate import get_db_url

def reprocess_all():
    conn = psycopg2.connect(get_db_url(), cursor_factory=RealDictCursor)
    cur = conn.cursor()
    cur.execute('SELECT * FROM contratos WHERE pdf_path IS NULL')
    contracts = cur.fetchall()
    print(f"Reprocessing {len(contracts)} contracts...")
    for c in contracts:
        cur.execute('SELECT nome as loteamento_nome FROM loteamentos WHERE id = %s', (c['loteamento_id'],))
        l = cur.fetchone()
        if l:
            c.update(l)
        print(f"Generating for {c['compador_nome'] if 'compador_nome' in c else c.get('comprador_nome')}...")
        try:
            pdf_path = gerar_contrato_pdf(c)
            if pdf_path:
                cur.execute('UPDATE contratos SET pdf_path = %s WHERE id = %s', (pdf_path, c['id']))
                conn.commit()
                print(f"Success ID {c['id']}: {pdf_path}")
            else:
                print(f"Failed ID {c['id']}")
        except Exception as e:
            print(f"Error ID {c['id']}: {e}")
    conn.close()

if __name__ == "__main__":
    reprocess_all()
