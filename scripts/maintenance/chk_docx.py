import zipfile
import re

def check_docx_deep(path):
    try:
        with zipfile.ZipFile(path, 'r') as z:
            xml = z.read('word/document.xml').decode('utf-8')
            # Limpar tags XML para ter texto puro
            text = re.sub('<[^>]*>', '', xml)
            
            print(f"--- Doc: {path} ---")
            print(f"Tags: {re.findall(r'\{\{.*?\}\}', text)[:5]} ...")
            
            if "FREDSON" in text.upper():
                print("🚨 NOME FREDSON ENCONTRADO NO TEXTO!")
                # Mostrar contexto
                idx = text.upper().find("FREDSON")
                print(f"Contexto: {text[idx-50:idx+50]}")
            else:
                print("✅ Nome Fredson não encontrado.")

            if "RAFAEL" in text.upper():
                print("🚨 NOME RAFAEL ENCONTRADO NO TEXTO!")
            
    except Exception as e:
        print(f"Erro: {e}")

check_docx_deep('templates/contrato_base.docx')
check_docx_deep('templates/contrato_etapa_3.docx')
