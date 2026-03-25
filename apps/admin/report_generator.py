import os
import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib import colors
from database import fetch_loteamentos, fetch_quadras, fetch_lotes, fetch_comissoes_por_periodo, fetch_comissoes_geral

def generate_full_inventory_pdf():
    # Logo path
    base_dir = os.path.dirname(os.path.abspath(__file__))
    logo_path = os.path.join(base_dir, "logo.png")
    
    # Setup directory and filename
    # We'll use the user's desktop or a specific folder
    output_dir = os.path.join(os.path.expanduser("~"), "Desktop", "Relatorios_ERP")
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"Inventario_Loteamentos_{timestamp}.pdf"
    filepath = os.path.join(output_dir, filename)
    
    doc = SimpleDocTemplate(filepath, pagesize=A4,
                            rightMargin=40, leftMargin=40,
                            topMargin=40, bottomMargin=40)
    
    styles = getSampleStyleSheet()
    
    # Custom Styles
    title_style = ParagraphStyle(
        'TitleStyle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        spaceAfter=10,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#2c3e50')
    )
    
    header_style = ParagraphStyle(
        'HeaderStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        alignment=TA_CENTER,
        textColor=colors.grey
    )
    
    lot_title_style = ParagraphStyle(
        'LotTitleStyle',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=16,
        spaceBefore=20,
        spaceAfter=10,
        textColor=colors.HexColor('#2980b9'),
        borderPadding=5,
        borderWidth=0,
        leftIndent=0
    )

    quadra_style = ParagraphStyle(
        'QuadraStyle',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=13,
        spaceBefore=10,
        spaceAfter=5,
        textColor=colors.HexColor('#e67e22')
    )

    story = []
    
    # Adicionando o Logo
    if os.path.exists(logo_path):
        try:
            img = Image(logo_path, width=70, height=96)
            img.hAlign = 'CENTER'
            story.append(img)
            story.append(Spacer(1, 15))
        except:
            pass
            
    # Header
    story.append(Paragraph("GRUPO BANDEIRANTES - ADMINISTRAÇÃO", title_style))
    story.append(Paragraph(f"Relatório de Inventário Completo - Gerado em {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}", header_style))
    story.append(Spacer(1, 25))
    
    loteamentos = fetch_loteamentos()
    
    if not loteamentos:
        story.append(Paragraph("Nenhum loteamento cadastrado no sistema.", styles['Normal']))
    else:
        for lot in loteamentos:
            # Loteamento Section
            story.append(Paragraph(f"EMPREENDIMENTO: {lot['nome'].upper()}", lot_title_style))
            
            # Summary of Loteamento
            summary_data = [
                [f"Total de Quadras: {lot.get('total_quadras', 0)}", 
                 f"Total de Lotes: {lot.get('total_lotes', 0)}", 
                 f"Área Total: {lot.get('area_total_m2', 0):,.2f} m²".replace(',', 'X').replace('.', ',').replace('X', '.')]
            ]
            summary_table = Table(summary_data, colWidths=[160, 160, 190])
            summary_table.setStyle(TableStyle([
                ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
                ('FONTSIZE', (0,0), (-1,-1), 10),
                ('TEXTCOLOR', (0,0), (-1,-1), colors.darkslategray),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('LINEBELOW', (0,0), (-1,-1), 1, colors.lightgrey),
            ]))
            story.append(summary_table)
            story.append(Spacer(1, 15))
            
            quadras = fetch_quadras(lot['id'])
            for q in quadras:
                story.append(Paragraph(f"QUADRA {q['numero']}", quadra_style))
                
                lotes = fetch_lotes(q['id'])
                if not lotes:
                    story.append(Paragraph("<i>Sem lotes cadastrados nesta quadra.</i>", styles['Italic']))
                else:
                    # Table for Lotes
                    table_data = [["Lote", "Metragem (m²)", "Status", "Preço/m²", "Valor Total"]]
                    
                    for l in lotes:
                        area = float(l.get('area_m2') or 0)
                        preco_m2 = float(l.get('preco_m2') or 0)
                        valor_total = area * preco_m2
                        
                        status = l.get('status', 'Disponível')
                        
                        # Formatting
                        area_str = f"{area:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                        preco_str = f"R$ {preco_m2:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                        total_str = f"R$ {valor_total:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
                        
                        table_data.append([
                            str(l['numero']),
                            area_str,
                            status,
                            preco_str,
                            total_str
                        ])
                    
                    # Create Table
                    t = Table(table_data, colWidths=[60, 100, 100, 110, 130])
                    
                    # Style the table
                    style = TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f3f4f6')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#374151')),
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 10),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                        ('TOPPADDING', (0, 0), (-1, 0), 8),
                        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
                        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                        ('FONTSIZE', (0, 1), (-1, -1), 9),
                    ])
                    
                    # Alternate row colors
                    for i in range(1, len(table_data)):
                        if i % 2 == 0:
                            style.add('BACKGROUND', (0, i), (-1, i), colors.HexColor('#f9fafb'))
                        
                        # Status colors
                        status_val = table_data[i][2]
                        if status_val == 'Vendido':
                            style.add('TEXTCOLOR', (2, i), (2, i), colors.red)
                        elif status_val == 'Reservado':
                            style.add('TEXTCOLOR', (2, i), (2, i), colors.orange)
                        elif status_val == 'Disponível':
                            style.add('TEXTCOLOR', (2, i), (2, i), colors.green)
                            
                    t.setStyle(style)
                    story.append(t)
                    story.append(Spacer(1, 10))
            
            story.append(PageBreak())
            
    def draw_footer(canvas, doc):
        canvas.saveState()
        footer_text = "sistema desenvolvido por: Julio Luiz Marques - Grupo Bandeirantes - Imobiliaria"
        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(colors.grey)
        # Centraliza o texto de desenvolvimento
        canvas.drawCentredString(A4[0]/2, 20, footer_text)
        # Adiciona número da página à direita
        page_num = f"Página {doc.page}"
        canvas.drawRightString(A4[0] - 40, 20, page_num)
        canvas.restoreState()

    # Build PDF com rodapé em todas as páginas
    doc.build(story, onFirstPage=draw_footer, onLaterPages=draw_footer)
    return filepath

