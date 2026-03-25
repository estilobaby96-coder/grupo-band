import os
import datetime
from docxtpl import DocxTemplate
from docx2pdf import convert
import pythoncom
import re

def valor_por_extenso(valor):
    try:
        from num2words import num2words
        extenso = num2words(valor, lang='pt_BR', to='currency')
        return extenso.upper()
    except:
        return ""

def fmt_brl_clean(val):
    try:
        return f"{float(val):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except:
        return val

def fmt_m2_unified(val):
    if val is None or val == "": return "0m²"
    try:
        # Extrai apenas números e ponto/vírgula
        cleaned = re.sub(r'[^\d,.]', '', str(val)).replace(',', '.')
        f = float(cleaned)
        
        # Se for inteiro (ex: 250.0), remove o .0
        if f == int(f):
            return f"{int(f)}m²"
        # Se tiver decimais, formata com 2 casas
        return f"{f:.2f}".replace('.', ',') + "m²"
    except:
        return str(val) if "m²" in str(val) else f"{val}m²"

def formatar_cep(cep_raw):
    nums = re.sub(r'\D', '', str(cep_raw))
    if len(nums) >= 8:
        return f"{nums[:2]}.{nums[2:5]}-{nums[5:8]}"
    return str(cep_raw)

def formatar_cpf_cnpj(val):
    nums = re.sub(r'\D', '', str(val))
    if len(nums) == 11:
        return f"{nums[:3]}.{nums[3:6]}.{nums[6:9]}-{nums[9:]}"
    elif len(nums) == 14:
        return f"{nums[:2]}.{nums[2:5]}.{nums[5:8]}/{nums[8:12]}-{nums[12:]}"
    return str(val)

def gerar_contrato_pdf(dados_venda):
    pythoncom.CoInitialize()
    try:
        hoje = datetime.datetime.now()
        meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
        data_extenso_full = f"{hoje.day} de {meses[hoje.month-1]} de {hoje.year}"

        v_total = float(dados_venda.get('valor_total', 0))
        v_entrada = float(dados_venda.get('sinal_entrada', 0))
        v_financiado = v_total - v_entrada
        
        txt_entrada_calculo = ""
        if v_entrada > 0:
            txt_entrada_calculo = f" - R$ {fmt_brl_clean(v_entrada)} (Entrada) = R$ {fmt_brl_clean(v_financiado)}"
        
        num_contrato = str(dados_venda.get('numero_contrato', "8888"))
        if "/" not in num_contrato:
            num_contrato = f"{num_contrato}/{hoje.year}"

        # Cidade e UF
        cidade_raw = str(dados_venda.get('comprador_cidade', "")).upper()
        if '-' in cidade_raw:
            partes = cidade_raw.split('-')
            c_tmp = partes[0].strip()
            u_tmp = partes[1].strip() if len(partes) > 1 else ""
        else:
            c_tmp = cidade_raw.strip()
            u_tmp = str(dados_venda.get('comprador_uf') or "").upper().strip()
        
        if not u_tmp and "TRAIRI" in c_tmp: u_tmp = "CE"
        cidade_final = f"{c_tmp}-{u_tmp}" if u_tmp else c_tmp

        context_tpl = {
            "numero_contrato_ano": num_contrato,
            "comprador_nome": str(dados_venda.get('comprador_nome', "")).upper(),
            "comprador_cpf": formatar_cpf_cnpj(dados_venda.get('comprador_cpf', "")),
            "comprador_telefone": str(dados_venda.get('comprador_telefone', "")),
            "comprador_email": str(dados_venda.get('comprador_email') or "").lower(),
            "comprador_logradouro_completo": str(dados_venda.get('comprador_logradouro') or "").upper(),
            "comprador_numero": str(dados_venda.get('comprador_numero') or "S/N").upper(),
            "comprador_complemento": str(dados_venda.get('comprador_complemento') or "").upper(),
            "comprador_bairro": str(dados_venda.get('comprador_bairro') or "").upper(),
            "comprador_cidade": cidade_final,
            "comprador_cep": formatar_cep(dados_venda.get('comprador_cep', "")),
            "comprador_rg": str(dados_venda.get('comprador_rg', "0000000000-0")),
            "comprador_oe": str(dados_venda.get('comprador_oe', "SSP/CE")),
            "loteamento_nome": str(dados_venda.get('loteamento_nome', "")).upper(),
            "lotes": str(dados_venda.get('lotes', "")),
            "quadra": str(dados_venda.get('quadra', "")),
            "metragem_unitaria": str(dados_venda.get('metragem_unitaria', "")),
            "metragem_total": fmt_m2_unified(dados_venda.get('metragem', '0')),
            "valor_total": fmt_brl_clean(v_total),
            "valor_total_extenso": valor_por_extenso(v_total),
            "txt_entrada_calculo": txt_entrada_calculo,
            "valor_financiamento": fmt_brl_clean(v_financiado),
            "qtd_parcelas": str(dados_venda.get('qtd_parcelas', "")),
            "valor_parcela": fmt_brl_clean(dados_venda.get('valor_parcela', 0)),
            "vencimento_inicial": str(dados_venda.get('vencimento_inicial', "")),
            "data_extenso": data_extenso_full
        }

        template_path = r"c:\Users\bande\Desktop\portalband\templates\contrato_base.docx"
        output_dir = r"c:\Users\bande\Desktop\portalband\contratos_gerados"
        os.makedirs(output_dir, exist_ok=True)
        
        nome_cliente = context_tpl['comprador_nome'].replace('/', '_')
        safe_num = num_contrato.replace('/', '-')
        docx_out = os.path.join(output_dir, f"Contrato_{safe_num}_{nome_cliente}.docx")
        pdf_out = os.path.join(output_dir, f"Contrato_{safe_num}_{nome_cliente}.pdf")

        tpl = DocxTemplate(template_path)
        tpl.render(context_tpl)
        tpl.save(docx_out)
        
        # Converte para PDF
        convert(docx_out, pdf_out)
        
        if os.path.exists(docx_out): 
             try: os.remove(docx_out)
             except: pass
             
        return pdf_out

    except Exception as e:
        print(f"ERRO NA GERACAO: {e}")
        return None
