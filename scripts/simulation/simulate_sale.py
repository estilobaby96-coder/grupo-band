import sys
import os
import datetime

# Adiciona o diretório do sistema ao path
sys.path.append(r'c:\Users\bande\Desktop\portalband\operacional_system')

import database
import pdf_gen

# Dados simulados para teste (Rafael, metragem corrigida, quadra corrigida)
dados_teste = {
    "id": 9999,
    "numero_contrato": "TEST-2026/001",
    "loteamento_id": 1,
    "loteamento_nome": "VIVENDA DAS FLORES",
    "lotes": "Lote 05 e Lote 06",
    "valor_total": 150000.00,
    "sinal_entrada": 10000.00,
    "qtd_parcelas": 120,
    "valor_parcela": 1250.00,
    "vencimento_inicial": "15/04/2026",
    "comprador_nome": "RAFAEL TESTE DA SILVA",
    "comprador_cpf": "111.222.333-44",
    "comprador_telefone": "(86) 99999-0000",
    "comprador_cep": "64000-000",
    "comprador_logradouro": "RUA DAS FLORES",
    "comprador_numero": "123",
    "comprador_complemento": "APTO 101",
    "comprador_bairro": "CENTRO",
    "comprador_cidade": "TERESINA",
    "vendedor_usuario": "operador_teste",
    "corretor_id": 1,
    "metragem": "250,0m²",
    "quadra": "Quadra 10",
    "data_venda": datetime.datetime.now().strftime("%d/%m/%Y"),
    "data_extenso": "20 de Março de 2026"
}

print("Iniciando simulação de geração de contrato...")
try:
    path = pdf_gen.gerar_contrato_pdf(dados_teste)
    print(f"Sucesso! Contrato gerado em: {path}")
    
    # Se gerou DOCX em vez de PDF (provavelmente falta MS Word no ambiente de execução se docx2pdf falhar)
    if path.endswith(".docx"):
        print("Nota: Gerado como DOCX pois o conversor PDF requer ambiente Windows com Office.")
except Exception as e:
    print(f"Erro na simulação: {e}")
