import os
import sys
sys.path.insert(0, r"c:\Users\bande\Desktop\portalband\operacional_system")

import database

data_venda = {
    "numero_contrato": "123/2026",
    "loteamento_id": 1,
    "lotes": "Lote 1",
    "valor_total": 45000.0,
    "sinal_entrada": 5000.0,
    "qtd_parcelas": 120,
    "valor_parcela": 350.50,
    "vencimento_inicial": "10/05/2026",
    "comprador_nome": "Julio Teste",
    "comprador_cpf": "111.222.333-44",
    "comprador_telefone": "(11) 99999-8888",
    "comprador_cep": "01000-000",
    "comprador_logradouro": "Rua Teste",
    "comprador_numero": "123",
    "comprador_complemento": "Apto 1",
    "comprador_bairro": "Centro",
    "comprador_cidade": "Souto",
    "vendedor_usuario": "valeria"
}

try:
    c_id = database.save_contrato(data_venda)
    print("SUCCESS, ID:", c_id)
except Exception as e:
    import traceback
    traceback.print_exc()

import pdf_gen
try:
    path = pdf_gen.gerar_contrato_pdf(data_venda)
    print("PDF:", path)
except Exception as e:
    import traceback
    traceback.print_exc()
