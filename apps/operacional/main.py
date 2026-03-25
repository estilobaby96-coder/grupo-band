import customtkinter as ctk
from PIL import Image, ImageTk
import os
import time
import datetime
from database import *

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class OperacionalSystem(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Grupo Bandeirantes - Setor Operacional")
        
        width = 1100
        height = 750
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
        
        self.minsize(900, 600)
        self.curr_frame = None
        self.sidebar = None
        self.content_area = None
        self.user_data = None
        
        self.show_login()

    def clear_frame(self, frame=None):
        target = frame if frame else self.curr_frame
        if target:
            for widget in target.winfo_children():
                widget.destroy()
            target.destroy()
            if not frame:
                self.curr_frame = None

    def show_login(self):
        # Clear everything, not just curr_frame
        for widget in self.winfo_children():
            widget.destroy()
            
        self.curr_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.curr_frame.pack(expand=True)

        try:
            # Aproveita a logo existente do admin_system
            logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "admin_system", "logo.png")
            if os.path.exists(logo_path):
                logo_img = Image.open(logo_path)
                logo_ctk = ctk.CTkImage(light_image=logo_img, dark_image=logo_img, size=(220, 320))
                logo_label = ctk.CTkLabel(self.curr_frame, image=logo_ctk, text="")
                logo_label.pack(pady=10)
        except Exception:
            pass

        ctk.CTkLabel(self.curr_frame, text="SISTEMA OPERACIONAL", font=("Inter", 28, "bold"), text_color="#3498db").pack(pady=(0, 30))

        self.username_entry = ctk.CTkEntry(self.curr_frame, placeholder_text="Login (E-mail ou Usuário)", width=320, height=45, border_width=1)
        self.username_entry.pack(pady=10)

        self.password_entry = ctk.CTkEntry(self.curr_frame, placeholder_text="Senha", show="*", width=320, height=45, border_width=1)
        self.password_entry.pack(pady=10)

        self.login_button = ctk.CTkButton(self.curr_frame, text="ACESSAR RESTRIÇÃO", command=self.handle_login, 
                                        width=320, height=50, corner_radius=10, font=("Inter", 15, "bold"))
        self.login_button.pack(pady=30)
        
        self.error_lbl = ctk.CTkLabel(self.curr_frame, text="", text_color="#e74c3c")
        self.error_lbl.pack()

    def handle_login(self):
        user = self.username_entry.get().strip()
        pw = self.password_entry.get().strip()
        
        user_data = verificar_login(user, pw)
        if user_data:
            self.user_data = user_data
            self.start_animation()
        else:
            self.error_lbl.configure(text="Acesso Negado: Usuário ou senha incorretos.", text_color="#e74c3c")

    def start_animation(self):
        self.clear_frame()
        self.curr_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.curr_frame.pack(expand=True)

        nome_user = self.user_data['nome'].split(" ")[0] if self.user_data else "Operador"
        self.anim_label = ctk.CTkLabel(self.curr_frame, text=f"Bem-vindo(a), {nome_user}...", font=("Inter", 24, "bold"), text_color="#2ecc71")
        self.anim_label.pack(pady=20)
        
        progress = ctk.CTkProgressBar(self.curr_frame, orientation="horizontal", width=450, height=15, progress_color="#3498db")
        progress.pack(pady=20)
        progress.set(0)
        
        def step(v):
            if v <= 1:
                progress.set(v)
                self.after(30, lambda: step(v + 0.05))
            else:
                self.show_dashboard()
        
        self.after(200, lambda: step(0))

    def show_dashboard(self):
        self.clear_frame()
        self.after(50, lambda: self.state('zoomed'))
        
        # --- FOOTER ---
        self.footer = ctk.CTkFrame(self, height=35, fg_color="#0a0a0a", corner_radius=0)
        self.footer.pack(side="bottom", fill="x")
        
        lbl_version = ctk.CTkLabel(self.footer, text="Sistema Operacional - v1.0", font=("Inter", 11), text_color="#aaaaaa")
        lbl_version.pack(side="left", padx=20)
        
        lbl_dev = ctk.CTkLabel(self.footer, text="Desenvolvido por Julio Luiz Marques", font=("Inter", 11, "bold"), text_color="#7f8c8d")
        lbl_dev.pack(side="left", expand=True)
        
        status_f = ctk.CTkFrame(self.footer, fg_color="transparent")
        status_f.pack(side="right", padx=20)
        
        self.lbl_time = ctk.CTkLabel(status_f, text="", font=("Inter", 11), text_color="#aaaaaa")
        self.lbl_time.pack(side="left", padx=10)
        
        self.lbl_status = ctk.CTkLabel(status_f, text="● ONLINE", font=("Inter", 11, "bold"), text_color="#2ecc71")
        self.lbl_status.pack(side="left")
        
        def update_footer():
            if not hasattr(self, 'lbl_time') or not self.lbl_time.winfo_exists():
                return
            now = datetime.datetime.now()
            self.lbl_time.configure(text=now.strftime("%d/%m/%Y | %H:%M:%S"))
            
            # Check connection lightweight every 10 seconds
            if int(now.timestamp()) % 10 == 0:
                try:
                    conn = get_connection()
                    conn.cursor().execute("SELECT 1")
                    conn.close()
                    self.lbl_status.configure(text="● ONLINE", text_color="#2ecc71")
                except:
                    self.lbl_status.configure(text="● OFFLINE", text_color="#e74c3c")
                    
            self.after(1000, update_footer)
            
        update_footer()
        # --- END FOOTER ---
        
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0, fg_color="#1a1a1a")
        self.sidebar.pack(side="left", fill="y")
        
        try:
            logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "admin_system", "logo.png")
            logo_img = Image.open(logo_path)
            logo_ctk = ctk.CTkImage(light_image=logo_img, dark_image=logo_img, size=(80, 110))
            ctk.CTkLabel(self.sidebar, image=logo_ctk, text="").pack(pady=20)
        except:
            ctk.CTkLabel(self.sidebar, text=" GRUPO BAND \nOperacional", font=("Inter", 18, "bold")).pack(pady=20)
        
        # Identification Box
        user_f = ctk.CTkFrame(self.sidebar, fg_color="#2c3e50", corner_radius=8)
        user_f.pack(fill="x", padx=15, pady=(0, 20))
        ctk.CTkLabel(user_f, text=f"👤 {self.user_data['nome']}", font=("Inter", 12, "bold"), text_color="#fff").pack(pady=(10, 0))
        ctk.CTkLabel(user_f, text=f"CARGO: {self.user_data['cargo'].upper()}", font=("Inter", 11), text_color="#f1c40f").pack(pady=(0, 10))

        self.btn_disponibilidade = ctk.CTkButton(self.sidebar, text="🗺️ DISPONIBILIDADE", fg_color="transparent", 
                                            text_color=("gray90"), hover_color="#333333", anchor="w", 
                                            height=50, font=("Inter", 14), command=self.show_disponibilidade_page)
        self.btn_disponibilidade.pack(fill="x", padx=20, pady=5)
        
        self.btn_propostas = ctk.CTkButton(self.sidebar, text="📩 PROPOSTAS RECEBIDAS", fg_color="#e67e22", 
                                            text_color=("white"), hover_color="#d35400", anchor="w", 
                                            height=50, font=("Inter", 14, "bold"), command=self.show_propostas_page)
        self.btn_propostas.pack(fill="x", padx=20, pady=5)
        
        self.btn_vendas = ctk.CTkButton(self.sidebar, text="📈 VENDAS", fg_color="transparent", 
                                            text_color=("gray90"), hover_color="#333333", anchor="w", 
                                            height=50, font=("Inter", 14), command=self.show_vendas_page)
        self.btn_vendas.pack(fill="x", padx=20, pady=5)
        
        self.btn_contratos = ctk.CTkButton(self.sidebar, text="📑 MEUS CONTRATOS", fg_color="transparent", 
                                            text_color=("gray90"), hover_color="#333333", anchor="w", 
                                            height=50, font=("Inter", 14), command=self.show_contratos_page)
        self.btn_contratos.pack(fill="x", padx=20, pady=5)
        
        self.btn_financeiro = ctk.CTkButton(self.sidebar, text="💰 FINANCEIRO", fg_color="transparent", 
                                            text_color=("gray90"), hover_color="#333333", anchor="w", 
                                            height=50, font=("Inter", 14), command=self.show_financeiro_page)
        self.btn_financeiro.pack(fill="x", padx=20, pady=5)
        
        self.btn_sair = ctk.CTkButton(self.sidebar, text="🚪 ENCERRAR SESSÃO", fg_color="transparent", 
                                            text_color="#e74c3c", hover_color="#333333", anchor="w", 
                                            height=50, font=("Inter", 14, "bold"), command=self.logout)
        self.btn_sair.pack(side="bottom", fill="x", padx=20, pady=20)
        
        self.content_area = ctk.CTkFrame(self, corner_radius=20, fg_color="#0d0d0d")
        self.content_area.pack(side="right", expand=True, fill="both", padx=20, pady=20)
        
        self.show_disponibilidade_page()

    def clear_content(self):
        if self.content_area:
            for w in self.content_area.winfo_children():
                w.destroy()

    def show_propostas_page(self):
        self.clear_content()
        header = ctk.CTkFrame(self.content_area, fg_color="transparent")
        header.pack(fill="x", pady=20, padx=30)
        ctk.CTkLabel(header, text="Análise de Propostas Digitais", font=("Inter", 30, "bold"), text_color="#f39c12").pack(side="left")
        ctk.CTkLabel(header, text="Aprove os inputs digitais para enviá-los de modo automático para a seção de Vendas.", font=("Inter", 12)).pack(side="left", padx=20)
        
        sf = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        sf.pack(expand=True, fill="both", padx=30, pady=10)
        
        try:
            pt = fetch_propostas_pendentes()
            if not pt:
                ctk.CTkLabel(sf, text="✅ Nenhum corretor enviou propostas recenetemente. Pode relaxar!", font=("Inter", 16), text_color="#2ecc71").pack(pady=40)
            else:
                for p in pt:
                    f = ctk.CTkFrame(sf, fg_color="#1a1a1a", border_color="#e67e22", border_width=1, corner_radius=10)
                    f.pack(fill="x", pady=8)
                    ctk.CTkLabel(f, text=f"👤 Comprador: {p.get('cliente_nome', '')}  |  CPF: {p.get('cliente_cpf', '')}", font=("Inter", 18, "bold"), text_color="#ecf0f1").pack(anchor="w", padx=20, pady=(15, 5))
                    
                    info_txt = f"Corretor Responsável: {p.get('corretor_username')}   |   Loteamento: {p.get('loteamento_nome')}   |   Entrada: R$ {p.get('valor_entrada')}  |  Parcelas: {p.get('qtd_parcelas')}x"
                    ctk.CTkLabel(f, text=info_txt, font=("Inter", 13), text_color="#bdc3c7").pack(anchor="w", padx=20, pady=5)
                    
                    def aprovar(dados=p):
                        # Transição imediata para a tela de Vendas com Injetor de Dados
                        self.show_vendas_page()
                        self.ent_nome.delete(0, 'end'); self.ent_nome.insert(0, dados.get('cliente_nome') or "")
                        self.ent_cpf.delete(0, 'end'); self.ent_cpf.insert(0, dados.get('cliente_cpf') or "")
                        self.ent_tel.delete(0, 'end'); self.ent_tel.insert(0, dados.get('cliente_telefone') or "")
                        self.ent_email.delete(0, 'end'); self.ent_email.insert(0, dados.get('cliente_email') or "")
                        self.ent_cep.delete(0, 'end'); self.ent_cep.insert(0, dados.get('cliente_cep') or "")
                        self.ent_rua.delete(0, 'end'); self.ent_rua.insert(0, dados.get('cliente_logradouro') or "")
                        self.ent_num.delete(0, 'end'); self.ent_num.insert(0, dados.get('cliente_numero') or "")
                        self.ent_comp.delete(0, 'end'); self.ent_comp.insert(0, dados.get('cliente_complemento') or "")
                        self.ent_bairro.delete(0, 'end'); self.ent_bairro.insert(0, dados.get('cliente_bairro') or "")
                        
                        cid = dados.get('cliente_cidade') or ""
                        uf = dados.get('cliente_uf') or ""
                        cidade_uf = f"{cid} - {uf}".strip(" -")
                        self.ent_cidade.delete(0, 'end'); self.ent_cidade.insert(0, cidade_uf)
                        self.ent_entrada.delete(0, 'end'); self.ent_entrada.insert(0, str(dados.get('valor_entrada') or "0"))
                        self.cb_parcelas.set(str(dados.get('qtd_parcelas') or "1"))
                        
                        if dados.get('data_primeiro_vencimento'):
                            try: 
                                self.ent_vencimento.delete(0, 'end')
                                self.ent_vencimento.insert(0, dados['data_primeiro_vencimento'].strftime("%d/%m/%Y"))
                            except: pass
                            
                        # Limpa o registro da fila de pendentes no DB
                        aprovacao_proposta(dados['id'])
                        
                        # Set Loteamento
                        if dados.get('loteamento_nome') in getattr(self, "map_lotes", {}):
                            self.cb_loteamento.set(dados['loteamento_nome'])
                            # Triggar evento
                            try: self.cb_loteamento._command(dados['loteamento_nome'])
                            except: pass
                            
                    ctk.CTkButton(f, text="⚡ APROVAR E ENVIAR PARA VENDAS", fg_color="#2ecc71", hover_color="#27ae60", font=("Inter", 13, "bold"), command=aprovar).pack(anchor="e", padx=20, pady=(0, 15))
        except Exception as e:
            ctk.CTkLabel(sf, text="Erro ao conectar com propostas.", text_color="red").pack()
            print("Erro propostas:", e)

    def show_contratos_page(self):
        self.clear_content()
        header = ctk.CTkFrame(self.content_area, fg_color="transparent")
        header.pack(fill="x", pady=20, padx=30)
        
        ctk.CTkLabel(header, text="Consultar Contratos", font=("Inter", 30, "bold"), text_color="#f1c40f").pack(side="left")
        
        sf = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        sf.pack(expand=True, fill="both", padx=30, pady=10)
        
        try:
            import database
            vendas = database.fetch_contratos(self.user_data['usuario'])
            
            if not vendas:
                ctk.CTkLabel(sf, text="Você ainda não realizou nenhuma venda.", font=("Inter", 16), text_color="#aaaaaa").pack(pady=40)
                return
                
            for v in vendas:
                f = ctk.CTkFrame(sf, fg_color="#1a1a1a", corner_radius=10, border_color="#333", border_width=1)
                f.pack(fill="x", pady=8)
                
                # Formatação segura
                val = v.get('valor_total')
                if val is None or val == "": val = 0.0
                
                valor_brl = "Erro valor"
                try: valor_brl = f"R$ {float(val):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                except: pass
                
                dt = v.get('data_venda')
                dt_str = "Data Desconhecida"
                try: dt_str = dt.strftime("%d/%m/%Y às %H:%M") if dt else "Data Desconhecida"
                except: pass
                
                tf = ctk.CTkFrame(f, fg_color="transparent")
                tf.pack(side="left", fill="both", expand=True, padx=20, pady=15)
                
                comp_nome = v.get('comprador_nome') or "Cliente Não Mapeado nas Antigas"
                lote_nome = v.get('loteamento_nome') or "Loteamento Não Informado"
                lst_lotes = v.get('lotes') or "N/A"
                num_contr = v.get('numero_contrato') or "S/N"
                qtd_parc = v.get('qtd_parcelas') or 0
                
                # Determinar cor e texto do status
                status_raw = str(v.get('status_contrato') or 'Ativo').strip().lower()
                total_p = int(v.get('total_parcelas') or 0)
                pagas_p = int(v.get('parcelas_pagas') or 0)
                judicial = v.get('ordem_judicial', False)
                
                if status_raw == 'cancelado':
                    if judicial:
                        st_text = "● BLOQUEADO"
                        st_color = "#e67e22" # laranja
                    else:
                        st_text = "● CANCELADO"
                        st_color = "#e74c3c" # vermelho
                elif total_p > 0 and pagas_p >= total_p:
                    st_text = "● QUITADO"
                    st_color = "#9b59b6" # roxo/lilás
                else:
                    st_text = "● ATIVO"
                    st_color = "#2ecc71" # verde
                
                status_badge = ctk.CTkLabel(tf, text=st_text, font=("Inter", 11, "bold"), text_color=st_color)
                status_badge.pack(anchor="w", pady=(0, 2))
                
                ctk.CTkLabel(tf, text=f"🤝 {str(comp_nome).upper()}", font=("Inter", 18, "bold"), text_color="#e0e0e0").pack(anchor="w")
                ctk.CTkLabel(tf, text=f"Loteamento: {lote_nome}  |  Lotes: {lst_lotes}", font=("Inter", 14), text_color="#bdc3c7").pack(anchor="w", pady=(5, 0))
                ctk.CTkLabel(tf, text=f"Total: {valor_brl}  |  Parcelas: {qtd_parc}x ({pagas_p}/{total_p} Pagas)  |  Nº Contrato: {num_contr}", font=("Inter", 13), text_color="#2ecc71").pack(anchor="w")
                
                
                bf = ctk.CTkFrame(f, fg_color="transparent")
                bf.pack(side="right", padx=20, pady=15)
                
                ctk.CTkLabel(bf, text=f"Realizada em: {dt_str}", font=("Inter", 12)).pack(side="top", pady=(0, 10))
                
                # Definindo função interna com default argument para evitar closure bug
                def reabrir_pdf_func(dados_v=v):
                    import pdf_gen
                    import os
                    try:
                        pdf_path = pdf_gen.gerar_contrato_pdf(dados_v)
                        os.startfile(pdf_path)
                    except Exception as e:
                        import tkinter.messagebox as mb
                        mb.showerror("Erro PDF", str(e))
                        
                ctk.CTkButton(bf, text="📄 ABRIR CONTRATO", fg_color="#c0392b", hover_color="#e74c3c", font=("Inter", 12, "bold"), 
                              command=reabrir_pdf_func).pack(side="bottom")
        except Exception as outside_err:
            ctk.CTkLabel(sf, text=f"CRITICAL ERRO: {outside_err}", text_color="red").pack()

    def show_disponibilidade_page(self):
        self.clear_content()
        header = ctk.CTkFrame(self.content_area, fg_color="transparent")
        header.pack(fill="x", pady=20, padx=30)
        
        ctk.CTkLabel(header, text="Mapa de Disponibilidade", font=("Inter", 30, "bold")).pack(side="left")
        
        loteamentos = fetch_loteamentos()
        
        if not loteamentos:
            ctk.CTkLabel(self.content_area, text="Nenhum loteamento cadastrado.", font=("Inter", 16)).pack(pady=50)
            return

        filtros_f = ctk.CTkFrame(self.content_area, fg_color="#1a1a1a", corner_radius=10)
        filtros_f.pack(fill="x", padx=30, pady=10)
        
        ctk.CTkLabel(filtros_f, text="Loteamento:", font=("Inter", 14)).pack(side="left", padx=20, pady=15)
        
        self.selected_lot_id = ctk.StringVar(value=str(loteamentos[0]['id']))
        nomes_lots = {str(l['nome']): str(l['id']) for l in loteamentos}
        self.dict_quadras_disp = {}
        
        self.cb_lote_disp = ctk.CTkComboBox(filtros_f, width=250)
        self.cb_lote_disp.pack(side="left", padx=5)
        
        ctk.CTkLabel(filtros_f, text="Quadra:", font=("Inter", 14)).pack(side="left", padx=(20, 5))
        self.cb_quadra_disp = ctk.CTkComboBox(filtros_f, width=120)
        self.cb_quadra_disp.pack(side="left", padx=5)

        def on_quadra_change(*args):
            self.render_mapa_lotes()

        self.cb_quadra_disp.configure(command=on_quadra_change)
        
        def on_loteamento_change(*args):
            nome = self.cb_lote_disp.get()
            if nome not in nomes_lots: return
            self.selected_lot_id.set(nomes_lots[nome])
            
            quadras = fetch_quadras(nomes_lots[nome])
            self.dict_quadras_disp = {}
            if quadras:
                self.dict_quadras_disp = {f"Quadra {q['numero']}": q for q in quadras}
                # Option "Todas" if they want everything
                vals = ["Todas as Quadras"] + list(self.dict_quadras_disp.keys())
                self.cb_quadra_disp.configure(values=vals)
                self.cb_quadra_disp.set(vals[1]) # set to the first valid Quadra!
            else:
                self.cb_quadra_disp.configure(values=["Sem Quadras"])
                self.cb_quadra_disp.set("Sem Quadras")
                
            self.render_mapa_lotes()
            
        self.cb_lote_disp.configure(values=list(nomes_lots.keys()), command=on_loteamento_change)
        self.cb_lote_disp.set(list(nomes_lots.keys())[0])

        
        # Legend
        leg_f = ctk.CTkFrame(filtros_f, fg_color="transparent")
        leg_f.pack(side="right", padx=20)
        ctk.CTkLabel(leg_f, text="🟩 Disponível", font=("Inter", 12, "bold"), text_color="#2ecc71").pack(side="left", padx=10)
        ctk.CTkLabel(leg_f, text="🟨 Reservado", font=("Inter", 12, "bold"), text_color="#f1c40f").pack(side="left", padx=10)
        ctk.CTkLabel(leg_f, text="🟥 Vendido", font=("Inter", 12, "bold"), text_color="#e74c3c").pack(side="left", padx=10)
        
        self.map_container = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.map_container.pack(expand=True, fill="both", padx=30, pady=10)
        
        on_loteamento_change()

    def render_mapa_lotes(self):
        for w in self.map_container.winfo_children():
            w.destroy()
            
        l_id = self.selected_lot_id.get()
        quadras = fetch_quadras(l_id)
        
        if not quadras:
            ctk.CTkLabel(self.map_container, text="Nenhuma quadra encontrada.", text_color="#aaaaaa").pack(pady=40)
            return
        
        # Apply the explicit Quadra filter
        q_filter = getattr(self, "cb_quadra_disp", None)
        if q_filter:
            q_val = self.cb_quadra_disp.get()
            if q_val and q_val != "Todas as Quadras" and q_val != "Sem Quadras":
                # Filter down the valid quadras to strictly the selected one mathematically
                # Because the combobox holds "Quadra X", we match it
                if q_val in getattr(self, "dict_quadras_disp", {}):
                    quadras = [self.dict_quadras_disp[q_val]]
            
        for q in quadras:
            q_frame = ctk.CTkFrame(self.map_container, fg_color="#1a1a1a", corner_radius=10, border_color="#333", border_width=1)
            q_frame.pack(fill="x", pady=10)
            
            ctk.CTkLabel(q_frame, text=f"QUADRA {q['numero']}", font=("Inter", 16, "bold"), text_color="#f1c40f").pack(anchor="w", padx=20, pady=15)
            
            lotes = fetch_lotes(q['id'])
            if not lotes:
                ctk.CTkLabel(q_frame, text="Sem lotes.", text_color="#aaaaaa").pack(anchor="w", padx=20, pady=(0, 15))
                continue
                
            grid = ctk.CTkFrame(q_frame, fg_color="transparent")
            grid.pack(fill="x", padx=20, pady=(0, 20))
            
            col_count = 0
            row_count = 0
            max_cols = 10 
            
            for lt in lotes:
                status = lt.get('status', 'Disponível')
                
                if status == 'Vendido':
                    cor_fundo = "#e74c3c"
                    cor_hover = "#c0392b"
                    text_color = "white"
                elif status == 'Reservado':
                    cor_fundo = "#f1c40f"
                    cor_hover = "#f39c12"
                    text_color = "black"
                else:
                    cor_fundo = "#2ecc71"
                    cor_hover = "#27ae60"
                    text_color = "white"
                
                txt_lbl = f"Lte {lt['numero']}"
                
                btn_lt = ctk.CTkButton(grid, text=txt_lbl, width=65, height=45, fg_color=cor_fundo, hover_color=cor_hover,
                                    font=("Inter", 11, "bold"), text_color=text_color, corner_radius=6, 
                                    command=lambda x=lt: self.show_lote_details_dialog(x))
                btn_lt.grid(row=row_count, column=col_count, padx=5, pady=5)
                
                col_count += 1
                if col_count >= max_cols:
                    col_count = 0
                    row_count += 1

    def show_lote_details_dialog(self, lot_basic):
        # Busca dados frescos do BD
        l = fetch_lote_by_id(lot_basic['id'])
        if not l: return

        dialog = ctk.CTkToplevel(self)
        dialog.title(f"Gestão do Lote {l['numero']}")
        dialog.geometry("500x550")
        dialog.configure(fg_color="#1a1a1a")
        
        dialog.update_idletasks()
        sw = dialog.winfo_screenwidth()
        sh = dialog.winfo_screenheight()
        x = (sw // 2) - (500 // 2)
        y = (sh // 2) - (550 // 2)
        dialog.geometry(f"500x550+{x}+{y}")
        
        dialog.transient(self)
        dialog.grab_set()

        status = l.get('status', 'Disponível')
        cor_status = "#2ecc71" if status == 'Disponível' else "#f1c40f" if status == 'Reservado' else "#e74c3c"
        
        ctk.CTkLabel(dialog, text=f"LOTE {l['numero']}", font=("Inter", 24, "bold")).pack(pady=(20, 5))
        ctk.CTkLabel(dialog, text=status.upper(), font=("Inter", 14, "bold"), text_color=cor_status).pack()

        info_frame = ctk.CTkFrame(dialog, fg_color="#121212", corner_radius=10)
        info_frame.pack(fill="x", padx=30, pady=20)

        # Detalhes do Lote
        area = float(l.get('area_m2') or 0.0)
        pm2 = float(l.get('preco_m2') or 0.0)
        vtotal = area * pm2
        
        details = [
            ("📏 Metragem:", f"{area:,.2f} m²"),
            ("💰 Preço/m²:", f"R$ {pm2:,.2f}"),
            ("🏦 Valor Total:", f"R$ {vtotal:,.2f}"),
            ("🛣️ Frente Pista:", "Sim" if l.get('frente_pista') else "Não")
        ]
        
        for i, (label, val) in enumerate(details):
            ctk.CTkLabel(info_frame, text=label, font=("Inter", 12), text_color="#aaaaaa").grid(row=i, column=0, padx=20, pady=5, sticky="w")
            ctk.CTkLabel(info_frame, text=val.replace(".", ","), font=("Inter", 13, "bold")).grid(row=i, column=1, padx=20, pady=5, sticky="e")

        # Se Reservado, mostra detalhes da reserva
        if status == 'Reservado':
            res_frame = ctk.CTkFrame(dialog, fg_color="#2c3e50", corner_radius=10)
            res_frame.pack(fill="x", padx=30, pady=(0, 20))
            
            ctk.CTkLabel(res_frame, text="DETALHES DA RESERVA", font=("Inter", 11, "bold"), text_color="#f1c40f").pack(pady=(10, 5))
            ctk.CTkLabel(res_frame, text=f"Cliente: {l['reserva_cliente']}", font=("Inter", 13, "bold")).pack()
            
            venc = l.get('reserva_vencimento')
            venc_str = venc.strftime("%d/%m/%Y %H:%M") if venc else "-"
            ctk.CTkLabel(res_frame, text=f"Vencimento: {venc_str}", font=("Inter", 12), text_color="#aaaaaa").pack(pady=(0, 10))

        # --- AÇÕES ---
        actions_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        actions_frame.pack(fill="x", padx=30)

        if status == 'Disponível':
            def ir_venda():
                dialog.destroy()
                # Salva o lote no carrinho do Operacional
                self.lotes_selecionados = [l]
                self.show_vendas_page()
                # Injeta o loteamento e quadra
                self.cb_loteamento.set(l['loteamento_nome'] if 'loteamento_nome' in l else self.cb_lote_disp.get())
                # Como renderizar_mapa_lotes limpa coisas, precisamos garantir que o carrinho renderize
                self.after(200, lambda: self._render_carrinho() if hasattr(self, '_render_carrinho') else None)

            def open_reserva():
                res_win = ctk.CTkToplevel(dialog)
                res_win.title("Fazer Reserva")
                res_win.geometry("350x300")
                res_win.grab_set()
                
                ctk.CTkLabel(res_win, text="Nome do Cliente:").pack(pady=(20, 0))
                e_cli = ctk.CTkEntry(res_win, width=250)
                e_cli.pack(pady=5)
                
                ctk.CTkLabel(res_win, text="Corretor Responsável:").pack(pady=(10, 0))
                corretores = fetch_corretores()
                dict_c = {c['nome']: c['id'] for c in corretores}
                cb_c = ctk.CTkComboBox(res_win, values=list(dict_c.keys()), width=250)
                cb_c.pack(pady=5)
                
                def confirmar():
                    cli = e_cli.get()
                    corr_nome = cb_c.get()
                    if cli and corr_nome in dict_c:
                        reservar_lote(l['id'], cli, dict_c[corr_nome])
                        res_win.destroy()
                        dialog.destroy()
                        self.render_mapa_lotes()
                
                ctk.CTkButton(res_win, text="CONFIRMAR RESERVA", fg_color="#f1c40f", text_color="black", command=confirmar).pack(pady=20)

            ctk.CTkButton(actions_frame, text="➕ RESERVAR LOTE", fg_color="#f1c40f", text_color="black", height=45, font=("Inter", 13, "bold"), command=open_reserva).pack(fill="x", pady=5)
            ctk.CTkButton(actions_frame, text="🤝 REGISTRAR VENDA", fg_color="#2ecc71", height=45, font=("Inter", 13, "bold"), command=ir_venda).pack(fill="x", pady=5)

        elif status == 'Reservado':
            def cancelar():
                update_status_lote(l['id'], 'Disponível')
                dialog.destroy()
                self.render_mapa_lotes()
            
            def converter_venda():
                dialog.destroy()
                # Injeta o cliente da reserva se tiver
                self.lotes_selecionados = [l]
                self.show_vendas_page()
                self.ent_nome.insert(0, l['reserva_cliente'])
                self.after(200, lambda: self._render_carrinho())

            ctk.CTkButton(actions_frame, text="❌ CANCELAR RESERVA (LIBERAR)", fg_color="#e74c3c", height=45, font=("Inter", 13, "bold"), command=cancelar).pack(fill="x", pady=5)
            ctk.CTkButton(actions_frame, text="🤝 CONVERTER EM VENDA", fg_color="#2ecc71", height=45, font=("Inter", 13, "bold"), command=converter_venda).pack(fill="x", pady=5)

        elif status == 'Vendido':
            ctk.CTkLabel(actions_frame, text="Lote comercializado e com contrato ativo.\nPara cancelamentos, vá ao portal Financeiro.", font=("Inter", 11), text_color="#aaaaaa").pack(pady=10)

        ctk.CTkButton(dialog, text="Voltar para o Mapa", fg_color="transparent", border_width=1, command=dialog.destroy).pack(side="bottom", pady=20)

    def show_vendas_page(self):
        self.clear_content()
        
        header = ctk.CTkFrame(self.content_area, fg_color="transparent")
        header.pack(fill="x", pady=(20, 10), padx=30)
        
        ctk.CTkLabel(header, text="Nova Venda / Contrato", font=("Inter", 30, "bold"), text_color="#3498db").pack(side="left")
        ctk.CTkLabel(header, text="*Preencha todos os dados com atenção. Em breve o sistema vai gerar o arquivo PDF automaticamente baseado no modelo do Loteamento.", font=("Inter", 12), text_color="#e74c3c").pack(side="left", padx=20, pady=10)
        
        scroll = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        scroll.pack(expand=True, fill="both", padx=20, pady=10)
        
        # 1. DADOS DO LOTE
        f_lote = ctk.CTkFrame(scroll, fg_color="#1a1a1a", corner_radius=10)
        f_lote.pack(fill="x", pady=10, ipady=10)
        ctk.CTkLabel(f_lote, text="1. DADOS DO LOTE", font=("Inter", 16, "bold"), text_color="#2ecc71").pack(anchor="w", padx=20, pady=(15, 5))
        
        grid_lote = ctk.CTkFrame(f_lote, fg_color="transparent")
        grid_lote.pack(fill="x", padx=20)
        
        ctk.CTkLabel(grid_lote, text="Loteamento:").grid(row=0, column=0, sticky="w", pady=5)
        self.cb_loteamento = ctk.CTkComboBox(grid_lote, width=280)
        self.cb_loteamento.grid(row=1, column=0, padx=(0, 20), sticky="w")
        
        ctk.CTkLabel(grid_lote, text="Nº Contrato:").grid(row=0, column=1, sticky="w", pady=5)
        self.ent_contrato = ctk.CTkEntry(grid_lote, width=150, placeholder_text="Ex: 0001/2026")
        self.ent_contrato.grid(row=1, column=1, padx=(0, 20), sticky="w")
        
        ctk.CTkLabel(grid_lote, text="Quadra:").grid(row=2, column=0, sticky="w", pady=5)
        self.cb_quadra = ctk.CTkComboBox(grid_lote, width=120)
        self.cb_quadra.grid(row=3, column=0, padx=(0, 20), sticky="w")
        
        ctk.CTkLabel(grid_lote, text="Selecionar Lote:").grid(row=2, column=1, sticky="w", pady=5)
        f_seleciona = ctk.CTkFrame(grid_lote, fg_color="transparent")
        f_seleciona.grid(row=3, column=1, columnspan=2, sticky="w")
        self.cb_lote = ctk.CTkComboBox(f_seleciona, width=120)
        self.cb_lote.pack(side="left", padx=(0, 10))
        
        self.lbl_preco_unid = ctk.CTkLabel(f_seleciona, text="R$ 0,00")
        self.lbl_preco_unid.pack(side="left", padx=(0, 10))
        
        self.lotes_selecionados = []
        
        def add_lote_carrinho():
            nome_lote = self.cb_lote.get()
            if not nome_lote or nome_lote not in self.dict_lotes_db: return
            lt = self.dict_lotes_db[nome_lote]
            if any(x['id'] == lt['id'] for x in self.lotes_selecionados): return
            self.lotes_selecionados.append(lt)
            _render_carrinho()
            
        def rem_lote_carrinho(lid):
            self.lotes_selecionados = [x for x in self.lotes_selecionados if x['id'] != lid]
            _render_carrinho()
            
        btn_add = ctk.CTkButton(f_seleciona, text="+ Adicionar", width=80, fg_color="#3498db", hover_color="#2980b9", command=add_lote_carrinho)
        btn_add.pack(side="left")
        
        self.frame_carrinho = ctk.CTkScrollableFrame(grid_lote, height=70, fg_color="#2a2a2a")
        self.frame_carrinho.grid(row=4, column=0, columnspan=2, pady=(10, 0), sticky="ew", padx=(0, 20))
        
        ctk.CTkLabel(grid_lote, text="Valor Total dos Lotes (R$):").grid(row=4, column=2, sticky="sw", pady=(10, 5), padx=20)
        self.ent_valor_lote = ctk.CTkEntry(grid_lote, width=150, placeholder_text="0,00",
                                           border_color="#e67e22", border_width=2)
        self.ent_valor_lote.grid(row=5, column=2, sticky="nw", padx=20)
        ctk.CTkLabel(grid_lote, text="✎ editável p/ renegociação", font=("Inter", 10), text_color="#e67e22").grid(row=6, column=2, sticky="nw", padx=20)
        
        def _render_carrinho():
            for w in self.frame_carrinho.winfo_children(): w.destroy()
            calc_total = 0
            for lt in self.lotes_selecionados:
                area = float(lt['area_m2'])
                pm2 = float(lt.get('preco_m2') or 0)
                t = area * pm2
                calc_total += t
                f = ctk.CTkFrame(self.frame_carrinho, fg_color="transparent")
                f.pack(fill="x", pady=2)
                ctk.CTkLabel(f, text=f"✅ Lote {lt['numero']} - {area}m² - R$ {t:,.2f}").pack(side="left")
                ctk.CTkButton(f, text="X", width=30, fg_color="#e74c3c", hover_color="#c0392b",
                              command=lambda x=lt['id']: rem_lote_carrinho(x)).pack(side="right")
            
            self.valor_total_lotes_db = calc_total
            self.ent_valor_lote.delete(0, 'end')
            self.ent_valor_lote.insert(0, f"{calc_total:,.2f}".replace(",", "v").replace(".", ",").replace("v", "."))
            if hasattr(self, 'calcular_parcelas_agora'): self.calcular_parcelas_agora()
        
        def _on_valor_lote_edit(*args):
            """Permite ao operador editar manualmente o valor total (para renegociações antigas)."""
            try:
                raw = self.ent_valor_lote.get().strip().replace("R$", "").replace(" ", "")
                if "," in raw and "." in raw:
                    val_str = raw.replace(".", "").replace(",", ".")
                elif "," in raw:
                    val_str = raw.replace(",", ".")
                else:
                    val_str = raw
                self.valor_total_lotes_db = float(val_str) if val_str else 0.0
                if hasattr(self, 'calcular_parcelas_agora'): self.calcular_parcelas_agora()
            except Exception:
                pass
        
        self.ent_valor_lote.bind("<KeyRelease>", _on_valor_lote_edit)
        
        # --- CARREGAR LOTEAMENTOS ---
        loteamentos = fetch_loteamentos()
        self.dict_lotes_db = {} 
        self.dict_quadras_db = {}
        
        if loteamentos:
            map_lotes = {str(l['nome']): l for l in loteamentos}
            self.map_lotes = map_lotes
            self.cb_loteamento.configure(values=list(map_lotes.keys()))
            
            def load_quadras(nome_lot):
                l_data = self.map_lotes[nome_lot]
                lid = str(l_data['id'])
                
                next_c = l_data.get('next_contrato') or ""
                self.ent_contrato.delete(0, 'end')
                self.ent_contrato.insert(0, next_c)
                
                quadras = fetch_quadras(lid)
                if not quadras:
                    self.cb_quadra.configure(values=["Sem quadras"])
                    self.cb_quadra.set("Sem quadras")
                    self.cb_lote.configure(values=["-"])
                    self.cb_lote.set("-")
                    return
                
                self.dict_quadras_db = {f"Quadra {q['numero']}": str(q['id']) for q in quadras}
                self.cb_quadra.configure(values=list(self.dict_quadras_db.keys()))
                self.cb_quadra.set(list(self.dict_quadras_db.keys())[0])
                load_lotes(list(self.dict_quadras_db.keys())[0])
                
            def load_lotes(nome_q):
                if nome_q == "Sem quadras": return
                qid = self.dict_quadras_db[nome_q]
                lotes = fetch_lotes(qid)
                
                self.dict_lotes_db = {}
                disponiveis = []
                for lt in lotes:
                    # So vende se não estiver vendido
                    if lt.get('status', 'Disponível') != 'Vendido':
                        nm = f"Lote {lt['numero']}"
                        disponiveis.append(nm)
                        self.dict_lotes_db[nm] = lt
                        
                if not disponiveis:
                    self.cb_lote.configure(values=["Nenhum lote disp."])
                    self.cb_lote.set("Nenhum lote disp.")
                    self.ent_valor_lote.delete(0, 'end')
                else:
                    self.cb_lote.configure(values=disponiveis)
                    self.cb_lote.set(disponiveis[0])
                    fill_lote_price(disponiveis[0])
                    
            def fill_lote_price(nome_lote):
                if nome_lote not in self.dict_lotes_db: return
                lt = self.dict_lotes_db[nome_lote]
                area = float(lt['area_m2'])
                preco_m2_val = lt.get('preco_m2')
                if preco_m2_val is None:
                    preco_m2_val = 0
                preco_m2 = float(preco_m2_val)
                total = area * preco_m2
                self.lbl_preco_unid.configure(text=f"R$ {total:,.2f}".replace(",", "v").replace(".", ",").replace("v", "."))
                
            self.cb_loteamento.configure(command=load_quadras)
            self.cb_quadra.configure(command=load_lotes)
            self.cb_lote.configure(command=fill_lote_price)
            
            # Start flow
            self.cb_loteamento.set(list(map_lotes.keys())[0])
            load_quadras(list(map_lotes.keys())[0])
        else:
            self.cb_loteamento.configure(values=["Nenhum Loteamento"])
            self.cb_loteamento.set("Nenhum Loteamento")
            
        # -----------------------------
        
        # 2. DADOS DO COMPRADOR
        f_cli = ctk.CTkFrame(scroll, fg_color="#1a1a1a", corner_radius=10)
        f_cli.pack(fill="x", pady=10, ipady=10)
        ctk.CTkLabel(f_cli, text="2. DADOS DO COMPRADOR(A)", font=("Inter", 16, "bold"), text_color="#3498db").pack(anchor="w", padx=20, pady=(15, 5))
        
        grid_cli = ctk.CTkFrame(f_cli, fg_color="transparent")
        grid_cli.pack(fill="x", padx=20)
        
        ctk.CTkLabel(grid_cli, text="Nome Completo:").grid(row=0, column=0, sticky="w", pady=5)
        self.ent_nome = ctk.CTkEntry(grid_cli, width=350, placeholder_text="Nome do cliente sem abreviações")
        self.ent_nome.grid(row=1, column=0, padx=(0, 20), sticky="w")
        
        ctk.CTkLabel(grid_cli, text="CPF:").grid(row=0, column=1, sticky="w", pady=5)
        self.ent_cpf = ctk.CTkEntry(grid_cli, width=170, placeholder_text="000.000.000-00")
        self.ent_cpf.grid(row=1, column=1, padx=(0, 20), sticky="w")
        
        ctk.CTkLabel(grid_cli, text="Telefone / WhatsApp:").grid(row=0, column=2, sticky="w", pady=5)
        self.ent_tel = ctk.CTkEntry(grid_cli, width=170, placeholder_text="(00) 00000-0000")
        self.ent_tel.grid(row=1, column=2, padx=(0, 20), sticky="w")

        ctk.CTkLabel(grid_cli, text="E-mail:").grid(row=0, column=3, sticky="w", pady=5)
        self.ent_email = ctk.CTkEntry(grid_cli, width=300, placeholder_text="email@exemplo.com")
        self.ent_email.grid(row=1, column=3, sticky="w")

        # Row 2: CEP e Logradouro
        ctk.CTkLabel(grid_cli, text="CEP:").grid(row=2, column=0, sticky="w", pady=(10, 5))
        f_cep = ctk.CTkFrame(grid_cli, fg_color="transparent")
        f_cep.grid(row=3, column=0, sticky="w", padx=(0, 20))
        self.ent_cep = ctk.CTkEntry(f_cep, width=120, placeholder_text="00000-000")
        self.ent_cep.pack(side="left", padx=(0, 10))
        
        def fetch_cep(*args):
            cep = self.ent_cep.get().replace("-", "").replace(".", "").strip()
            if len(cep) != 8: return
            
            import threading
            import requests
            def _get():
                try:
                    resp = requests.get(f"https://viacep.com.br/ws/{cep}/json/", timeout=5)
                    if resp.status_code == 200:
                        data = resp.json()
                        if not data.get("erro"):
                            self.ent_rua.delete(0, 'end')
                            self.ent_rua.insert(0, data.get('logradouro', ''))
                            self.ent_bairro.delete(0, 'end')
                            self.ent_bairro.insert(0, data.get('bairro', ''))
                            self.ent_cidade.delete(0, 'end')
                            self.ent_cidade.insert(0, f"{data.get('localidade', '')} - {data.get('uf', '')}")
                            self.ent_num.focus()
                except Exception:
                    pass
            threading.Thread(target=_get, daemon=True).start()
             
        btn_cep = ctk.CTkButton(f_cep, text="🔍 Buscar", width=80, command=fetch_cep)
        btn_cep.pack(side="left")

        ctk.CTkLabel(grid_cli, text="Logradouro (Rua/Av):").grid(row=2, column=1, columnspan=2, sticky="w", pady=(10, 5))
        self.ent_rua = ctk.CTkEntry(grid_cli, width=390)
        self.ent_rua.grid(row=3, column=1, columnspan=2, sticky="w")
        
        # Row 4: Num, Compl, Bairro, Cidade
        ctk.CTkLabel(grid_cli, text="Nº / SN:").grid(row=4, column=0, sticky="w", pady=(10, 5))
        self.ent_num = ctk.CTkEntry(grid_cli, width=80)
        self.ent_num.grid(row=5, column=0, sticky="w", padx=(0, 20))

        ctk.CTkLabel(grid_cli, text="Complemento (Ap, Bloco, etc):").grid(row=4, column=1, sticky="w", pady=(10, 5))
        self.ent_comp = ctk.CTkEntry(grid_cli, width=220)
        self.ent_comp.grid(row=5, column=1, sticky="w", padx=(0, 20))
        
        f_bairro_cidade = ctk.CTkFrame(grid_cli, fg_color="transparent")
        f_bairro_cidade.grid(row=5, column=2, sticky="w")
        
        ctk.CTkLabel(grid_cli, text="Bairro e Cidade/UF:").grid(row=4, column=2, sticky="w", pady=(10, 5))
        self.ent_bairro = ctk.CTkEntry(f_bairro_cidade, width=160, placeholder_text="Bairro")
        self.ent_bairro.pack(side="left", padx=(0, 8))
        self.ent_cidade = ctk.CTkEntry(f_bairro_cidade, width=190, placeholder_text="Cidade - UF")
        self.ent_cidade.pack(side="left")
        
        # 3. DADOS DO CORRETOR (OBRIGATÓRIO)
        f_corr = ctk.CTkFrame(scroll, fg_color="#1a1a1a", corner_radius=10)
        f_corr.pack(fill="x", pady=10, ipady=10)
        ctk.CTkLabel(f_corr, text="3. DADOS DO CORRETOR RESPONSÁVEL", font=("Inter", 16, "bold"), text_color="#2ecc71").pack(anchor="w", padx=20, pady=(15, 5))
        
        grid_corr = ctk.CTkFrame(f_corr, fg_color="transparent")
        grid_corr.pack(fill="x", padx=20)
        
        ctk.CTkLabel(grid_corr, text="Selecione o Corretor da Venda:").grid(row=0, column=0, sticky="w", pady=5)
        
        # Fetch corretores
        corretores = fetch_corretores()
        self.dict_corretores_sale = {f"{c['nome']} (CRECI: {c['creci']})": c['id'] for c in corretores}
        lista_c = ["VENDA DIRETA (EMPRESA)"] + list(self.dict_corretores_sale.keys())
        
        self.cb_corretor_venda = ctk.CTkComboBox(grid_corr, values=lista_c, width=450, height=35)
        self.cb_corretor_venda.grid(row=1, column=0, sticky="w", padx=(0, 20))
        self.cb_corretor_venda.set(lista_c[0])
        
        ctk.CTkLabel(grid_corr, text="⚠️ Obrigatório para cálculo de comissões futuras.", font=("Inter", 11), text_color="#aaaaaa").grid(row=2, column=0, sticky="w")

        # 4. CONDIÇÕES DE PAGAMENTO
        f_pgto = ctk.CTkFrame(scroll, fg_color="#1a1a1a", corner_radius=10)
        f_pgto.pack(fill="x", pady=10, ipady=10)
        ctk.CTkLabel(f_pgto, text="4. CONDIÇÕES DE PAGAMENTO", font=("Inter", 16, "bold"), text_color="#f39c12").pack(anchor="w", padx=20, pady=(15, 5))
        
        grid_pgto = ctk.CTkFrame(f_pgto, fg_color="transparent")
        grid_pgto.pack(fill="x", padx=20)
        
        ctk.CTkLabel(grid_pgto, text="Sinal / Entrada (R$):").grid(row=0, column=0, sticky="w", pady=5)
        self.ent_entrada = ctk.CTkEntry(grid_pgto, width=150, placeholder_text="0,00")
        self.ent_entrada.grid(row=1, column=0, padx=(0, 20), sticky="w")
        
        ctk.CTkLabel(grid_pgto, text="Quantidade de Parcelas:").grid(row=0, column=1, sticky="w", pady=5)
        self.cb_parcelas = ctk.CTkComboBox(grid_pgto, values=[str(i) for i in range(1, 241)], width=180) # 1 a 240 vezes
        self.cb_parcelas.set("120")
        self.cb_parcelas.grid(row=1, column=1, padx=(0, 20), sticky="w")
        
        ctk.CTkLabel(grid_pgto, text="Valor da Parcela (R$):").grid(row=0, column=2, sticky="w", pady=5)
        self.ent_vparcela = ctk.CTkEntry(grid_pgto, width=150, placeholder_text="0,00")
        self.ent_vparcela.grid(row=1, column=2, padx=(0, 20), sticky="w")
        
        ctk.CTkLabel(grid_pgto, text="Data de Vencimento Inicial:").grid(row=0, column=3, sticky="w", pady=5)
        self.ent_vencimento = ctk.CTkEntry(grid_pgto, width=150, placeholder_text="DD/MM/AAAA")
        self.ent_vencimento.grid(row=1, column=3, sticky="w")
        
        # Label de conferência em tempo real
        self.lbl_breakdown = ctk.CTkLabel(grid_pgto, text="💡 Preencha a entrada e selecione as parcelas para calcular automaticamente", 
                                           font=("Inter", 11), text_color="#f39c12")
        self.lbl_breakdown.grid(row=2, column=0, columnspan=4, sticky="w", pady=(8, 0))

        def _calc_parcelas(*args):
            try:
                # Total em float puro (já calculado como float no carrinho)
                val_total = getattr(self, 'valor_total_lotes_db', 0.0)
                
                # Parse ROBUSTO da entrada - suporta tanto '9.520,96' quanto '9520.96'
                ent_raw = self.ent_entrada.get().strip().replace("R$", "").replace(" ", "")
                if "," in ent_raw and "." in ent_raw:
                    # Formato BR: 9.520,96 → remover ponto de milhar, trocar vírgula por ponto
                    ent_str = ent_raw.replace(".", "").replace(",", ".")
                elif "," in ent_raw:
                    # Só vírgula (decimal BR): 9520,96 → 9520.96
                    ent_str = ent_raw.replace(",", ".")
                else:
                    # Só ponto ou sem separador: já é float US ou número inteiro
                    ent_str = ent_raw
                val_entrada = float(ent_str) if ent_str else 0.0
                
                # Numero parcelas
                qtd_str = self.cb_parcelas.get().strip()
                qtd_parcelas = int(qtd_str) if qtd_str.isdigit() else 1
                if qtd_parcelas < 1: qtd_parcelas = 1
                
                saldo = val_total - val_entrada
                if saldo < 0: saldo = 0.0
                
                val_parcela = saldo / qtd_parcelas
                
                # TRUNCAR na 2ª casa decimal sem arredondar pra cima:
                import math
                val_parcela_truncada = math.floor(val_parcela * 100) / 100

                self.ent_vparcela.delete(0, 'end')
                self.ent_vparcela.insert(0, f"{val_parcela_truncada:,.2f}".replace(",", "v").replace(".", ",").replace("v", "."))
                
                # Mostrar breakdown para conferência
                saldo_brl = f"R$ {saldo:,.2f}".replace(",","v").replace(".",",").replace("v",".")
                if hasattr(self, 'lbl_breakdown'):
                    self.lbl_breakdown.configure(text=f"💡 Saldo a parcelar: {saldo_brl} ÷ {qtd_parcelas} parcelas")
            except Exception:
                pass
                
        self.calcular_parcelas_agora = _calc_parcelas
        self.ent_entrada.bind("<KeyRelease>", _calc_parcelas)
        self.cb_parcelas.configure(command=_calc_parcelas)
        self.cb_parcelas.bind("<KeyRelease>", _calc_parcelas)

        bot_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        bot_frame.pack(fill="x", pady=20)
        
        def finalizar_venda():
            if not getattr(self, 'lotes_selecionados', []):
                import tkinter.messagebox as mb
                mb.showwarning("Aviso", "Selecione pelo menos um lote!")
                return
                
            # Validar Corretor
            check_c = self.cb_corretor_venda.get()
            if check_c == "VENDA DIRETA (EMPRESA)":
                corretor_id_final = None
            elif check_c in self.dict_corretores_sale:
                corretor_id_final = self.dict_corretores_sale[check_c]
            else:
                import tkinter.messagebox as mb
                mb.showwarning("Corretor Obrigatório", "Por favor, selecione uma opção válida!")
                return
            
            # Simple confirmation dialog
            dialog = ctk.CTkToplevel(self)
            dialog.title("Confirmar Venda e Contrato")
            dialog.geometry("500x300")
            dialog.transient(self)
            
            # Centralizar na tela
            dialog.update_idletasks()
            sw = dialog.winfo_screenwidth()
            sh = dialog.winfo_screenheight()
            x = (sw // 2) - (500 // 2)
            y = (sh // 2) - (300 // 2)
            dialog.geometry(f"500x300+{x}+{y}")
            
            dialog.grab_set()
            
            lotes_str = ", ".join([str(x['numero']) for x in self.lotes_selecionados])
            
            ctk.CTkLabel(dialog, text="Deseja confirmar a venda?", font=("Inter", 18, "bold")).pack(pady=20)
            ctk.CTkLabel(dialog, text=f"Os Lotes ({lotes_str}) ficarão indisponíveis e \nmudarão para VENDIDO em ambos os sistemas.").pack()
            
            def confirma_sim():
                lid = None
                loteamento_nome = self.cb_loteamento.get()
                if loteamento_nome in getattr(self, "map_lotes", {}):
                    lid = self.map_lotes[loteamento_nome]['id']

                # Extrair dados para o BD e PDF
                try:
                    num_contrato = self.ent_contrato.get().strip()
                    val_total = getattr(self, 'valor_total_lotes_db', 0.0)
                    
                    ent_str = self.ent_entrada.get().strip().replace("R$", "").replace(".", "").replace(",", ".")
                    sinal = float(ent_str) if ent_str else 0.0
                    
                    qtd_str = self.cb_parcelas.get().strip()
                    qtd_parc = int(qtd_str) if qtd_str.isdigit() else 1
                    
                    parc_str = self.ent_vparcela.get().strip().replace("R$", "").replace(".", "").replace(",", ".")
                    v_parc = float(parc_str) if parc_str else 0.0
                    
                    # === CALCULAR METRAGENS E LOTES BONITOS (INTELIGÊNCIA EXIGIDA) ===
                    l_nums = []
                    sum_m2 = 0.0
                    q_ids = set()
                    
                    for x in self.lotes_selecionados:
                        n = str(x.get('numero', '')).replace('Lte ', '').strip()
                        if n: l_nums.append(n)
                        sum_m2 += float(x.get('area_m2') or 0.0)
                        if x.get('quadra_id'): q_ids.add(x.get('quadra_id'))
                        
                    if len(l_nums) > 1:
                        lotes_bonito = ", ".join(l_nums[:-1]) + " e " + l_nums[-1]
                    else:
                        lotes_bonito = l_nums[0] if l_nums else str(lotes_str)
                        
                    # Obter nomes de Quadras
                    quadras_str = ""
                    if q_ids:
                        qd_nomes = []
                        import database
                        conn = database.get_connection()
                        cur = conn.cursor()
                        for qid in q_ids:
                            cur.execute("SELECT numero FROM quadras WHERE id=%s", (qid,))
                            res = cur.fetchone()
                            if res: qd_nomes.append(str(res[0]).replace('Quadra', '').strip())
                        cur.close()
                        conn.close()
                        
                        if len(qd_nomes) > 1:
                            quadras_str = ", ".join(qd_nomes[:-1]) + " e " + qd_nomes[-1]
                        else:
                            quadras_str = qd_nomes[0] if qd_nomes else ""
                            
                    metragem_str = f"{sum_m2:g}m²".replace(".", ",")
                    # ==============================================================
                    
                    ahora = datetime.datetime.now()
                    
                    data_venda = {
                        "numero_contrato": num_contrato,
                        "loteamento_id": lid,
                        "loteamento_nome": loteamento_nome,
                        "lotes": lotes_bonito,
                        "valor_total": val_total,
                        "sinal_entrada": sinal,
                        "qtd_parcelas": qtd_parc,
                        "valor_parcela": v_parc,
                        "vencimento_inicial": self.ent_vencimento.get().strip(),
                        "comprador_nome": self.ent_nome.get().strip(),
                        "comprador_cpf": self.ent_cpf.get().strip(),
                        "comprador_telefone": self.ent_tel.get().strip(),
                        "comprador_cep": self.ent_cep.get().strip(),
                        "comprador_logradouro": self.ent_rua.get().strip(),
                        "comprador_numero": self.ent_num.get().strip(),
                        "comprador_complemento": self.ent_comp.get().strip(),
                        "comprador_bairro": self.ent_bairro.get().strip(),
                        "comprador_cidade": self.ent_cidade.get().strip(),
                        "vendedor_usuario": self.user_data.get('usuario', 'operador'),
                        "corretor_id": corretor_id_final,
                        # Adicionais para Repor no PDF:
                        "metragem": metragem_str,
                        "quadra": quadras_str,
                        "data_venda": ahora.strftime("%d/%m/%Y"),
                        "data_extenso": ahora.strftime("%d de %B de %Y"),
                        'comprador_email': self.ent_email.get().strip(),
                        'metragem_unitaria': self.lotes_selecionados[0].get('metragem') or self.lotes_selecionados[0].get('dimensoes') or "10x25"
                    }
                    
                    import database
                    # 1. Salvar no Banco de Dados (PostgreSQL)
                    c_id = database.save_contrato(data_venda)
                    data_venda['id'] = c_id
                    
                    # Gerar PDF 
                    import pdf_gen
                    pdf_path = pdf_gen.gerar_contrato_pdf(data_venda)
                    
                    # Abrir PDF Pop-up
                    import os
                    os.startfile(pdf_path)
                except Exception as e:
                    import tkinter.messagebox as mb
                    mb.showerror("Erro Crítico ao Salvar", f"A venda falhou e NÃO FOI SALVA!\nMotivo: {str(e)}")
                    dialog.destroy()
                    return

                for lt in self.lotes_selecionados:
                    update_status_lote(lt['id'], "Vendido")
                
                # Auto-increment do contrato
                if lid and num_contrato and "/" in num_contrato:
                    try:
                        parts = num_contrato.split("/")
                        prox = f"{int(parts[0]) + 1}/{parts[1]}"
                        import database 
                        database.update_next_contrato(lid, prox)
                    except:
                        pass

                dialog.destroy()
                
                # Pop-up de Sucesso
                win = ctk.CTkToplevel(self)
                win.title("SUCESSO")
                win.geometry("500x250")
                win.transient(self)
                ctk.CTkLabel(win, text="🎉 Documento em PDF Gerado!", font=("Inter", 24, "bold"), text_color="#2ecc71").pack(pady=20)
                ctk.CTkLabel(win, text="O contrato acaba de ser aberto na sua tela!\nTodos os dados da venda estão salvos no DB.").pack(pady=10)
                ctk.CTkButton(win, text="FECHAR", command=win.destroy).pack(pady=10)
                
                # Recarrega a tela limpa
                self.show_vendas_page()

            b_f = ctk.CTkFrame(dialog, fg_color="transparent")
            b_f.pack(pady=20)
            ctk.CTkButton(b_f, text="CONFIRMAR", fg_color="#27ae60", hover_color="#2ecc71", command=confirma_sim).pack(side="left", padx=10)
            ctk.CTkButton(b_f, text="CANCELAR", fg_color="#e74c3c", hover_color="#c0392b", command=dialog.destroy).pack(side="left")

        ctk.CTkButton(bot_frame, text="✅ SALVAR E GERAR CONTRATO (PDF)", fg_color="#27ae60", hover_color="#2ecc71", font=("Inter", 16, "bold"), height=50, command=finalizar_venda).pack(side="right", padx=10)
        ctk.CTkButton(bot_frame, text="LIMPAR DADOS", fg_color="#7f8c8d", hover_color="#95a5a6", font=("Inter", 14), height=50, command=self.show_vendas_page).pack(side="right")

    def show_financeiro_page(self):
        self.clear_content()
        
        # ─── HEADER ───
        header = ctk.CTkFrame(self.content_area, fg_color="transparent")
        header.pack(fill="x", pady=(18, 6), padx=30)
        ctk.CTkLabel(header, text="💰 Painel Financeiro", font=("Inter", 26, "bold"), text_color="#ffffff").pack(side="left")
        
        # ─── TOOLBAR: filtros + busca na mesma faixa ───
        toolbar = ctk.CTkFrame(self.content_area, fg_color="#1a1a1a", corner_radius=10)
        toolbar.pack(fill="x", padx=30, pady=(0, 12))
        
        import database
        self.contratos_fin = database.fetch_contratos_financeiro()
        self.filtro_atual = "TODOS"
        
        def set_filtro(f):
            self.filtro_atual = f
            render_list(ent_search.get())
        
        # Filtro buttons lado esquerdo
        btn_todos     = ctk.CTkButton(toolbar, text="📋 TODOS",      width=90,  height=34, corner_radius=8, fg_color="#34495e", hover_color="#3d566e", font=("Inter", 12, "bold"), command=lambda: set_filtro("TODOS"))
        btn_atraso    = ctk.CTkButton(toolbar, text="⚠️ ATRASO",    width=95,  height=34, corner_radius=8, fg_color="#c0392b", hover_color="#e74c3c", font=("Inter", 12, "bold"), command=lambda: set_filtro("ATRASO"))
        btn_dia       = ctk.CTkButton(toolbar, text="✅ EM DIA",     width=90,  height=34, corner_radius=8, fg_color="#27ae60", hover_color="#2ecc71", font=("Inter", 12, "bold"), command=lambda: set_filtro("DIA"))
        btn_cancelado = ctk.CTkButton(toolbar, text="🚫 CANCELADOS", width=110, height=34, corner_radius=8, fg_color="#7f8c8d", hover_color="#95a5a6", font=("Inter", 12, "bold"), command=lambda: set_filtro("CANCELADOS"))
        
        btn_todos.pack(side="left", padx=(14, 6), pady=10)
        btn_atraso.pack(side="left", padx=6, pady=10)
        btn_dia.pack(side="left", padx=6, pady=10)
        btn_cancelado.pack(side="left", padx=6, pady=10)
        
        # Separador vertical
        ctk.CTkFrame(toolbar, fg_color="#333333", width=2, height=32).pack(side="left", padx=12, pady=10)
        
        # Busca lado direito da toolbar
        ctk.CTkLabel(toolbar, text="🔍", font=("Inter", 18), text_color="#aaaaaa").pack(side="left", padx=(0, 4))
        ent_search = ctk.CTkEntry(toolbar, width=220, height=34, placeholder_text="Buscar cliente...", fg_color="#111111", border_color="#444444", font=("Inter", 13))
        ent_search.pack(side="left", pady=10)
        
        # ─── LISTA ───
        list_frame = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        list_frame.pack(fill="both", expand=True, padx=30, pady=(0, 10))
        
        def render_list(busca=""):
            for w in list_frame.winfo_children(): w.destroy()
            
            ct_filtrados = []
            for c in self.contratos_fin:
                # Applica busca texto
                b_str = busca.lower()
                if b_str and (b_str not in str(c['comprador_nome']).lower() and b_str not in str(c['numero_contrato']).lower() and b_str not in str(c['comprador_cpf']).lower()):
                    continue
                    
                # Applica Filtro Lógico
                st_c = str(c.get('status_contrato', 'Ativo')).strip().capitalize()
                is_cancelado = (st_c == 'Cancelado')
                atrasadas = int(c.get('parcelas_atrasadas') or 0)
                
                if self.filtro_atual == "CANCELADOS":
                    if not is_cancelado: continue
                elif self.filtro_atual == "ATRASO":
                    if is_cancelado or atrasadas == 0: continue
                elif self.filtro_atual == "DIA":
                    if is_cancelado or atrasadas > 0: continue
                
                ct_filtrados.append(c)
            
            # Ordenação Alfabética por Nome do Cliente
            ct_filtrados.sort(key=lambda x: str(x.get('comprador_nome', '')).lower())
            
            if not ct_filtrados:
                ctk.CTkLabel(list_frame, text="Nenhum contrato encontrado.", text_color="#aaaaaa", font=("Inter", 14)).pack(pady=40)
                return
            
            for c in ct_filtrados:
                atrasadas = int(c.get('parcelas_atrasadas') or 0)
                pagas = int(c.get('parcelas_pagas') or 0)
                total_p = int(c.get('total_parcelas') or 0)
                val_atrasado = float(c.get('valor_atrasado') or 0.0)
                
                border_col = "#c0392b" if atrasadas > 0 else "#333333"
                card = ctk.CTkFrame(list_frame, fg_color="#1f1f1f", corner_radius=10, border_width=1, border_color=border_col)
                card.pack(fill="x", pady=6, padx=10)
                
                info_frame = ctk.CTkFrame(card, fg_color="transparent")
                info_frame.pack(side="left", fill="both", expand=True, padx=20, pady=15)
                
                top_f = ctk.CTkFrame(info_frame, fg_color="transparent")
                top_f.pack(fill="x")
                
                st_color = "#2ecc71" if c['status_contrato'] == 'Ativo' else "#e74c3c"
                ctk.CTkLabel(top_f, text=f"● {c['status_contrato'].upper()}", font=("Inter", 11, "bold"), text_color=st_color).pack(side="left")
                
                if pagas < 25 and c['status_contrato'] == 'Ativo':
                    fim_dt = c.get('fim_comissao')
                    data_str = fim_dt.strftime("%d/%m/%Y") if fim_dt else "??/??/????"
                    badge_c = ctk.CTkLabel(top_f, text=f"  |  💰 COMISSÃO ATÉ: {data_str}", font=("Inter", 10, "bold"), text_color="#f1c40f")
                    badge_c.pack(side="left")
                
                # Nome do Cliente Maior e Destaque
                ctk.CTkLabel(info_frame, text=f"👤 {c['comprador_nome'].upper()}", font=("Inter", 16, "bold"), text_color="#ecf0f1", anchor="w").pack(fill="x", pady=(2, 2))
                
                # Detalhes abaixo
                details = f"📄 Contrato: {c['numero_contrato']}   |   💳 CPF: {c['comprador_cpf']}   |   ✅ {pagas}/{total_p} Pagas"
                ctk.CTkLabel(info_frame, text=details, font=("Inter", 13), text_color="#95a5a6", anchor="w").pack(fill="x")
                
                if atrasadas > 0 and str(c.get('status_contrato', 'Ativo')).strip().lower() != 'cancelado':
                    v_brl = f"R$ {val_atrasado:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                    ctk.CTkLabel(info_frame, text=f"⚠️ {atrasadas} Parcela(s) em Atraso (Dívida: {v_brl})", font=("Inter", 12, "bold"), text_color="#e74c3c", anchor="w").pack(fill="x", pady=(5, 0))
                
                # Botoes Right
                btn_f = ctk.CTkFrame(card, fg_color="transparent")
                btn_f.pack(side="right", padx=20)
                
                # Botão editar telefone WhatsApp (sempre visível)
                telefone_zap_atual = c.get('telefone_whatsapp') or c.get('comprador_telefone', '')
                def editar_zap(cx=c):
                    import database
                    dialog = ctk.CTkToplevel(self)
                    dialog.title("Editar WhatsApp")
                    dialog.geometry("420x230")
                    dialog.configure(fg_color="#1a1a1a")
                    dialog.transient(self)
                    dialog.grab_set()
                    dialog.update_idletasks()
                    ww, wh = 420, 230
                    dx = (dialog.winfo_screenwidth()//2) - (ww//2)
                    dy = (dialog.winfo_screenheight()//2) - (wh//2)
                    dialog.geometry(f"{ww}x{wh}+{dx}+{dy}")
                    
                    ctk.CTkLabel(dialog, text="📱 Editar Número de WhatsApp", font=("Inter", 16, "bold"), text_color="#ecf0f1").pack(pady=(20,5))
                    ctk.CTkLabel(dialog, text="O número do contrato original NÃO será alterado.", font=("Inter", 11), text_color="#95a5a6").pack(pady=(0, 10))
                    
                    num_atual = cx.get('telefone_whatsapp') or cx.get('comprador_telefone', '')
                    entry = ctk.CTkEntry(dialog, width=300, placeholder_text="Ex: 86999990000", font=("Inter", 14))
                    entry.pack(pady=5)
                    entry.insert(0, str(num_atual))
                    
                    def salvar():
                        novo = entry.get().strip()
                        database.update_telefone_whatsapp(cx['id'], novo)
                        dialog.destroy()
                        # Refresh the panel
                        self.show_financeiro_page()
                        
                    ctk.CTkButton(dialog, text="💾 SALVAR NOVO NÚMERO", fg_color="#2980b9", hover_color="#3498db",
                                  font=("Inter", 13, "bold"), height=38, command=salvar).pack(pady=15)
                
                ctk.CTkButton(btn_f, text="✏️ ZAP", fg_color="#2c3e50", hover_color="#34495e",
                              font=("Inter", 11, "bold"), width=65, height=36, corner_radius=6,
                              command=editar_zap).pack(side="left", padx=(0,8))
                
                # Botão Cancelar/Motivo (Corrigido para evitar duplicação e falha de case)
                st_c = str(c.get('status_contrato', 'Ativo')).strip().capitalize()
                if st_c == 'Ativo':
                    ctk.CTkButton(btn_f, text="📄 CANCELAR", fg_color="#c0392b", hover_color="#e74c3c",
                                  font=("Inter", 11, "bold"), width=80, height=36, corner_radius=6,
                                  command=lambda cx=c: self.abrir_dialogo_cancelamento(cx)).pack(side="left", padx=5)
                else:
                    ctk.CTkButton(btn_f, text="🔍 MOTIVO", fg_color="#7f8c8d", hover_color="#95a5a6",
                                  font=("Inter", 11, "bold"), width=80, height=36, corner_radius=6,
                                  command=lambda cx=c: self.abrir_detalhes_cancelamento(cx)).pack(side="left", padx=5)
                
                if atrasadas > 0 and str(c.get('status_contrato', 'Ativo')).strip().lower() != 'cancelado':
                    def open_zap(cliente_obj=c):
                        import urllib.parse, webbrowser, re, datetime
                        import database
                        
                        # Fetch the exact delayed installments
                        todas_parc = database.fetch_parcelas(cliente_obj['id'])
                        hoje = datetime.date.today()
                        atr_list = [p for p in todas_parc if str(p['status']) == 'Pendente' and p['data_vencimento'] and p['data_vencimento'] < hoje]
                        
                        # Process Lotes and try to discover the Quadra
                        lotes_str = str(cliente_obj.get('lotes', ''))
                        l_arr = [x.strip() for x in lotes_str.replace(' e ', ',').split(',') if x.strip()]
                        quadras_str = "?"
                        
                        try:
                            conn = database.get_connection()
                            cur = conn.cursor()
                            cur.execute("SELECT q.numero FROM lotes lt JOIN quadras q ON q.id = lt.quadra_id WHERE lt.numero = ANY(%s) AND q.loteamento_id = %s AND lt.status IN ('Vendido', 'Indisponível') GROUP BY q.numero ORDER BY COUNT(lt.id) DESC LIMIT 1", (l_arr, cliente_obj['loteamento_id']))
                            q_row = cur.fetchone()
                            if q_row: quadras_str = str(q_row[0])
                            cur.close()
                            conn.close()
                        except:
                            pass
                            
                        # Build Lines
                        lines = []
                        tot_val = 0.0
                        for p in atr_list:
                            v = float(p.get('valor_parcela') or p.get('valor', 0.0))
                            tot_val += v
                            dv = p['data_vencimento'].strftime('%d/%m/%Y')
                            v_brl = f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                            num_p = p.get('numero_parcela') or p.get('numero', '?')
                            lines.append(f"▪️ *Parcela {num_p}* | Vencida em: {dv} | Valor: {v_brl}")
                            
                        v_tot_brl = f"R$ {tot_val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                        
                        # Build Text - prefer telefone_whatsapp if set by operator
                        tel = cliente_obj.get('telefone_whatsapp') or cliente_obj.get('comprador_telefone', '')
                        num = re.sub(r'\D', '', str(tel))
                        if not num.startswith('55'): num = '55' + num
                        
                        nome = cliente_obj['comprador_nome'].split(' ')[0].capitalize() if ' ' in cliente_obj['comprador_nome'] else cliente_obj['comprador_nome'].capitalize()
                        
                        # Fix formatting for values to inject in custom string
                        v_tot_num = f"{tot_val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                        
                        msg = f"🏛️ GRUPO BANDEIRANTES - Departamento Financeiro!\n━━━━━━━━━━━━━━━━━━━━━━━━\n"
                        msg += f"Olá, *{nome}!* Tudo bem?🤝\n\n"
                        msg += f"Identificamos em nosso sistema financeiro que existem pagamentos aguardando baixa.\n\n"
                        msg += f"Para mantermos o seu investimento seguro e ativo, geramos o resumo abaixo para você conferir:\n"
                        msg += f"━━━━━━━━━━━━━━━━━━━━━━━━\n"
                        msg += f"📄 DADOS DO CONTRATO🔹 \n"
                        msg += f"Empreendimento: *{str(cliente_obj.get('loteamento_nome', '')).upper()}*🔹 \n"
                        msg += f"Quadra: *{quadras_str}* | Lote(s): *{lotes_str}*🔹 \n"
                        msg += f"Contrato: *{cliente_obj['numero_contrato']}*\n"
                        msg += f"━━━━━━━━━━━━━━━━━━━━━━━━\n"
                        msg += f"⚠️ PARCELAS PENDENTES:▪️ \n"
                        
                        lines_custom = []
                        for p in atr_list:
                            v = float(p.get('valor_parcela') or p.get('valor', 0.0))
                            dv = p['data_vencimento'].strftime('%d/%m/%Y')
                            v_b = f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                            num_p = p.get('numero_parcela') or p.get('numero', '?')
                            lines_custom.append(f"Parcela *{num_p}* | Vencida em: *{dv}* | Valor: R$ *{v_b}*")
                            
                        msg += "\n".join(lines_custom) + "\n\n"
                        
                        msg += f"💰 VALOR TOTAL EM ABERTO: R$ *{v_tot_num}*\n"
                        msg += f"━━━━━━━━━━━━━━━━━━━━━━━━\n"
                        msg += f"Para a sua comodidade, deseja que eu envie a *Chave PIX Rápida* por aqui mesmo?😊\n\n"
                        msg += f"Fico no aguardo do seu retorno!📲"
                        
                        url = f"https://api.whatsapp.com/send?phone={num}&text={urllib.parse.quote(msg)}"
                        webbrowser.open(url)
                        
                    ctk.CTkButton(btn_f, text="📱 COBRAR WHATSAPP", fg_color="#27ae60", hover_color="#2ecc71", font=("Inter", 12, "bold"), 
                                  height=36, corner_radius=6, command=open_zap).pack(side="left", padx=10)
                
                btn_abrir = ctk.CTkButton(btn_f, text="ABRIR CARNÊ", fg_color="#e67e22", hover_color="#d35400", font=("Inter", 13, "bold"), 
                                          width=130, height=36, corner_radius=6,
                                          command=lambda cx=c: self.abrir_carne_financeiro(cx))
                btn_abrir.pack(side="left")
        
        self.exec_render_list = render_list
        ent_search.bind("<KeyRelease>", lambda e: render_list(ent_search.get()))
        render_list()


    def abrir_carne_financeiro(self, contrato):
        self.current_page = 'carne'
        self.active_contrato_id = contrato['id']
        self.active_contrato_obj = contrato
        self.clear_content()
        header = ctk.CTkFrame(self.content_area, fg_color="transparent")
        header.pack(fill="x", pady=20, padx=30)
        
        ctk.CTkButton(header, text="⬅ VOLTAR", fg_color="#333333", width=80, command=self.show_financeiro_page).pack(side="left", padx=(0, 20))
        ctk.CTkLabel(header, text=f"Carnê: {contrato['comprador_nome'].upper()} (Contrato {contrato['numero_contrato']})", font=("Inter", 24, "bold"), text_color="#ffffff").pack(side="left")
        
        import database
        parcelas = database.fetch_parcelas(contrato['id'])
        
        if not parcelas:
            ctk.CTkLabel(self.content_area, text="⚠️ Nenhuma parcela gerada para este contrato. O banco legacy não possui datas.", font=("Inter", 16), text_color="#f1c40f").pack(pady=40)
            return
            
        # Dash Area
        dash_f = ctk.CTkFrame(self.content_area, fg_color="#1a1a1a", corner_radius=10)
        dash_f.pack(fill="x", padx=30, pady=(0, 10))
        
        import datetime
        hoje = datetime.date.today()
        
        is_cancelado = str(contrato.get('status_contrato', 'Ativo')).strip().lower() == 'cancelado'
        
        tot_pago = sum(float(p.get('valor_parcela') or p.get('valor', 0)) for p in parcelas if p['status'] == 'Paga')
        
        if is_cancelado:
            tot_vencer = 0.0
            tot_atraso = 0.0
        else:
            tot_vencer = sum(float(p.get('valor_parcela') or p.get('valor', 0)) for p in parcelas if p['status'] == 'Pendente' and p['data_vencimento'] >= hoje)
            tot_atraso = sum(float(p.get('valor_parcela') or p.get('valor', 0)) for p in parcelas if p['status'] == 'Pendente' and p['data_vencimento'] < hoje)
        
        def fmt(v): return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        scroll = ctk.CTkScrollableFrame(self.content_area, fg_color="#121212", corner_radius=10)
        scroll.pack(fill="both", expand=True, padx=30, pady=(10, 20))
        self.scroll_carne = scroll
        
        def refresh_carne_view():
            # Soft refresh logic for Carne
            new_p = fetch_parcelas(self.active_contrato_id)
            # Simple check if anything changed (status or count)
            if not hasattr(self, 'last_p_hash'): self.last_p_hash = ""
            current_hash = "|".join([f"{x['id']}-{x['status']}-{x.get('metodo_pagamento','')}" for x in new_p])
            
            if current_hash != self.last_p_hash:
                self.last_p_hash = current_hash
                self.render_carne_rows(new_p)
                
        self.refresh_carne_view = refresh_carne_view
        refresh_carne_view()

    def render_carne_rows(self, parcelas):
        import datetime
        hoje = datetime.date.today()
        is_cancelado = str(self.active_contrato_obj.get('status_contrato', 'Ativo')).strip().lower() == 'cancelado'

        for w in self.scroll_carne.winfo_children(): w.destroy()
        
        for p in parcelas:
            row = ctk.CTkFrame(self.scroll_carne, fg_color="#1c1c1c", corner_radius=8)
            row.pack(fill="x", pady=4, padx=10)
            
            dv = p['data_vencimento']
            status = str(p['status'])
            metodo = p.get('metodo_pagamento') or ""
            
            if is_cancelado and status != 'Paga':
                status = 'Cancelada'
            elif status == 'Pendente' and dv and dv < hoje:
                status = 'Atrasada'
                
            color = "#f1c40f" # Pendente
            if status == 'Paga': color = "#2ecc71"
            elif status == 'Atrasada': color = "#e74c3c"
            elif status == 'Cancelada': color = "#7f8c8d"
            
            p_val = p.get('valor_parcela') or p.get('valor', 0.0)
            p_num = p.get('numero_parcela') or p.get('numero', '?')
            v_brl = f"{float(p_val):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            
            ctk.CTkLabel(row, text=f"Parc. {p_num}", font=("Inter", 14, "bold"), width=80).pack(side="left", padx=10, pady=10)
            ctk.CTkLabel(row, text=f"R$ {v_brl}", font=("Inter", 14), text_color="#ffffff" if status != 'Cancelada' else "#555555", width=120).pack(side="left", padx=10)
            ctk.CTkLabel(row, text=f"Venc: {dv.strftime('%d/%m/%Y') if dv else '--'}", font=("Inter", 13), text_color="#aaaaaa", width=120).pack(side="left", padx=10)
            
            # Status Badge
            badge_text = status.upper()
            if metodo == 'COMISSAO_CORRETOR_APP':
                badge_text = "COMISSÃO (APP)"
                color = "#9b59b6" # Roxo para destacar que é comissão retida

            badge = ctk.CTkFrame(row, fg_color=color, corner_radius=4, width=120, height=25)
            badge.pack_propagate(False)
            badge.pack(side="left", padx=20)
            ctk.CTkLabel(badge, text=badge_text, font=("Inter", 10, "bold"), text_color="#ffffff" if metodo else "#111111").pack(expand=True)
            
            if status == 'Paga':
                dp = p['data_pagamento']
                fp = p.get('forma_pagamento') or ( 'App/Comissão' if metodo else '--' )
                ctk.CTkLabel(row, text=f"Pago em: {dp.strftime('%d/%m/%Y') if dp else '--'} ({fp})", font=("Inter", 12), text_color="#2ecc71").pack(side="left", padx=10)
            elif status != 'Cancelada':
                def dar_baixa_scoped(pid=p['id']):
                    win_p = ctk.CTkToplevel(self)
                    win_p.title("Confirmar Pagamento")
                    win_p.geometry("400x350")
                    win_p.grab_set()
                    
                    ctk.CTkLabel(win_p, text="Confirmar Baixa de Pagamento", font=("Inter", 16, "bold")).pack(pady=20)
                    
                    ctk.CTkLabel(win_p, text="Forma de Pagamento:").pack()
                    cb_forma = ctk.CTkComboBox(win_p, values=["PIX", "Boleto", "Dinheiro", "Transferência", "Outros"], width=250)
                    cb_forma.pack(pady=10)
                    
                    ctk.CTkLabel(win_p, text="Banco do Recebimento (Se houver):").pack()
                    cb_banco = ctk.CTkComboBox(win_p, values=["BANCO INTER", "BANCO DO BRASIL", "SDX", "CAIXA", "BRADESCO", "OUTROS"], width=250)
                    cb_banco.pack(pady=10)
                    
                    def confirmar():
                        forma = cb_forma.get()
                        banco = cb_banco.get()
                        database.update_parcela_pagamento(pid, forma, banco)
                        win_p.destroy()
                        self.refresh_carne_view() # refresh soft
                        
                    ctk.CTkButton(win_p, text="✅ CONFIRMAR PAGAMENTO", fg_color="#27ae60", hover_color="#2ecc71", command=confirmar).pack(pady=20)

                ctk.CTkButton(row, text="💳 PAGAR", fg_color="#2980b9", hover_color="#3498db", width=100, font=("Inter", 12, "bold"), command=dar_baixa_scoped).pack(side="right", padx=10)

    def logout(self):
        self.confirm_win = ctk.CTkToplevel(self)
        self.confirm_win.title("Confirmar Saída")
        self.confirm_win.geometry("450x220")
        self.confirm_win.configure(fg_color="#1a1a1a")
        
        self.confirm_win.update_idletasks()
        width = 450
        height = 220
        x = (self.confirm_win.winfo_screenwidth() // 2) - (width // 2)
        y = (self.confirm_win.winfo_screenheight() // 2) - (height // 2)
        self.confirm_win.geometry(f'{width}x{height}+{x}+{y}')
        
        self.confirm_win.transient(self)
        self.confirm_win.grab_set()
        
        ctk.CTkLabel(self.confirm_win, text="🚪 Você está prestes a sair.", font=("Inter", 20, "bold"), text_color="#e0e0e0").pack(pady=(30, 10))
        ctk.CTkLabel(self.confirm_win, text="Tem certeza que deseja encerrar a sua sessão?", font=("Inter", 15), text_color="#aaaaaa").pack(pady=(0, 20))
        
        btn_frame = ctk.CTkFrame(self.confirm_win, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=10)
        
        btn_yes = ctk.CTkButton(btn_frame, text="✅ Sim, Encerrar", fg_color="#e74c3c", hover_color="#c0392b", height=45, font=("Inter", 14, "bold"), command=self.start_exit_animation)
        btn_yes.pack(side="left", expand=True, padx=10)
        
        btn_no = ctk.CTkButton(btn_frame, text="❌ Cancelar", fg_color="#34495e", hover_color="#2c3e50", height=45, font=("Inter", 14, "bold"), command=self.confirm_win.destroy)
        btn_no.pack(side="right", expand=True, padx=10)

    def abrir_dialogo_cancelamento(self, contrato):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Cancelamento de Contrato")
        dialog.geometry("500x550")
        dialog.configure(fg_color="#1a1a1a")
        dialog.transient(self)
        dialog.grab_set()
        
        ww, wh = 500, 550
        dx = (dialog.winfo_screenwidth()//2) - (ww//2)
        dy = (dialog.winfo_screenheight()//2) - (wh//2)
        dialog.geometry(f"{ww}x{wh}+{dx}+{dy}")
        
        ctk.CTkLabel(dialog, text="⚠️ CANCELAMENTO DE CONTRATO", font=("Inter", 18, "bold"), text_color="#e74c3c").pack(pady=20)
        ctk.CTkLabel(dialog, text=f"Cliente: {contrato.get('comprador_nome')}\nContrato: {contrato.get('numero_contrato')}", font=("Inter", 12)).pack(pady=5)
        
        ctk.CTkLabel(dialog, text="Motivo do Cancelamento:", font=("Inter", 12, "bold")).pack(pady=(20, 5), padx=40, anchor="w")
        cb_m = ctk.CTkComboBox(dialog, values=["Inadimplência (Falta de Pagamento)", "Pedido do Corretor", "Pedido do Cliente", "Desistência", "Outros"], width=420)
        cb_m.pack()
        
        ctk.CTkLabel(dialog, text="Canal/Meio da Solicitação:", font=("Inter", 12, "bold")).pack(pady=(15, 5), padx=40, anchor="w")
        cb_can = ctk.CTkComboBox(dialog, values=["WhatsApp", "E-mail", "Escritório (Presencial)", "Telefone", "Ofício Judicial"], width=420)
        cb_can.pack()
        
        ctk.CTkLabel(dialog, text="Observações adicionais:", font=("Inter", 12, "bold")).pack(pady=(15, 5), padx=40, anchor="w")
        txt_o = ctk.CTkTextbox(dialog, width=420, height=80)
        txt_o.pack()
        
        sw_jud = ctk.CTkSwitch(dialog, text="Ordem Judicial (Manter Lote Bloqueado)?", progress_color="#e67e22")
        sw_jud.pack(pady=20)
        
        def conf_c():
            from tkinter import messagebox
            import database
            motivo = f"{cb_m.get()} | {txt_o.get('1.0', 'end').strip()}"
            suc, msg = database.cancelar_contrato(contrato['id'], motivo, cb_can.get(), self.user_data['id'], sw_jud.get()==1)
            if suc:
                messagebox.showinfo("Sucesso", msg)
                dialog.destroy()
                if self.btn_vendas: self.show_financeiro_page()
            else:
                messagebox.showerror("Erro", msg)
                
        ctk.CTkButton(dialog, text="EFETUAR CANCELAMENTO", fg_color="#c0392b", hover_color="#e74c3c", height=45, command=conf_c).pack(pady=10)

    def abrir_detalhes_cancelamento(self, contrato):
        import database
        import psycopg2.extras as extras
        try:
            conn = database.get_connection()
            cur = conn.cursor(cursor_factory=extras.RealDictCursor)
            cur.execute("SELECT c.*, u.nome as op_nome FROM contratos c LEFT JOIN usuarios_sistema u ON u.id = c.operador_cancelamento_id WHERE c.id = %s", (contrato['id'],))
            det = cur.fetchone()
            cur.close()
            conn.close()
            if not det: return
            
            d = ctk.CTkToplevel(self)
            d.title("Audit de Cancelamento")
            d.geometry("480x420")
            d.configure(fg_color="#1a1a1a")
            d.transient(self); d.grab_set()
            
            ctk.CTkLabel(d, text="HISTÓRICO DE CANCELAMENTO", font=("Inter", 16, "bold"), text_color="#aaaaaa").pack(pady=20)
            f = ctk.CTkFrame(d, fg_color="#121212", corner_radius=10)
            f.pack(fill="both", expand=True, padx=30, pady=(0, 20))
            
            lines = [
                ("DATA:", det['data_cancelamento'].strftime("%d/%m/%Y %H:%M") if det['data_cancelamento'] else "-"),
                ("MOTIVO:", det['motivo_cancelamento'] or "-"),
                ("CANAL:", det['metodo_cancelamento'] or "-"),
                ("OPERADOR:", det['op_nome'] or "-"),
                ("JUDICIAL:", "SIM" if det['ordem_judicial'] else "NÃO")
            ]
            for lab, val in lines:
                r = ctk.CTkFrame(f, fg_color="transparent"); r.pack(fill="x", padx=15, pady=5)
                ctk.CTkLabel(r, text=lab, font=("Inter", 11, "bold"), text_color="#777", width=120, anchor="w").pack(side="left")
                ctk.CTkLabel(r, text=val, font=("Inter", 12), text_color="#ecf0f1", wraplength=250, justify="left").pack(side="left")
        except: pass

    def start_exit_animation(self):
        self.confirm_win.destroy()
        
        for widget in self.winfo_children():
            widget.destroy()
            
        self.curr_frame = ctk.CTkFrame(self, fg_color="#0d0d0d")
        self.curr_frame.pack(expand=True, fill="both")
        
        self.center_frame = ctk.CTkFrame(self.curr_frame, fg_color="transparent")
        self.center_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        try:
            logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "admin_system", "logo.png")
            logo_img = Image.open(logo_path)
            self.logo_ctk = ctk.CTkImage(light_image=logo_img, dark_image=logo_img, size=(110, 160))
            self.logo_label = ctk.CTkLabel(self.center_frame, image=self.logo_ctk, text="")
            self.logo_label.pack(pady=20)
        except:
            pass
            
        self.anim_label = ctk.CTkLabel(self.center_frame, text="Aguarde, encerrando sessão operacional...", font=("Inter", 24, "bold"), text_color="#aaaaaa")
        self.anim_label.pack(pady=10)

        self.exit_progress = ctk.CTkProgressBar(self.center_frame, orientation="horizontal", width=400, height=10, progress_color="#3498db", fg_color="#333333")
        self.exit_progress.pack(pady=30)
        self.exit_progress.set(0)
        
        def step1(v):
            if v <= 1:
                self.exit_progress.set(v)
                self.after(20, lambda: step1(v + 0.03))
            else:
                self.anim_label.configure(text="Sessão finalizada.", text_color="#2ecc71")
                self.after(500, fade_out)
                
        def fade_out():
            self.anim_label.configure(text="Obrigado pelo seu excelente trabalho!", text_color="#ffffff", font=("Inter", 32, "bold"))
            self.exit_progress.destroy()
            if hasattr(self, 'logo_label'):
                self.logo_label.destroy()
            self.after(2000, final_close)
            
        def final_close():
            self.destroy()
            
        self.after(300, lambda: step1(0))

if __name__ == "__main__":
    app = OperacionalSystem()
    app.mainloop()
