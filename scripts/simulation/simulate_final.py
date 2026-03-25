import sys
import os
import datetime

# Adiciona o diretório do sistema ao path
sys.path.append(r'c:\Users\bande\Desktop\portalband\operacional_system')

import pdf_gen

# Dados simulados para teste (Rafael, metragem corrigida, quadra corrigida)
dados_teste = {
    "numero_contrato": "8888/2026",
    "loteamento_id": 1,
    "loteamento_nome": "VIVENDA DAS FLORES III - 2ª ETAPA",
    "lotes": "15, 16",
    "valor_total": 130000.00,
    "sinal_entrada": 10000.00,
    "qtd_parcelas": 120,
    "valor_parcela": 1000.00,
    "vencimento_inicial": "10/05/2026",
    "comprador_nome": "RAFAEL ENGENHEIRO TESTE",
    "comprador_cpf": "123.456.789-00",
    "comprador_rg": "2008814188-2",
    "comprador_oe": "SSPDC/CE",
    "comprador_telefone": "(85) 98888-7777",
    "comprador_email": "rafael.teste@gmail.com",
    "comprador_cep": "62690-000",
    "comprador_logradouro": "AVENIDA CENTRAL",
    "comprador_numero": "500",
    "comprador_complemento": "BLOCO A, AP 101",
    "comprador_bairro": "CENTRO",
    "comprador_cidade": "TRAIRI - CE",
    "vendedor_usuario": "valeria@2026",
    "corretor_id": 1,
    "metragem": "217.5",
    "metragem_unitaria": "10x21.75",
    "quadra": "12",
    "data_venda": datetime.datetime.now().strftime("%d/%m/%Y"),
}

print("Iniciando simulação FINAL de geração de contrato...")
try:
    path = pdf_gen.gerar_contrato_pdf(dados_teste)
    print(f"Sucesso! Contrato gerado em: {path}")
except Exception as e:
    print(f"Erro na simulação: {e}")
    import traceback
    traceback.print_exc()
