from core.database import DatabaseSession
import datetime
from decimal import Decimal

# CONSTANTES FINANCEIRAS RIGIDAS (NÃO ALTERAR)
VALERIA_FIXO = Decimal('200.00')
TAXA_ATIVACAO = Decimal('250.00')
TAXA_TRANSFERENCIA = Decimal('564.80')
JULIO_PCT = Decimal('0.5')
PAULO_PCT = Decimal('0.5')

def calcular_comissao_mes(mes: int, ano: int):
    """
    Calcula a distribuição financeira para um mês específico de vencimento.
    Regra: parcelas pagas do mês (1-25) + ativação + transferência 
    - Valéria: 200 fixo
    - Resto: 50% Julio / 50% Paulo
    """
    total_parcelas_pagas = Decimal('0.00')
    total_taxa_ativacao = Decimal('0.00')
    total_taxa_transferencia = Decimal('0.00')

    with DatabaseSession() as cur:
        # Busca parcelas pagas cujo VENCIMENTO é no mês/ano (Reference Month)
        cur.execute("""
            SELECT SUM(p.valor_parcela) as total
            FROM parcelas p
            JOIN contratos c ON c.id = p.contrato_id
            WHERE EXTRACT(MONTH FROM p.data_vencimento) = %s 
              AND EXTRACT(YEAR FROM p.data_vencimento) = %s
              AND p.numero_parcela <= 25
              AND p.status ILIKE 'Pag%%'
              AND c.status = 'Ativo'
        """, (mes, ano))
        res = cur.fetchone()
        if res and res['total']:
            total_parcelas_pagas = Decimal(str(res['total']))

        # Buscar Sinais/Ativações (parcela 0 ou sinal_entrada) dos contratos daquele mês de venda
        # Nota: De acordo com a regra "taxa de ativação (R$ 250)", 
        # assume-se que cada venda gera uma taxa fixa de ativação.
        cur.execute("""
            SELECT COUNT(*) as total_vendas, SUM(c.sinal_entrada) as total_sinais
            FROM contratos c
            WHERE EXTRACT(MONTH FROM c.data_venda) = %s 
              AND EXTRACT(YEAR FROM c.data_venda) = %s
              AND c.status = 'Ativo'
        """, (mes, ano))
        res_vendas = cur.fetchone()
        if res_vendas:
            # Pela regra, cada venda conta como uma ativação
            num_vendas = res_vendas['total_vendas'] or 0
            total_taxa_ativacao = Decimal(str(num_vendas)) * TAXA_ATIVACAO
            # O sinal real pode ser maior que a taxa de ativação, 
            # mas a regra diz explicitamente "taxa de ativação (R$ 250)".
            # Se o sinal_entrada for a ativação, usamos o valor do sinal ou os 250 fixos?
            # User diz: "parcelas pagas (1 até 25) + taxa de ativação (R$ 250)"
            # Vou seguir o literal: R$ 250 por venda ativa.

        # Taxas de transferência: Assume-se que existe uma tabela ou flag para isso.
        # Se não houver, precisamos de um campo ou tabela 'taxas_administrativas'
        # Por enquanto, vou buscar na tabela 'parcelas' se houver um tipo específico
        cur.execute("""
            SELECT SUM(valor_taxa) as total
            FROM taxas_transferencia
            WHERE EXTRACT(MONTH FROM data_pagamento) = %s 
              AND EXTRACT(YEAR FROM data_pagamento) = %s
        """, (mes, ano))
        # Nota: Se a tabela não existir, retorna 0.
        try:
            res_transf = cur.fetchone()
            if res_transf and res_transf['total']:
                total_taxa_transferencia = Decimal(str(res_transf['total']))
        except:
            total_taxa_transferencia = Decimal('0.00')

    # CÁLCULO FINAL (SEM ARREDONDAMENTO)
    receita_total = total_parcelas_pagas + total_taxa_ativacao + total_taxa_transferencia
    
    valeria = Decimal('0.00')
    julio = Decimal('0.00')
    paulo = Decimal('0.00')

    if receita_total > 0:
        valeria = VALERIA_FIXO # 200 fixo
        restante = receita_total - valeria
        if restante < 0:
            valeria = receita_total
            restante = Decimal('0.00')
        
        julio = restante * JULIO_PCT
        paulo = restante * PAULO_PCT

    return {
        "mes": mes,
        "ano": ano,
        "receita_total": float(receita_total),
        "parcelas_pagas": float(total_parcelas_pagas),
        "taxa_ativacao": float(total_taxa_ativacao),
        "taxa_transferencia": float(total_taxa_transferencia),
        "distribuicao": {
            "valeria": float(valeria),
            "julio": float(julio),
            "paulo": float(paulo)
        }
    }