def generate_commission_report_pdf(mes=None, ano=None, internal_only=True):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    logo_path = os.path.join(base_dir, "logo.png")
    output_dir = os.path.join(os.path.expanduser("~"), "Desktop", "Relatorios_ERP")
    if not os.path.exists(output_dir): os.makedirs(output_dir)
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    title_report = f"Comissoes_{mes}_{ano}" if mes else "Comissoes_Geral"
    filename = f"Relatorio_{title_report}_{timestamp}.pdf"
    filepath = os.path.join(output_dir, filename)
    
    doc = SimpleDocTemplate(filepath, pagesize=A4, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    
    def fmt(v): return f"R$ {float(v):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')

    # Styles
    title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=18, alignment=TA_CENTER, textColor=colors.HexColor('#2c3e50'))
    header_style = ParagraphStyle('HeaderStyle', parent=styles['Normal'], fontSize=10, alignment=TA_CENTER, textColor=colors.grey)
    summary_style = ParagraphStyle('SummaryStyle', parent=styles['Normal'], fontSize=12, fontName='Helvetica-Bold')

    story = []
    
    # Logo
    if os.path.exists(logo_path):
        img = Image(logo_path, width=60, height=82)
        img.hAlign = 'CENTER'
        story.append(img)
        story.append(Spacer(1, 10))

    # Header
    label_period = f"{mes:02d}/{ano}" if mes else "GERAL (HISTÓRICO)"
    tipo_relat = "INTERNAS (CIA)" if internal_only else "DE CORRETAGEM"
    story.append(Paragraph(f"GRUPO BANDEIRANTES - RELATÓRIO DE COMISSÕES {tipo_relat}", title_style))
    story.append(Paragraph(f"Período de Referência: {label_period}", header_style))
    story.append(Paragraph(f"Gerado em: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}", header_style))
    story.append(Spacer(1, 20))

    # Fetch Data
    if mes is not None and ano is not None:
        data = fetch_comissoes_por_periodo(mes, ano, internal_only=internal_only)
        subtitulo = f"Período de Referência: {mes:02d}/{ano}"
    else:
        data = fetch_comissoes_geral(internal_only=internal_only)
        subtitulo = "Período de Referência: GERAL (HISTÓRICO)"

    if not data:
        story.append(Paragraph("Nenhuma comissão identificada no período.", styles['Normal']))
    else:
        # Totals
        total_empresa = sum(float(x['valor_parcela']) for x in data)
        
        if internal_only:
            # Internal Distribution
            valeria = min(200.0, total_empresa)
            sobra = total_empresa - valeria
            julio_paulo = sobra / 2.0 if sobra > 0 else 0.0

            summary_table_data = [
                ["CATEGORIA", "VALOR TOTAL"],
                ["TOTAL EMPRESA (BRUTO)", fmt(total_empresa)],
                ["DISTR. VALÉRIA", fmt(valeria)],
                ["DISTR. JÚLIO LUÍZ", fmt(julio_paulo)],
                ["DISTR. PAULO", fmt(julio_paulo)]
            ]
        else:
            # Broker report summary
            summary_table_data = [
                ["CATEGORIA", "VALOR TOTAL"],
                ["TOTAL COMISSÃO CORRETORES", fmt(total_empresa)]
            ]

        sum_t = Table(summary_table_data, colWidths=[250, 150])
        sum_t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#2c3e50')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
            ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
            ('FONTSIZE', (0,1), (-1,-1), 11),
            ('BACKGROUND', (0,-3), (0,-1), colors.HexColor('#ecf0f1')),
        ]))
        story.append(sum_t)
        story.append(Spacer(1, 25))

        # Details Table
        label_det = "DETALHAMENTO DOS RECEBIMENTOS INTERNOS:" if internal_only else "DETALHAMENTO DAS COMISSÕES DE CORRETAGEM:"
        story.append(Paragraph(label_det, styles['Heading3']))
        story.append(Spacer(1, 5))
        
        table_heads = ["Item", "Ref.", "Pago em", "Forma", "Banco", "Cliente", "Valor"]
        if not internal_only:
            table_heads.insert(1, "Corretor")
        
        table_data = [table_heads]
        
        for p in data:
            ref = p['data_vencimento'].strftime('%d/%m/%Y')
            pg = p['data_pagamento'].strftime('%d/%m/%Y') if p['data_pagamento'] else "-"
            forma = p.get('forma_pagamento') or "-"
            banco = p.get('banco_recebimento') or "-"
            cliente = p['comprador_nome'][:15] + '..' if len(str(p['comprador_nome'])) > 15 else p['comprador_nome']
            
            # Formatar Item (Parc XX ou Sinal)
            item_txt = p['tipo_item']
            if item_txt == 'Parcela':
                n = p.get('numero_parcela', 0)
                item_txt = f"Parc. {n:02d}"
            elif item_txt == 'Sinal/Ativação':
                item_txt = "Sinal"

            row = [
                item_txt,
                ref,
                pg,
                forma,
                banco,
                cliente,
                fmt(p['valor_parcela'])
            ]
            if not internal_only:
                row.insert(1, p['corretor_nome'][:15] if p['corretor_nome'] else "-")
            
            table_data.append(row)
            
        if internal_only:
            t_det = Table(table_data, colWidths=[65, 65, 65, 65, 80, 110, 65])
        else:
            t_det = Table(table_data, colWidths=[55, 75, 55, 55, 55, 70, 95, 55])
        t_det.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f2f2f2')),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,-1), 7),
            ('GRID', (0,0), (-1,-1), 0.3, colors.lightgrey),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ]))
        story.append(t_det)

    def draw_footer(canvas, doc):
        canvas.saveState()
        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(colors.grey)
        canvas.drawCentredString(A4[0]/2, 20, "sistema desenvolvido por: Julio Luiz Marques - Grupo Bandeirantes - Imobiliaria")
        canvas.drawRightString(A4[0] - 40, 20, f"Página {doc.page}")
        canvas.restoreState()

    doc.build(story, onFirstPage=draw_footer, onLaterPages=draw_footer)
    return filepath

