import math
from core.database import DatabaseSession

def calcular_vpl_carteira(taxa_anual=0.12):
    """
    Calculates the Net Present Value (VPL) of all pending active installments.
    Standardized for "Grupo Band" financial analysis.
    """
    taxa_mensal = (1 + taxa_anual) ** (1/12) - 1
    vpl_total = 0.0
    
    with DatabaseSession() as cur:
        # Get all future 'Pendente' installments
        query = """
            SELECT p.valor_parcela, p.data_vencimento
            FROM parcelas p
            JOIN contratos c ON c.id = p.contrato_id
            WHERE p.status = 'Pendente' 
              AND c.status = 'Ativo'
              AND p.data_vencimento >= CURRENT_DATE
        """
        cur.execute(query)
        parcelas = cur.fetchall()
        
    import datetime
    hoje = datetime.date.today()
    
    for parc in parcelas:
        valor = float(parc['valor_parcela'])
        venc = parc['data_vencimento']
        
        # Calculate t in months from today
        t_days = (venc - hoje).days
        t_months = max(1, t_days / 30.0)
        
        # PV = FV / (1+r)^t
        pv = valor / ((1 + taxa_mensal) ** t_months)
        vpl_total += pv
        
    return vpl_total

def fetch_fluxo_caixa_projetado(meses=12):
    """Returns projected monthly cash flow from installments."""
    with DatabaseSession() as cur:
        query = """
            SELECT 
                EXTRACT(MONTH FROM data_vencimento) as mes,
                EXTRACT(YEAR FROM data_vencimento) as ano,
                SUM(valor_parcela) as total
            FROM parcelas
            WHERE status = 'Pendente'
              AND data_vencimento >= CURRENT_DATE
              AND data_vencimento < CURRENT_DATE + INTERVAL '%s months'
            GROUP BY ano, mes
            ORDER BY ano ASC, mes ASC
        """
        cur.execute(query, (meses,))
        return cur.fetchall()
