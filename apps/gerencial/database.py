import sys
from pathlib import Path

# apps/gerencial/database.py -> apps -> root
root_path = str(Path(__file__).parent.parent.parent)
if root_path not in sys.path:
    sys.path.append(root_path)

from core.services import finance

def calcular_vpl_carteira(taxa=0.12):
    return finance.calcular_vpl_carteira(taxa)

def fetch_fluxo_caixa_projetado(meses=12):
    return finance.fetch_fluxo_caixa_projetado(meses)