if __name__ == "__main__":
    path = generate_full_inventory_pdf()
    print(f"PDF Inventário: {path}")
    path2 = generate_commission_report_pdf(1, 2026)
    print(f"PDF Comissoes Jan: {path2}")
def generate_individual_cancelation_pdf(contrato_id):
    import database
    contrato, parcelas = database.fetch_detalhes_contrato_cancelado(contrato_id)
    if not contrato: return None

    base_dir = os.path.dirname(os.path.abspath(__file__))
    logo_path = os.path.join(base_dir, "logo.png")
    output_dir = os.path.join(os.path.expanduser("~"), "Desktop", "Relatorios_ERP_Cancelados")
    if not os.path.exists(output_dir): os.makedirs(output_dir)
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
    filename = f"Relatorio_Cancelamento_{contrato['numero_contrato'].replace('/','-')}_{timestamp}.pdf"
    filepath = os.path.join(output_dir, filename)
    
    doc = SimpleDocTemplate(filepath, pagesize=A4)
    styles = getSampleStyleSheet()
    
    # Titulo custom
    t_style = ParagraphStyle('T', parent=styles['Heading1'], alignment=1, spaceAfter=20)
    h_style = ParagraphStyle('H', parent=styles['Normal'], alignment=1, fontSize=9, textColor=colors.grey)
    st_style = ParagraphStyle('ST', parent=styles['Heading2'], spaceBefore=15, spaceAfter=10, textColor=colors.HexColor('#2980b9'))

    story = []
    
    if os.path.exists(logo_path):
        img = Image(logo_path, width=60, height=80)
        img.hAlign = 'CENTER'
        story.append(img)
        
    story.append(Paragraph("GRUPO BANDEIRANTES - RELATÓRIO DE CANCELAMENTO", t_style))
    story.append(Paragraph(f"Documento para Fins de Conferência e Ordem Judicial", h_style))
    story.append(Spacer(1, 15))
    
    # Info Cliente
    story.append(Paragraph("DADOS DO CLIENTE E CONTRATO", st_style))
    c_data = [
        ["CLIENTE:", contrato['comprador_nome'].upper()],
        ["CPF:", contrato['comprador_cpf'] or "-"],
        ["CONTRATO:", contrato['numero_contrato']],
        ["LOTEAMENTO:", contrato['loteamento_nome']],
        ["LOTES:", contrato['lotes']]
    ]
    story.append(Table(c_data, colWidths=[120, 300]))
    
    # Auditoria Cancelamento
    story.append(Paragraph("AUDITORIA DE CANCELAMENTO", st_style))
    dt_c = contrato['data_cancelamento'].strftime("%d/%m/%Y %H:%M") if contrato['data_cancelamento'] else "-"
    a_data = [
        ["DATA CANCELAMENTO:", dt_c],
        ["MOTIVO:", contrato['motivo_cancelamento'] or "Não informado"],
        ["CANAL SOLICITAÇÃO:", contrato['metodo_cancelamento'] or "Não informado"],
        ["OPERADOR RESP.:", contrato['nome_operador'] or "Sistema"],
        ["ORDEM JUDICIAL:", "SIM (Lote Bloqueado)" if contrato['ordem_judicial'] else "NÃO (Lote Disponibilizado)"]
    ]
    story.append(Table(a_data, colWidths=[150, 320]))
    
    # Resumo Financeiro
    story.append(Paragraph("RESUMO FINANCEIRO (PAGAMENTOS)", st_style))
    total_val = float(contrato['valor_total'] or 0)
    total_pago = sum(float(p['valor_parcela']) for p in parcelas if p['status'] == 'Paga')
    def fmt(v): return f"R$ {v:,.2f}".replace(",", "v").replace(".", ",").replace("v", ".")
    
    res_data = [
        ["VALOR TOTAL CONTRATO:", fmt(total_val)],
        ["TOTAL PAGO PELO CLIENTE:", fmt(total_pago)]
    ]
    story.append(Table(res_data, colWidths=[200, 150]))
    
    # Tabela de Parcelas
    story.append(Paragraph("DETALHAMENTO DE PARCELAS", st_style))
    table_data = [["Nº", "Vencimento", "Status", "Pago em", "Valor"]]
    for p in parcelas:
        table_data.append([
            f"{p['numero_parcela']:02d}",
            p['data_vencimento'].strftime("%d/%m/%Y") if p['data_vencimento'] else "-",
            p['status'].upper(),
            p['data_pagamento'].strftime("%d/%m/%Y") if p['data_pagamento'] else "-",
            fmt(float(p['valor_parcela']))
        ])
    
    t = Table(table_data, colWidths=[40, 100, 100, 100, 100])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f2f2f2')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey)
    ]))
    story.append(t)
    
    # Footer disclaimer
    story.append(Spacer(1, 40))
    story.append(Paragraph("____________________________________________________", t_style))
    story.append(Paragraph("Assinatura do Responsável Administrativo", h_style))

    doc.build(story)
    return filepath
