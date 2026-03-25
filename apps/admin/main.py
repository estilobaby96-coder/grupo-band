import customtkinter as ctk
from PIL import Image, ImageTk
import os
import time
import datetime
from database import *
from report_generator import generate_full_inventory_pdf

# Configuração de Aparência
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class AdminSystem(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Grupo Bandeirantes - Administração")
        self.geometry("1100x750")
        
        # Centralizar Janela
        width = 1100
        height = 750
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
        
        # Opcional: Impedir que a janela seja aberta com tamanho muito pequeno e deformado
        self.minsize(900, 600)

        self.curr_frame = None
        self.show_login()

    def clear_frame(self, frame=None):
        target = frame if frame else self.curr_frame
        if target:
            for widget in target.winfo_children():
                widget.destroy()
            target.destroy()

    def login(self):
        u = self.username_entry.get()
        s = self.password_entry.get()
        
        # Mocking login_usuario for now, as it's not defined in the provided context
        # In a real scenario, you would call a function like login_usuario(u, s)
        # and it would return user data if successful, or None if not.
        user_data = {"username": u} if u == "admin" and s == "admin" else None

        if user_data:
            # Lógica de MFA (Autenticação de Dois Fatores)
            # Em produção, aqui enviamos um código via WhatsApp/SMS
            self.show_mfa_dialog(user_data)
        else:
            if not hasattr(self, 'lbl_error') or not self.lbl_error.winfo_exists():
                self.lbl_error = ctk.CTkLabel(self.curr_frame, text="Usuário ou senha inválidos!", text_color="red")
                self.lbl_error.pack()
            else:
                self.lbl_error.configure(text="Usuário ou senha inválidos!")

    def show_mfa_dialog(self, user):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Verificação de Segurança (MFA)")
        dialog.geometry("400x250")
        dialog.grab_set()
        
        ctk.CTkLabel(dialog, text="SEGURANÇA ATIVADA", font=("Inter", 16, "bold"), text_color="#e67e22").pack(pady=20)
        ctk.CTkLabel(dialog, text=f"Insira o código enviado para seu WhatsApp/E-mail:", font=("Inter", 12)).pack(pady=5)
        
        e_code = ctk.CTkEntry(dialog, width=200, placeholder_text="Código de 6 dígitos", justify="center")
        e_code.pack(pady=10)
        
        def verify():
            # Mock de verificação: em um sistema real, validamos contra o Redis/DB
            code = e_code.get()
            if code == "123456" or len(code) == 6: # Simulação de sucesso
                dialog.destroy()
                # Assuming MainApp is the dashboard or the next step after successful login
                # For this context, we'll call start_animation
                self.start_animation()
            else:
                if not hasattr(dialog, 'lbl_mfa_error') or not dialog.lbl_mfa_error.winfo_exists():
                    dialog.lbl_mfa_error = ctk.CTkLabel(dialog, text="Código Inválido!", text_color="#e74c3c")
                    dialog.lbl_mfa_error.pack()
                else:
                    dialog.lbl_mfa_error.configure(text="Código Inválido!")

        ctk.CTkButton(dialog, text="Verificar e Acessar", command=verify, fg_color="#2ecc71").pack(pady=15)

    def show_login(self):
        self.clear_frame()
        self.curr_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.curr_frame.pack(expand=True)

        # Logo
        try:
            logo_path = os.path.join(os.path.dirname(__file__), "logo.png")
            if os.path.exists(logo_path):
                logo_img = Image.open(logo_path)
                logo_ctk = ctk.CTkImage(light_image=logo_img, dark_image=logo_img, size=(220, 320))
                logo_label = ctk.CTkLabel(self.curr_frame, image=logo_ctk, text="")
                logo_label.pack(pady=10)
        except Exception:
            pass

        ctk.CTkLabel(self.curr_frame, text="GRUPO BANDEIRANTES", font=("Inter", 24, "bold")).pack(pady=20)

        # Campos de Login
        self.username_entry = ctk.CTkEntry(self.curr_frame, placeholder_text="Usuário", width=320, height=45, border_width=1)
        self.username_entry.pack(pady=10)
        self.username_entry.insert(0, "admin")

        self.password_entry = ctk.CTkEntry(self.curr_frame, placeholder_text="Senha", show="*", width=320, height=45, border_width=1)
        self.password_entry.pack(pady=10)
        self.password_entry.insert(0, "admin")

        self.login_button = ctk.CTkButton(self.curr_frame, text="LOGAR NO SISTEMA", command=self.handle_login, 
                                        width=320, height=50, corner_radius=10, font=("Inter", 15, "bold"))
        self.login_button.pack(pady=30)

    def handle_login(self):
        user = self.username_entry.get()
        pw = self.password_entry.get()
        
        if user == "admin" and pw == "admin":
            self.start_animation()
        else:
            ctk.CTkLabel(self.curr_frame, text="Usuário ou Senha incorretos!", text_color="red").pack()

    def start_animation(self):
        self.clear_frame()
        self.curr_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.curr_frame.pack(expand=True)

        self.anim_label = ctk.CTkLabel(self.curr_frame, text="Iniciando Sessão...", font=("Inter", 24, "bold"))
        self.anim_label.pack(pady=20)
        
        progress = ctk.CTkProgressBar(self.curr_frame, orientation="horizontal", width=450, height=15, indeterminate_speed=1)
        progress.pack(pady=20)
        progress.set(0)
        
        def step(v):
            if v <= 1:
                progress.set(v)
                self.after(40, lambda: step(v + 0.04))
            else:
                self.show_dashboard()
        
        step(0)

    def show_dashboard(self):
        self.clear_frame()
        
        # Maximiza a tela ao entrar
        self.after(50, lambda: self.state('zoomed'))
        
        # --- FOOTER ---
        self.footer = ctk.CTkFrame(self, height=35, fg_color="#0a0a0a", corner_radius=0)
        self.footer.pack(side="bottom", fill="x")
        
        lbl_version = ctk.CTkLabel(self.footer, text="Sistema de Administração - v1.0", font=("Inter", 11), text_color="#aaaaaa")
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
        
        # Sidebar/Menu Lateral
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0, fg_color="#1a1a1a")
        self.sidebar.pack(side="left", fill="y")
        
        try:
            logo_img = Image.open(os.path.join(os.path.dirname(__file__), "logo.png"))
            logo_ctk = ctk.CTkImage(light_image=logo_img, dark_image=logo_img, size=(80, 110))
            ctk.CTkLabel(self.sidebar, image=logo_ctk, text="").pack(pady=20)
        except:
            ctk.CTkLabel(self.sidebar, text=" GRUPO BAND ", font=("Inter", 18, "bold")).pack(pady=20)

        self.btn_loteamentos = ctk.CTkButton(self.sidebar, text="🏠 LOTEAMENTOS", fg_color="transparent", 
                                            text_color=("gray90"), hover_color="#333333", anchor="w", 
                                            height=50, font=("Inter", 14), command=self.show_loteamentos_page)
        self.btn_loteamentos.pack(fill="x", padx=20, pady=5)
        
        self.btn_disponibilidade = ctk.CTkButton(self.sidebar, text="🗺️ DISPONIBILIDADE", fg_color="transparent", 
                                            text_color=("gray90"), hover_color="#333333", anchor="w", 
                                            height=50, font=("Inter", 14), command=self.show_disponibilidade_page)
        self.btn_disponibilidade.pack(fill="x", padx=20, pady=5)
        
        self.btn_cadastro = ctk.CTkButton(self.sidebar, text="👥 CADASTRO", fg_color="transparent", 
                                            text_color=("gray90"), hover_color="#333333", anchor="w", 
                                            height=50, font=("Inter", 14), command=self.show_cadastro_page)
        self.btn_cadastro.pack(fill="x", padx=20, pady=5)

        self.btn_comissoes = ctk.CTkButton(self.sidebar, text="🤝 COMISSÕES (FUNCIONÁRIOS)", fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("#34495e"), anchor="w", height=45, font=("Inter", 14), command=self.show_comissoes_page)
        self.btn_comissoes.pack(fill="x", padx=15, pady=2)
        
        self.btn_comissao_corr = ctk.CTkButton(self.sidebar, text="💰 COMISSÃO CORRETORES", fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("#34495e"), anchor="w", height=45, font=("Inter", 14), command=self.show_comissao_corretagem_page)
        self.btn_comissao_corr.pack(fill="x", padx=15, pady=2)
        
        self.btn_relatorio = ctk.CTkButton(self.sidebar, text="📊 GERAR RELATÓRIO PDF", fg_color="transparent", 
                                            text_color=("gray90"), hover_color="#333333", anchor="w", 
                                            height=50, font=("Inter", 14), command=self.generate_pdf_report_action)
        self.btn_relatorio.pack(fill="x", padx=20, pady=5)
        
        self.btn_sair = ctk.CTkButton(self.sidebar, text="🚪 SAIR", fg_color="transparent", 
                                            text_color="#e74c3c", hover_color="#333333", anchor="w", 
                                            height=50, font=("Inter", 14, "bold"), command=self.confirm_exit)
        self.btn_sair.pack(side="bottom", fill="x", padx=20, pady=20)
        
        # Área de Conteúdo
        self.content_area = ctk.CTkFrame(self, corner_radius=20, fg_color="#0d0d0d")
        self.content_area.pack(side="right", expand=True, fill="both", padx=20, pady=20)
        
        self.show_loteamentos_page()

    def generate_pdf_report_action(self):
        try:
            filepath = generate_full_inventory_pdf()
            
            # Show success message
            fb = ctk.CTkToplevel(self)
            fb.title("Relatório Gerado")
            fb.geometry("450x220")
            fb.configure(fg_color="#1a1a1a")
            
            fb.update_idletasks()
            fx = (fb.winfo_screenwidth() // 2) - (450 // 2)
            fy = (fb.winfo_screenheight() // 2) - (220 // 2)
            fb.geometry(f'450x220+{fx}+{fy}')
            
            fb.transient(self)
            fb.grab_set()
            
            ctk.CTkLabel(fb, text="✅ Relatório PDF Gerado com Sucesso!", font=("Inter", 18, "bold"), text_color="#2ecc71").pack(pady=(30, 10))
            ctk.CTkLabel(fb, text=f"O arquivo foi salvo em sua área de trabalho:\n{os.path.basename(filepath)}", font=("Inter", 13), text_color="#aaaaaa", justify="center").pack(pady=10)
            
            def open_pdf():
                os.startfile(filepath)
                fb.destroy()
                
            ctk.CTkButton(fb, text="ABRIR PDF AGORA", width=200, height=40, font=("Inter", 13, "bold"), command=open_pdf).pack(pady=10)
            ctk.CTkButton(fb, text="Fechar", width=100, fg_color="transparent", border_width=1, command=fb.destroy).pack(pady=5)
            
        except Exception as e:
            # Show error message
            err = ctk.CTkToplevel(self)
            err.title("Erro")
            err.geometry("400x200")
            ctk.CTkLabel(err, text="Erro ao gerar relatório", font=("Inter", 16, "bold"), text_color="red").pack(pady=20)
            ctk.CTkLabel(err, text=str(e), wraplength=350).pack(pady=10)
            ctk.CTkButton(err, text="OK", command=err.destroy).pack(pady=10)

    def show_loteamentos_page(self):
        self.clear_content()
            
        header_f = ctk.CTkFrame(self.content_area, fg_color="transparent")
        header_f.pack(fill="x", pady=20, padx=30)
        
        ctk.CTkLabel(header_f, text="Gestão de Loteamentos", font=("Inter", 30, "bold")).pack(side="left")
        
        btn_add = ctk.CTkButton(header_f, text="+ NOVO LOTEAMENTO", command=self.add_loteamento_dialog, 
                               width=200, height=45, fg_color="#2ecc71", hover_color="#27ae60", font=("Inter", 13, "bold"))
        btn_add.pack(side="right")
        
        self.scroll_frame = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.scroll_frame.pack(expand=True, fill="both", padx=30, pady=10)
        
        self.refresh_loteamentos()

    def clear_content(self):
        for widget in self.content_area.winfo_children():
            widget.destroy()

    def refresh_loteamentos(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
            
        loteamentos = fetch_loteamentos()
        for lot in loteamentos:
            f = ctk.CTkFrame(self.scroll_frame, fg_color="#1a1a1a", corner_radius=15, border_width=1, border_color="#333")
            f.pack(fill="x", pady=10, padx=10)
            
            # HEADER DO CARD
            h_frame = ctk.CTkFrame(f, fg_color="transparent")
            h_frame.pack(fill="x", padx=20, pady=(15, 5))
            
            ctk.CTkLabel(h_frame, text=lot['nome'], font=("Inter", 20, "bold"), text_color="#e0e0e0").pack(side="left")
            
            # BOTÕES NO HEADER
            btn_view = ctk.CTkButton(h_frame, text="GERENCIAR QUADRAS E LOTES", width=180, height=35, 
                                   font=("Inter", 12, "bold"), fg_color="#2980b9", hover_color="#3498db",
                                   command=lambda l=lot: self.view_quadras(l))
            btn_view.pack(side="right", padx=5)

            btn_del = ctk.CTkButton(h_frame, text="🗑 Excluir", width=80, height=35, fg_color="#c0392b", hover_color="#e74c3c", 
                                  command=lambda l=lot: self.delete_loteamento_confirm(l))
            btn_del.pack(side="right", padx=5)

            btn_edit = ctk.CTkButton(h_frame, text="✏️ Editar Nome", width=100, height=35, fg_color="#d35400", hover_color="#e67e22", 
                                   command=lambda l=lot: self.edit_loteamento_dialog(l))
            btn_edit.pack(side="right", padx=5)
            
            btn_massa = ctk.CTkButton(h_frame, text="📈 Reajuste em Massa", width=140, height=35, fg_color="#8e44ad", hover_color="#9b59b6",
                                    command=lambda l=lot: self.dialog_reajuste_massa(l))
            btn_massa.pack(side="right", padx=5)

            # ESTATÍSTICAS DO CARD (Foco em Imobiliária)
            stats_frame = ctk.CTkFrame(f, fg_color="transparent")
            stats_frame.pack(fill="x", padx=20, pady=(5, 15))

            lbl_quadras = ctk.CTkLabel(stats_frame, text=f"📍 {lot.get('total_quadras', 0)} Quadras", font=("Inter", 14), text_color="#aaaaaa")
            lbl_quadras.pack(side="left", padx=(0, 20))

            lbl_lotes = ctk.CTkLabel(stats_frame, text=f"🏷 {lot.get('total_lotes', 0)} Lotes Comercializáveis", font=("Inter", 14), text_color="#aaaaaa")
            lbl_lotes.pack(side="left", padx=20)

            area = lot.get('area_total_m2', 0)
            lbl_area = ctk.CTkLabel(stats_frame, text=f"📏 Área Comercial Total: {area:,.2f} m²".replace(",", "X").replace(".", ",").replace("X", "."), font=("Inter", 14, "bold"), text_color="#2ecc71")
            lbl_area.pack(side="left", padx=20)

    def add_loteamento_dialog(self):
        d = ctk.CTkInputDialog(text="Digite o nome do novo loteamento:", title="Adicionar Loteamento")
        nome = d.get_input()
        if nome:
            add_loteamento(nome)
            self.refresh_loteamentos()

    def dialog_reajuste_massa(self, lot):
        win = ctk.CTkToplevel(self)
        win.title(f"Reajuste em Massa - {lot['nome']}")
        win.geometry("500x350")
        win.configure(fg_color="#1a1a1a")
        
        win.update_idletasks()
        width = 500
        height = 350
        x = (win.winfo_screenwidth() // 2) - (width // 2)
        y = (win.winfo_screenheight() // 2) - (height // 2)
        win.geometry(f'{width}x{height}+{x}+{y}')
        win.transient(self)
        win.grab_set()
        
        ctk.CTkLabel(win, text=f"Loteamento: {lot['nome']}", font=("Inter", 18, "bold"), text_color="#e0e0e0").pack(pady=(20, 10))
        ctk.CTkLabel(win, text="Selecione quais lotes deseja aplicar o reajuste percentual:", font=("Inter", 14), text_color="#aaaaaa").pack()
        
        input_frame = ctk.CTkFrame(win, fg_color="transparent")
        input_frame.pack(fill="x", padx=30, pady=20)
        
        ctk.CTkLabel(input_frame, text="Aplicar em:", font=("Inter", 14)).grid(row=0, column=0, pady=10, sticky="e")
        filtro_var = ctk.StringVar(value="Todos")
        opcoes = ctk.CTkOptionMenu(input_frame, values=["Todos", "Frente a Pista", "Demais Lotes"], variable=filtro_var, width=180)
        opcoes.grid(row=0, column=1, padx=15, pady=10, sticky="w")
        
        ctk.CTkLabel(input_frame, text="Ajuste (%):", font=("Inter", 14)).grid(row=1, column=0, pady=10, sticky="e")
        in_pct = ctk.CTkEntry(input_frame, width=180, placeholder_text="Ex: 5 ou -10")
        in_pct.grid(row=1, column=1, padx=15, pady=10, sticky="w")
        
        def save():
            v_pct = in_pct.get().replace(",", ".")
            if v_pct.strip() == "":
                return
            try:
                pct = float(v_pct)
                filtro = filtro_var.get()
                afetados = update_precos_massa_loteamento(lot['id'], pct, filtro)
                
                win.destroy()
                
                # Feedback
                fb = ctk.CTkToplevel(self)
                fb.title("Sucesso")
                fb.geometry("350x150")
                fb.configure(fg_color="#1a1a1a")
                
                fb.update_idletasks()
                fx = (fb.winfo_screenwidth() // 2) - (350 // 2)
                fy = (fb.winfo_screenheight() // 2) - (150 // 2)
                fb.geometry(f'350x150+{fx}+{fy}')
                
                fb.transient(self)
                fb.grab_set()
                ctk.CTkLabel(fb, text="✅ Ajuste em Massa Aplicado!", font=("Inter", 16, "bold"), text_color="#2ecc71").pack(pady=(30, 10))
                ctk.CTkLabel(fb, text=f"{afetados} lotes foram atualizados.", font=("Inter", 14)).pack()
                ctk.CTkButton(fb, text="OK", width=100, command=fb.destroy).pack(pady=15)
                
                self.refresh_loteamentos()
            except ValueError:
                pass # ignore if not a number
                
        btn_frame = ctk.CTkFrame(win, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkButton(btn_frame, text="✅ Aplicar a Todos Selecionados", fg_color="#2ecc71", hover_color="#27ae60", height=40, font=("Inter", 13, "bold"), command=save).pack(side="left", expand=True, padx=5)
        ctk.CTkButton(btn_frame, text="❌ Cancelar", fg_color="#e74c3c", hover_color="#c0392b", height=40, font=("Inter", 13, "bold"), command=win.destroy).pack(side="right", expand=True, padx=5)


    def edit_loteamento_dialog(self, lot):
        d = ctk.CTkInputDialog(text=f"Novo nome para {lot['nome']}:", title="Editar Loteamento")
        novo = d.get_input()
        if novo:
            update_loteamento(lot['id'], novo)
            self.refresh_loteamentos()

    def delete_loteamento_confirm(self, lot):
        delete_loteamento(lot['id'])
        self.refresh_loteamentos()

    def view_quadras(self, lot):
        self.clear_content()
        header = ctk.CTkFrame(self.content_area, fg_color="transparent")
        header.pack(fill="x", pady=20, padx=30)
        
        ctk.CTkButton(header, text="← Voltar", width=100, command=self.show_loteamentos_page).pack(side="left")
        ctk.CTkLabel(header, text=f"Quadras: {lot['nome']}", font=("Inter", 24, "bold")).pack(side="left", padx=30)
        
        btn_add = ctk.CTkButton(header, text="+ NOVA QUADRA", fg_color="#2ecc71", 
                               command=lambda: self.add_quadra_dialog(lot))
        btn_add.pack(side="right")
        
        sf = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        sf.pack(expand=True, fill="both", padx=30)
        
        for q in fetch_quadras(lot['id']):
            f = ctk.CTkFrame(sf, fg_color="#1e1e1e", height=60, corner_radius=10)
            f.pack(fill="x", pady=5)
            f.pack_propagate(False)
            ctk.CTkLabel(f, text=f"QUADRA {q['numero']}", font=("Inter", 15)).pack(side="left", padx=20)
            
            ctk.CTkButton(f, text="🗑", width=40, fg_color="#e74c3c", command=lambda q_id=q['id']: self.del_q(q_id, lot)).pack(side="right", padx=5)
            ctk.CTkButton(f, text="✏️", width=40, fg_color="#f1c40f", command=lambda q_itm=q: self.edit_q(q_itm, lot)).pack(side="right", padx=5)
            ctk.CTkButton(f, text="VER LOTES", width=120, command=lambda q_itm=q: self.view_lotes(q_itm, lot)).pack(side="right", padx=10)

    def add_quadra_dialog(self, lot):
        num = ctk.CTkInputDialog(text="Número da Quadra:", title="Adicionar Quadra").get_input()
        if num:
            add_quadra(lot['id'], num)
            self.view_quadras(lot)
            
    def del_q(self, q_id, lot):
        delete_quadra(q_id)
        self.view_quadras(lot)

    def edit_q(self, q, lot):
        num = ctk.CTkInputDialog(text=f"Novo número para Quadra {q['numero']}:", title="Editar Quadra").get_input()
        if num:
            update_quadra(q['id'], num)
            self.view_quadras(lot)

    def view_lotes(self, q, lot):
        self.clear_content()
        header = ctk.CTkFrame(self.content_area, fg_color="transparent")
        header.pack(fill="x", pady=20, padx=30)
        ctk.CTkButton(header, text="← Voltar para Quadras", command=lambda: self.view_quadras(lot)).pack(side="left")
        ctk.CTkLabel(header, text=f"{lot['nome']} - Quadra {q['numero']}", font=("Inter", 22, "bold")).pack(side="left", padx=20)
        
        btn_add = ctk.CTkButton(header, text="+ NOVO LOTE", fg_color="#2ecc71", command=lambda: self.add_lote_dialog(q, lot))
        btn_add.pack(side="right")

        sf = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        sf.pack(expand=True, fill="both", padx=30)
        
        lotes = fetch_lotes(q['id'])
        for l in lotes:
            f = ctk.CTkFrame(sf, fg_color="#1e1e1e", corner_radius=10)
            f.pack(fill="x", pady=5)
            
            tf = ctk.CTkFrame(f, fg_color="transparent")
            tf.pack(side="left", fill="both", expand=True, padx=20, pady=10)
            
            p_m2 = float(l.get('preco_m2') or 0.0)
            area = float(l.get('area_m2') or 0.0)
            p_total = p_m2 * area
            
            title_txt = f"LOTE {l['numero']} ({area:.2f} m²)".replace(".", ",")
            if l.get('frente_pista'):
                title_txt += " 🛣️ (Frente a Pista)"
                
            price_txt = f"Preço m²: R$ {p_m2:,.2f}  |  Valor Total: R$ {p_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            
            ctk.CTkLabel(tf, text=title_txt, font=("Inter", 16, "bold")).pack(anchor="w")
            ctk.CTkLabel(tf, text=price_txt, font=("Inter", 14), text_color="#2ecc71").pack(anchor="w", pady=(5, 0))
            
            bf = ctk.CTkFrame(f, fg_color="transparent")
            bf.pack(side="right", padx=10, pady=10)

            ctk.CTkButton(bf, text="🗑 Excluir", width=80, fg_color="#c0392b", hover_color="#e74c3c", command=lambda l_id=l['id']: self.del_l(l_id, q, lot)).pack(side="right", padx=5)
            ctk.CTkButton(bf, text="✏️ Editar", width=70, fg_color="#f1c40f", text_color="#000", hover_color="#f39c12", command=lambda l_itm=l: self.edit_l(l_itm, q, lot)).pack(side="right", padx=5)
            ctk.CTkButton(bf, text="💲 Ajustar Preço", width=120, fg_color="#3498db", hover_color="#2980b9", font=("Inter", 12, "bold"), command=lambda l_itm=l: self.dialog_ajuste_preco(l_itm, q, lot)).pack(side="right", padx=5)
            ctk.CTkButton(bf, text="📜 Histórico", width=90, fg_color="#9b59b6", hover_color="#8e44ad", font=("Inter", 12, "bold"), command=lambda l_itm=l: self.view_historico_precos(l_itm, q, lot)).pack(side="right", padx=5)

    def dialog_ajuste_preco(self, l, q, lot):
        win = ctk.CTkToplevel(self)
        win.title(f"Ajuste de Preço - Lote {l['numero']}")
        win.geometry("450x330")
        win.configure(fg_color="#1a1a1a")
        
        win.update_idletasks()
        width = 450
        height = 330
        x = (win.winfo_screenwidth() // 2) - (width // 2)
        y = (win.winfo_screenheight() // 2) - (height // 2)
        win.geometry(f'{width}x{height}+{x}+{y}')
        win.transient(self)
        win.grab_set()
        
        ctk.CTkLabel(win, text=f"Lote {l['numero']} na Quadra {q['numero']}", font=("Inter", 18, "bold"), text_color="#e0e0e0").pack(pady=(20, 10))
        
        p_m2 = float(l.get('preco_m2') or 0.0)
        ctk.CTkLabel(win, text=f"Preço atual do m²: R$ {p_m2:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), font=("Inter", 14), text_color="#aaaaaa").pack()
        
        input_frame = ctk.CTkFrame(win, fg_color="transparent")
        input_frame.pack(fill="x", padx=30, pady=20)
        
        # Opcão para preço fixo
        ctk.CTkLabel(input_frame, text="Novo Preço/m² (R$):", font=("Inter", 13)).grid(row=0, column=0, pady=10, sticky="e")
        in_val = ctk.CTkEntry(input_frame, width=150, placeholder_text="Apenas o valor")
        in_val.grid(row=0, column=1, padx=10, pady=10)
        
        # Ou ajusto por porcentagem
        ctk.CTkLabel(input_frame, text="Ou Ajuste de (%):", font=("Inter", 13)).grid(row=1, column=0, pady=10, sticky="e")
        in_pct = ctk.CTkEntry(input_frame, width=150, placeholder_text="Ex: 5 ou -10")
        in_pct.grid(row=1, column=1, padx=10, pady=10)
        
        def save():
            v_val = in_val.get().replace(",", ".")
            v_pct = in_pct.get().replace(",", ".")
            
            if v_val.strip() == "" and v_pct.strip() == "":
                return
            
            try:
                pct = 0.0
                novo_val = p_m2
                
                if v_val.strip() != "":
                    novo_val = float(v_val)
                    if p_m2 > 0:
                        pct = ((novo_val / p_m2) - 1) * 100
                    else:
                        pct = 0.0
                elif v_pct.strip() != "":
                    pct = float(v_pct)
                    novo_val = p_m2 * (1 + pct / 100)
                    
                update_preco_lote(l['id'], novo_val, pct)
                win.destroy()
                self.view_lotes(q, lot)
            except ValueError:
                pass # Invalid input ignore
            
        btn_frame = ctk.CTkFrame(win, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkButton(btn_frame, text="✅ Salvar", fg_color="#2ecc71", hover_color="#27ae60", command=save).pack(side="left", expand=True, padx=5)
        ctk.CTkButton(btn_frame, text="❌ Cancelar", fg_color="#e74c3c", hover_color="#c0392b", command=win.destroy).pack(side="right", expand=True, padx=5)

    def view_historico_precos(self, l, q, lot):
        win = ctk.CTkToplevel(self)
        win.title(f"Histórico de Preços - Lote {l['numero']}")
        win.geometry("550x450")
        win.configure(fg_color="#1a1a1a")
        
        win.update_idletasks()
        width = 550
        height = 450
        x = (win.winfo_screenwidth() // 2) - (width // 2)
        y = (win.winfo_screenheight() // 2) - (height // 2)
        win.geometry(f'{width}x{height}+{x}+{y}')
        win.transient(self)
        win.grab_set()

        ctk.CTkLabel(win, text=f"Histórico de Preços: Lote {l['numero']}", font=("Inter", 20, "bold"), text_color="#e0e0e0").pack(pady=20)
        
        sf = ctk.CTkScrollableFrame(win, fg_color="transparent", width=500, height=300)
        sf.pack(expand=True, fill="both", padx=20, pady=10)
        
        hist = fetch_historico_precos(l['id'])
        if not hist:
            ctk.CTkLabel(sf, text="Nenhum registro de alteração.", text_color="#aaaaaa").pack(pady=30)
        else:
            for r in hist:
                f = ctk.CTkFrame(sf, fg_color="#2c3e50", corner_radius=10)
                f.pack(fill="x", pady=5)
                dt = r['data_alteracao'].strftime("%d/%m/%Y %H:%M")
                ant = float(r['preco_m2_anterior'])
                nov = float(r['preco_m2_novo'])
                pct = float(r['percentual_ajuste'])
                
                txt_data = f"📅 {dt}"
                txt_precos = f"R$ {ant:.2f}/m²  →  R$ {nov:.2f}/m²".replace(".", ",")
                txt_pct = f"({pct:+.2f}%)".replace(".", ",") if pct != 0 else "(Preço Fixo)"
                
                ctk.CTkLabel(f, text=txt_data, font=("Inter", 13, "bold"), text_color="#ecf0f1").pack(anchor="w", padx=15, pady=(10, 0))
                
                pf = ctk.CTkFrame(f, fg_color="transparent")
                pf.pack(fill="x", padx=15, pady=(5, 10))
                
                ctk.CTkLabel(pf, text=txt_precos, font=("Inter", 14), text_color="#f1c40f").pack(side="left")
                
                c = "#2ecc71" if pct > 0 else "#e74c3c" if pct < 0 else "#bdc3c7"
                ctk.CTkLabel(pf, text=txt_pct, font=("Inter", 13, "bold"), text_color=c).pack(side="right")

        ctk.CTkButton(win, text="Fechar", width=120, fg_color="#34495e", hover_color="#2c3e50", command=win.destroy).pack(pady=15)

    def add_lote_dialog(self, q, lot):
        win = ctk.CTkToplevel(self)
        win.title("Adicionar Novo Lote")
        win.geometry("400x350")
        win.configure(fg_color="#1a1a1a")
        
        win.update_idletasks()
        width = 400
        height = 350
        x = (win.winfo_screenwidth() // 2) - (width // 2)
        y = (win.winfo_screenheight() // 2) - (height // 2)
        win.geometry(f'{width}x{height}+{x}+{y}')
        win.transient(self)
        win.grab_set()
        
        ctk.CTkLabel(win, text=f"Novo Lote na Quadra {q['numero']}", font=("Inter", 18, "bold")).pack(pady=20)
        
        f_in = ctk.CTkFrame(win, fg_color="transparent")
        f_in.pack(fill="x", padx=30)
        
        ctk.CTkLabel(f_in, text="Número do Lote:", font=("Inter", 14)).grid(row=0, column=0, pady=10, sticky="e")
        e_num = ctk.CTkEntry(f_in, width=150)
        e_num.grid(row=0, column=1, padx=10, pady=10)
        
        ctk.CTkLabel(f_in, text="Metragem (m²):", font=("Inter", 14)).grid(row=1, column=0, pady=10, sticky="e")
        e_area = ctk.CTkEntry(f_in, width=150, placeholder_text="Ex: 300.50")
        e_area.grid(row=1, column=1, padx=10, pady=10)
        
        v_frente = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(f_in, text="🛣️ Frente a Pista (Valorização)", variable=v_frente, font=("Inter", 13)).grid(row=2, column=0, columnspan=2, pady=15)
        
        def save():
            num = e_num.get().strip()
            area = e_area.get().replace(",", ".").strip()
            if num and area:
                try:
                    add_lote(q['id'], num, float(area), v_frente.get())
                    win.destroy()
                    self.view_lotes(q, lot)
                except ValueError:
                    pass
                
        bf = ctk.CTkFrame(win, fg_color="transparent")
        bf.pack(fill="x", padx=20, pady=20)
        ctk.CTkButton(bf, text="✅ Salvar", fg_color="#2ecc71", hover_color="#27ae60", command=save).pack(side="left", expand=True, padx=5)
        ctk.CTkButton(bf, text="❌ Cancelar", fg_color="#e74c3c", hover_color="#c0392b", command=win.destroy).pack(side="right", expand=True, padx=5)


    def del_l(self, l_id, q, lot):
        delete_lote(l_id)
        self.view_lotes(q, lot)

    def edit_l(self, l, q, lot):
        win = ctk.CTkToplevel(self)
        win.title("Editar Lote")
        win.geometry("400x350")
        win.configure(fg_color="#1a1a1a")
        
        win.update_idletasks()
        width = 400
        height = 350
        x = (win.winfo_screenwidth() // 2) - (width // 2)
        y = (win.winfo_screenheight() // 2) - (height // 2)
        win.geometry(f'{width}x{height}+{x}+{y}')
        win.transient(self)
        win.grab_set()
        
        ctk.CTkLabel(win, text=f"Editar Lote {l['numero']}", font=("Inter", 18, "bold")).pack(pady=20)
        
        f_in = ctk.CTkFrame(win, fg_color="transparent")
        f_in.pack(fill="x", padx=30)
        
        ctk.CTkLabel(f_in, text="Número do Lote:", font=("Inter", 14)).grid(row=0, column=0, pady=10, sticky="e")
        e_num = ctk.CTkEntry(f_in, width=150)
        e_num.insert(0, l['numero'])
        e_num.grid(row=0, column=1, padx=10, pady=10)
        
        ctk.CTkLabel(f_in, text="Metragem (m²):", font=("Inter", 14)).grid(row=1, column=0, pady=10, sticky="e")
        e_area = ctk.CTkEntry(f_in, width=150)
        e_area.insert(0, str(l['area_m2']).replace(".", ","))
        e_area.grid(row=1, column=1, padx=10, pady=10)
        
        v_frente = ctk.BooleanVar(value=l.get('frente_pista', False))
        ctk.CTkCheckBox(f_in, text="🛣️ Frente a Pista (Valorização)", variable=v_frente, font=("Inter", 13)).grid(row=2, column=0, columnspan=2, pady=15)
        
        def save():
            num = e_num.get().strip()
            area = e_area.get().replace(",", ".").strip()
            if num and area:
                try:
                    update_lote(l['id'], num, float(area), v_frente.get())
                    win.destroy()
                    self.view_lotes(q, lot)
                except ValueError:
                    pass
                
        bf = ctk.CTkFrame(win, fg_color="transparent")
        bf.pack(fill="x", padx=20, pady=20)
        ctk.CTkButton(bf, text="✅ Salvar", fg_color="#2ecc71", hover_color="#27ae60", command=save).pack(side="left", expand=True, padx=5)
        ctk.CTkButton(bf, text="❌ Cancelar", fg_color="#e74c3c", hover_color="#c0392b", command=win.destroy).pack(side="right", expand=True, padx=5)

    def confirm_exit(self):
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
        ctk.CTkLabel(self.confirm_win, text="Tem certeza que deseja encerrar o sistema?", font=("Inter", 15), text_color="#aaaaaa").pack(pady=(0, 20))
        
        btn_frame = ctk.CTkFrame(self.confirm_win, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=10)
        
        btn_yes = ctk.CTkButton(btn_frame, text="✅ Sim, Sair", fg_color="#e74c3c", hover_color="#c0392b", height=45, font=("Inter", 14, "bold"), command=self.start_exit_animation)
        btn_yes.pack(side="left", expand=True, padx=10)
        
        btn_no = ctk.CTkButton(btn_frame, text="❌ Cancelar", fg_color="#34495e", hover_color="#2c3e50", height=45, font=("Inter", 14, "bold"), command=self.confirm_win.destroy)
        btn_no.pack(side="right", expand=True, padx=10)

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
        
        ctk.CTkLabel(filtros_f, text="Loteamento:", font=("Inter", 14)).pack(side="left", padx=(20, 5), pady=15)
        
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
                vals = ["Todas as Quadras"] + list(self.dict_quadras_disp.keys())
                self.cb_quadra_disp.configure(values=vals)
                self.cb_quadra_disp.set(vals[1])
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
            max_cols = 10 # 10 lots per row
            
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
                else: # Disponível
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
                # Aqui poderíamos injetar o lote na tela de venda
                # Por ora, apenas simulamos ou trocamos de contexto
                import tkinter.messagebox as mb
                mb.showinfo("Vendas", "Para registrar venda, utilize o Sistema Operacional ou o Módulo de Contratos (Em breve integração direta).")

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

            ctk.CTkButton(actions_frame, text="❌ CANCELAR RESERVA (LIBERAR)", fg_color="#e74c3c", height=45, font=("Inter", 13, "bold"), command=cancelar).pack(fill="x", pady=5)
            ctk.CTkButton(actions_frame, text="🤝 CONVERTER EM VENDA", fg_color="#2ecc71", height=45, font=("Inter", 13, "bold")).pack(fill="x", pady=5)

        elif status == 'Vendido':
            def liberar():
                import tkinter.messagebox as mb
                if mb.askyesno("Confirmar Liberação", "Este lote já está VENDIDO. Tem certeza que deseja liberá-lo? Isso deve ser feito apenas em caso de distrato."):
                    update_status_lote(l['id'], 'Disponível')
                    dialog.destroy()
                    self.render_mapa_lotes()

            ctk.CTkButton(actions_frame, text="♻️ REABRIR LOTE (DISTRATO/ERRO)", fg_color="#c0392b", height=45, font=("Inter", 12), command=liberar).pack(fill="x", pady=5)

        ctk.CTkButton(dialog, text="Voltar para o Mapa", fg_color="transparent", border_width=1, command=dialog.destroy).pack(side="bottom", pady=20)

    def show_cadastro_page(self):
        self.clear_content()
        header = ctk.CTkFrame(self.content_area, fg_color="transparent")
        header.pack(fill="x", pady=20, padx=30)
        
        ctk.CTkLabel(header, text="Gestão de Cadastros", font=("Inter", 30, "bold")).pack(side="left")
        
        btn_add = ctk.CTkButton(header, text="+ NOVO CADASTRO", fg_color="#2ecc71", hover_color="#27ae60",
                               height=45, font=("Inter", 13, "bold"), command=self.dialog_cadastro)
        btn_add.pack(side="right")
        
        # Filtros de Tipo
        filter_f = ctk.CTkFrame(self.content_area, fg_color="transparent")
        filter_f.pack(fill="x", padx=30, pady=(0, 10))
        
        self.filter_var = ctk.StringVar(value="Operadores / Gerentes")
        
        def toggle_filter(val):
            self.filter_var.set(val)
            btn_usr.configure(fg_color="#333" if val == "Operadores / Gerentes" else "transparent")
            btn_corr.configure(fg_color="#333" if val == "Corretores" else "transparent")
            self.refresh_cadastro_list()

        btn_usr = ctk.CTkButton(filter_f, text="👤 Operadores / Gerentes", width=200, height=35, 
                               fg_color="#333", font=("Inter", 13), command=lambda: toggle_filter("Operadores / Gerentes"))
        btn_usr.pack(side="left", padx=5)
        
        btn_corr = ctk.CTkButton(filter_f, text="🏢 Corretores", width=150, height=35, 
                                fg_color="transparent", font=("Inter", 13), command=lambda: toggle_filter("Corretores"))
        btn_corr.pack(side="left", padx=5)

        self.scroll_cadastro = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.scroll_cadastro.pack(expand=True, fill="both", padx=30, pady=10)
        
        self.refresh_cadastro_list()

    def refresh_cadastro_list(self):
        for widget in self.scroll_cadastro.winfo_children():
            widget.destroy()
            
        tipo = self.filter_var.get()
        
        if tipo == "Operadores / Gerentes":
            items = fetch_usuarios()
        else:
            items = fetch_corretores()
            
        if not items:
            ctk.CTkLabel(self.scroll_cadastro, text=f"Nenhum {tipo.lower()} cadastrado.", text_color="#aaaaaa", font=("Inter", 16)).pack(pady=40)
            return
            
        for item in items:
            f = ctk.CTkFrame(self.scroll_cadastro, fg_color="#1a1a1a", border_width=1, border_color="#333", corner_radius=10)
            f.pack(fill="x", pady=5)
            
            tf = ctk.CTkFrame(f, fg_color="transparent")
            tf.pack(side="left", fill="both", expand=True, padx=20, pady=15)
            
            ctk.CTkLabel(tf, text=item['nome'], font=("Inter", 18, "bold")).pack(anchor="w")
            
            if tipo == "Operadores / Gerentes":
                info_txt = f"Login: {item['usuario']}  |  Cargo: {item['cargo']}"
                del_cmd = lambda uid=item['id']: self.del_u(uid)
                edit_cmd = lambda itm=item: self.dialog_cadastro(itm, "Usuário")
            else:
                login = item.get('username') or 'Sem Login'
                senha = item.get('senha_view') or 'Sem Senha'
                info_txt = f"CRECI: {item['creci']}  |  Login: {login}  |  Senha: {senha}"
                del_cmd = lambda cid=item['id']: self.del_c(cid)
                edit_cmd = lambda itm=item: self.dialog_cadastro(itm, "Corretor")
                
            ctk.CTkLabel(tf, text=info_txt, font=("Inter", 14), text_color="#aaaaaa").pack(anchor="w", pady=(2, 0))
            
            bf = ctk.CTkFrame(f, fg_color="transparent")
            bf.pack(side="right", padx=10, pady=15)
            
            ctk.CTkButton(bf, text="🗑 Excluir", width=80, fg_color="#c0392b", hover_color="#e74c3c", command=del_cmd).pack(side="right", padx=5)
            ctk.CTkButton(bf, text="✏️ Editar", width=80, fg_color="#f1c40f", text_color="black", hover_color="#f39c12", command=edit_cmd).pack(side="right", padx=5)

    def dialog_cadastro(self, item=None, item_tipo=None):
        is_edit = item is not None
        win = ctk.CTkToplevel(self)
        win.title("Editar Cadastro" if is_edit else "Novo Cadastro")
        win.geometry("450x550")
        win.configure(fg_color="#1a1a1a")
        
        win.update_idletasks()
        width = 450
        height = 550
        x = (win.winfo_screenwidth() // 2) - (width // 2)
        y = (win.winfo_screenheight() // 2) - (height // 2)
        win.geometry(f'{width}x{height}+{x}+{y}')
        win.transient(self)
        win.grab_set()
        
        ctk.CTkLabel(win, text="Gestão de Cadastro" if not is_edit else "Editar Cadastro", font=("Inter", 20, "bold"), text_color="#e0e0e0").pack(pady=20)
        
        f_in = ctk.CTkFrame(win, fg_color="transparent")
        f_in.pack(fill="x", padx=30)
        
        # Selection of Type
        ctk.CTkLabel(f_in, text="Tipo de Perfil:", font=("Inter", 14)).grid(row=0, column=0, pady=10, sticky="e")
        tipo_var = ctk.StringVar(value="Operador")
        cb_tipo = ctk.CTkOptionMenu(f_in, values=["Operador", "Gerente", "Corretor"], variable=tipo_var, width=200)
        cb_tipo.grid(row=0, column=1, padx=10, pady=10)

        # Common Field: Nome
        ctk.CTkLabel(f_in, text="Nome Completo:", font=("Inter", 14)).grid(row=1, column=0, pady=10, sticky="e")
        e_nome = ctk.CTkEntry(f_in, width=200)
        e_nome.grid(row=1, column=1, padx=10, pady=10)

        # Fields for Usuario
        lbl_user = ctk.CTkLabel(f_in, text="Login (Usuário):", font=("Inter", 14))
        e_user = ctk.CTkEntry(f_in, width=200)
        lbl_senha = ctk.CTkLabel(f_in, text="Senha:", font=("Inter", 14))
        e_senha = ctk.CTkEntry(f_in, width=200, show="*")

        # Fields for Corretor
        lbl_creci = ctk.CTkLabel(f_in, text="Número do CRECI:", font=("Inter", 14))
        e_creci = ctk.CTkEntry(f_in, width=200)
        lbl_cpf = ctk.CTkLabel(f_in, text="CPF:", font=("Inter", 14))
        e_cpf = ctk.CTkEntry(f_in, width=200)
        lbl_zap = ctk.CTkLabel(f_in, text="WhatsApp:", font=("Inter", 14))
        e_zap = ctk.CTkEntry(f_in, width=200)
        lbl_corr_user = ctk.CTkLabel(f_in, text="Login App:", font=("Inter", 14))
        e_corr_user = ctk.CTkEntry(f_in, width=200)
        lbl_corr_senha = ctk.CTkLabel(f_in, text="Senha App:", font=("Inter", 14))
        e_corr_senha = ctk.CTkEntry(f_in, width=200)

        def toggle_fields(choice):
            # Limpa todos os campos específicos
            for w in [lbl_user, e_user, lbl_senha, e_senha, lbl_creci, e_creci, lbl_cpf, e_cpf, lbl_zap, e_zap, lbl_corr_user, e_corr_user, lbl_corr_senha, e_corr_senha]:
                w.grid_forget()

            if choice == "Corretor":
                lbl_creci.grid(row=2, column=0, pady=5, sticky="e")
                e_creci.grid(row=2, column=1, padx=10, pady=5)
                lbl_cpf.grid(row=3, column=0, pady=5, sticky="e")
                e_cpf.grid(row=3, column=1, padx=10, pady=5)
                lbl_zap.grid(row=4, column=0, pady=5, sticky="e")
                e_zap.grid(row=4, column=1, padx=10, pady=5)
                lbl_corr_user.grid(row=5, column=0, pady=5, sticky="e")
                e_corr_user.grid(row=5, column=1, padx=10, pady=5)
                lbl_corr_senha.grid(row=6, column=0, pady=5, sticky="e")
                e_corr_senha.grid(row=6, column=1, padx=10, pady=5)
            else:
                lbl_user.grid(row=2, column=0, pady=10, sticky="e")
                e_user.grid(row=2, column=1, padx=10, pady=10)
                lbl_senha.grid(row=3, column=0, pady=10, sticky="e")
                e_senha.grid(row=3, column=1, padx=10, pady=10)

        cb_tipo.configure(command=toggle_fields)
        
        # Initial state
        if is_edit:
            e_nome.insert(0, item['nome'])
            if item_tipo == "Usuário":
                tipo_var.set(item['cargo'])
                e_user.insert(0, item['usuario'])
                # Senha não enviada por padrão no edit
                toggle_fields(item['cargo'])
            else:
                tipo_var.set("Corretor")
                e_creci.insert(0, item.get('creci', ''))
                e_cpf.insert(0, item.get('cpf', ''))
                e_zap.insert(0, item.get('whatsapp', ''))
                e_corr_user.insert(0, item.get('username', ''))
                e_corr_senha.insert(0, item.get('senha_view', ''))
                toggle_fields("Corretor")
            cb_tipo.configure(state="disabled") 
        else:
            toggle_fields("Operador")
            
        def save():
            n = e_nome.get().strip()
            t = tipo_var.get()
            
            if not n: return
            
            try:
                if t == "Corretor":
                    creci = e_creci.get().strip()
                    cpf = e_cpf.get().strip()
                    zap = e_zap.get().strip()
                    user = e_corr_user.get().strip()
                    senha = e_corr_senha.get().strip()
                    if not creci: return
                    if is_edit:
                        update_corretor(item['id'], n, creci, cpf, zap, user, senha)
                    else:
                        add_corretor(n, creci, cpf, zap, user, senha)
                else:
                    u = e_user.get().strip()
                    s = e_senha.get().strip()
                    if not u or not s: return
                    if is_edit:
                        update_usuario(item['id'], n, u, s, t)
                    else:
                        add_usuario(n, u, s, t)
                
                win.destroy()
                # If we edited a user but filter is on Corretor, or vice versa, maybe update filter?
                if t == "Corretor": self.filter_var.set("Corretores")
                else: self.filter_var.set("Operadores / Gerentes")
                self.show_cadastro_page()
            except Exception as e:
                # pass
                print(f"Error saving: {e}")
                    
        bf = ctk.CTkFrame(win, fg_color="transparent")
        bf.pack(fill="x", padx=20, pady=20)
        ctk.CTkButton(bf, text="✅ Salvar", fg_color="#2ecc71", hover_color="#27ae60", command=save, height=40).pack(side="left", expand=True, padx=5)
        ctk.CTkButton(bf, text="❌ Cancelar", fg_color="#e74c3c", hover_color="#c0392b", command=win.destroy, height=40).pack(side="right", expand=True, padx=5)

    def del_u(self, u_id):
        delete_usuario(u_id)
        self.refresh_cadastro_list()

    def del_c(self, c_id):
        delete_corretor(c_id)
        self.refresh_cadastro_list()

    def start_exit_animation(self):
        self.confirm_win.destroy()
        
        for widget in self.winfo_children():
            widget.destroy()
            
        self.curr_frame = ctk.CTkFrame(self, fg_color="#0d0d0d")
        self.curr_frame.pack(expand=True, fill="both")
        
        self.center_frame = ctk.CTkFrame(self.curr_frame, fg_color="transparent")
        self.center_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        try:
            logo_img = Image.open(os.path.join(os.path.dirname(__file__), "logo.png"))
            self.logo_ctk = ctk.CTkImage(light_image=logo_img, dark_image=logo_img, size=(110, 160))
            self.logo_label = ctk.CTkLabel(self.center_frame, image=self.logo_ctk, text="")
            self.logo_label.pack(pady=20)
        except:
            pass
            
        self.anim_label = ctk.CTkLabel(self.center_frame, text="Salvando dados e encerrando...", font=("Inter", 24, "bold"), text_color="#aaaaaa")
        self.anim_label.pack(pady=10)

        self.exit_progress = ctk.CTkProgressBar(self.center_frame, orientation="horizontal", width=400, height=10, progress_color="#e74c3c", fg_color="#333333")
        self.exit_progress.pack(pady=30)
        self.exit_progress.set(0)
        
        def step1(v):
            if v <= 1:
                self.exit_progress.set(v)
                self.after(20, lambda: step1(v + 0.02))
            else:
                self.anim_label.configure(text="Sessão encerrada com sucesso.", text_color="#2ecc71")
                self.after(800, fade_out)
                
        def fade_out():
            self.anim_label.configure(text="Até breve!", text_color="#ffffff", font=("Inter", 32, "bold"))
            self.exit_progress.destroy()
            if hasattr(self, 'logo_label'):
                self.logo_label.destroy()
            self.after(1500, final_close)
            
        def final_close():
            self.destroy()
            
        self.after(300, lambda: step1(0))

    def show_comissoes_page(self):
        self.clear_content()
        header = ctk.CTkFrame(self.content_area, fg_color="transparent")
        header.pack(fill="x", pady=20, padx=30)
        ctk.CTkLabel(header, text="🤝 Gestão de Comissões (Funcionários)", font=("Inter", 30, "bold")).pack(side="left")

        # Filtros
        filtros_f = ctk.CTkFrame(self.content_area, fg_color="#1a1a1a", corner_radius=10)
        filtros_f.pack(fill="x", padx=30, pady=10)

        import datetime
        hoje = datetime.date.today()
        
        ctk.CTkLabel(filtros_f, text="Mês:", font=("Inter", 14)).pack(side="left", padx=(20, 5), pady=15)
        self.cb_mes = ctk.CTkComboBox(filtros_f, values=[str(i) for i in range(1, 13)], width=70)
        self.cb_mes.set(str(hoje.month))
        self.cb_mes.pack(side="left", padx=5)

        ctk.CTkLabel(filtros_f, text="Ano:", font=("Inter", 14)).pack(side="left", padx=(20, 5))
        self.cb_ano = ctk.CTkComboBox(filtros_f, values=[str(i) for i in range(2024, 2031)], width=90)
        self.cb_ano.set(str(hoje.year))
        self.cb_ano.pack(side="left", padx=5)

        btn_fit = ctk.CTkButton(filtros_f, text="🔍 FILTRAR", width=100, command=self.render_comissoes)
        btn_fit.pack(side="left", padx=10)

        btn_pdf_mes = ctk.CTkButton(filtros_f, text="📄 PDF MENSAL", width=120, fg_color="#2c3e50", hover_color="#34495e", command=self.export_comissao_mes)
        btn_pdf_mes.pack(side="left", padx=10)

        btn_pdf_geral = ctk.CTkButton(filtros_f, text="🌎 PDF GERAL", width=120, fg_color="#2c3e50", hover_color="#34495e", command=self.export_comissao_geral)
        btn_pdf_geral.pack(side="left", padx=10)

        self.comissoes_container = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.comissoes_container.pack(expand=True, fill="both", padx=30, pady=10)
        
        self.render_comissoes()

    def render_comissoes(self):
        for w in self.comissoes_container.winfo_children(): w.destroy()
        
        try:
            mes = int(self.cb_mes.get())
            ano = int(self.cb_ano.get())
        except Exception as e:
            print(f"ERRO nos parametros: {e}")
            return

        import database
        # Fetch only internal sales (where corretor_id is NULL)
        pagamentos = database.fetch_comissoes_por_periodo(mes, ano, internal_only=True)
        
        if not pagamentos:
            ctk.CTkLabel(self.comissoes_container, text="Nenhum pagamento de comissão de funcionários identificado neste período.", font=("Inter", 16), text_color="#aaaaaa").pack(pady=50)
            return

        # Totais
        total_pago = sum(float(p['valor_parcela']) for p in pagamentos if p['status'] == 'Paga')
        total_pendente = sum(float(p['valor_parcela']) for p in pagamentos if p['status'] == 'Pendente')
        total_geral = total_pago + total_pendente
        
        # Regra de partilha interna (Baseado no PAGO até agora)
        # Se quiser projeção total, usaria total_geral
        valeria = min(200.0, total_pago)
        sobra = total_pago - valeria
        julio_paulo = sobra / 2.0 if sobra > 0 else 0.0

        def fmt(v): return f"R$ {v:,.2f}".replace(",", "v").replace(".", ",").replace("v", ".")

        resumo_f = ctk.CTkFrame(self.comissoes_container, fg_color="#1c1c1c", corner_radius=10)
        resumo_f.pack(fill="x", pady=(0, 20))
        
        f_left = ctk.CTkFrame(resumo_f, fg_color="transparent")
        f_left.pack(side="left", padx=40, pady=20)
        ctk.CTkLabel(f_left, text="PREVISTO PARA O MÊS", font=("Inter", 10, "bold"), text_color="#3498db").pack(anchor="w")
        ctk.CTkLabel(f_left, text=fmt(total_geral), font=("Inter", 20, "bold")).pack(anchor="w")
        
        f_mid = ctk.CTkFrame(resumo_f, fg_color="transparent")
        f_mid.pack(side="left", padx=40, pady=20)
        ctk.CTkLabel(f_mid, text="TOTAL RECEBIDO (BAIXA)", font=("Inter", 10, "bold"), text_color="#2ecc71").pack(anchor="w")
        ctk.CTkLabel(f_mid, text=fmt(total_pago), font=("Inter", 20, "bold")).pack(anchor="w")

        f_right = ctk.CTkFrame(resumo_f, fg_color="transparent")
        f_right.pack(side="right", padx=40, pady=20)
        ctk.CTkLabel(f_right, text="DISTRIBUIÇÃO (SOBRE RECEBIDO)", font=("Inter", 10, "bold"), text_color="#f1c40f").pack(anchor="w")
        dist_txt = f"Valéria: {fmt(valeria)} | Júlio: {fmt(julio_paulo)} | Paulo: {fmt(julio_paulo)}"
        ctk.CTkLabel(f_right, text=dist_txt, font=("Inter", 11), text_color="#aaaaaa").pack(anchor="w", pady=(5,0))

        # Lista de Pagamentos
        ctk.CTkLabel(self.comissoes_container, text="DETALHAMENTO DOS RECEBIMENTOS E PROJEÇÕES:", font=("Inter", 14, "bold"), text_color="#aaaaaa").pack(anchor="w", pady=(10, 5))

        # Ordenar por data de vencimento/referencia
        pagamentos.sort(key=lambda x: x['data_vencimento'] if x['data_vencimento'] else x['data_pagamento'])

        for p in pagamentos:
            f = ctk.CTkFrame(self.comissoes_container, fg_color="#121212", corner_radius=8, border_width=1, border_color="#333")
            f.pack(fill="x", pady=4)
            
            tipo = f"CORRETOR: {p['corretor_nome']}" if p['corretor_id'] else "VENDA DIRETA (EMPRESA)"
            cor_tipo = "#3498db" if p['corretor_id'] else "#2ecc71"
            
            is_pago = p['status'] == 'Paga'
            status_txt = "PAGO" if is_pago else "PENDENTE"
            status_color = "#2ecc71" if is_pago else "#e74c3c"
            
            # Item e Parcela
            item_t = p['tipo_item']
            if item_t == 'Parcela':
                n = p.get('numero_parcela', 0)
                item_t = f"Parc. {n:02d}"
            elif item_t == 'Sinal/Ativação':
                item_t = "Sinal"

            info = f"Contrato: {p['numero_contrato']} | {p['comprador_nome']} | {item_t}"
            
            ref_d = p['data_vencimento'].strftime('%d/%m/%Y')
            pg_d = p['data_pagamento'].strftime('%d/%m/%Y') if p['data_pagamento'] else "Pendente"
            forma = p.get('forma_pagamento') or "-"
            banco = p.get('banco_recebimento') or "-"
            
            lbl_f = ctk.CTkFrame(f, fg_color="transparent")
            lbl_f.pack(side="left", padx=15, pady=10, fill="x", expand=True)
            
            ctk.CTkLabel(lbl_f, text=info, font=("Inter", 13, "bold"), text_color=status_color).pack(anchor="w")
            ctk.CTkLabel(lbl_f, text=f"Referente: {ref_d} | Status: {status_txt} | Pago em: {pg_d}", font=("Inter", 11)).pack(anchor="w")
            ctk.CTkLabel(lbl_f, text=f"Forma: {forma} | Banco: {banco}", font=("Inter", 11), text_color="#aaaaaa").pack(anchor="w")
            
            val_f = ctk.CTkFrame(f, fg_color="transparent")
            val_f.pack(side="right", padx=15)
            ctk.CTkLabel(val_f, text=fmt(float(p['valor_parcela'])), font=("Inter", 15, "bold")).pack()
            ctk.CTkLabel(val_f, text=f"Pago em: {pg_d}", font=("Inter", 10), text_color="#aaaaaa").pack()

    def export_comissao_mes(self):
        try:
            mes = int(self.cb_mes.get())
            ano = int(self.cb_ano.get())
            import report_generator
            import os
            import tkinter.messagebox as mb
            path = report_generator.generate_commission_report_pdf(mes, ano)
            os.startfile(os.path.dirname(path))
            mb.showinfo("Sucesso", f"Relatório mensal gerado com sucesso!\nSalvo em: {path}")
        except Exception as e:
            import tkinter.messagebox as mb
            mb.showerror("Erro", f"Não foi possível gerar o PDF: {e}")

    def export_comissao_geral(self):
        try:
            import report_generator
            import os
            import tkinter.messagebox as mb
            path = report_generator.generate_commission_report_pdf(None, None)
            os.startfile(os.path.dirname(path))
            mb.showinfo("Sucesso", f"Relatório geral gerado com sucesso!\nSalvo em: {path}")
        except Exception as e:
            import tkinter.messagebox as mb
            mb.showerror("Erro", f"Não foi possível gerar o PDF: {e}")
    def show_comissao_corretagem_page(self):
        self.clear_content()
        ctk.CTkLabel(self.content_area, text="💰 Gestão de Comissões de Corretores", font=("Inter", 24, "bold")).pack(pady=(30, 20), padx=30, anchor="w")

        filter_f = ctk.CTkFrame(self.content_area, fg_color="#1a1a1a", corner_radius=10)
        filter_f.pack(fill="x", padx=30, pady=10)

        import datetime
        hoje = datetime.date.today()
        
        ctk.CTkLabel(filter_f, text="Mês:").pack(side="left", padx=(20, 5), pady=15)
        self.cb_mes_c = ctk.CTkComboBox(filter_f, values=[str(i) for i in range(1, 13)], width=80)
        self.cb_mes_c.set(str(hoje.month))
        self.cb_mes_c.pack(side="left", padx=5)

        ctk.CTkLabel(filter_f, text="Ano:").pack(side="left", padx=(15, 5))
        self.cb_ano_c = ctk.CTkComboBox(filter_f, values=[str(i) for i in range(2024, 2031)], width=100)
        self.cb_ano_c.set(str(hoje.year))
        self.cb_ano_c.pack(side="left", padx=5)

        ctk.CTkButton(filter_f, text="🔍 FILTRAR", width=100, command=self.render_comissao_c).pack(side="left", padx=20)
        ctk.CTkButton(filter_f, text="📄 PDF MENSAL", fg_color="#34495e", command=self.export_c_mes).pack(side="left", padx=5)
        ctk.CTkButton(filter_f, text="🌎 PDF GERAL", fg_color="#34495e", command=self.export_c_geral).pack(side="left", padx=5)

        self.cont_c = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.cont_c.pack(fill="both", expand=True, padx=30, pady=10)
        self.render_comissao_c()

    def render_comissao_c(self):
        for w in self.cont_c.winfo_children(): w.destroy()
        try:
            m, a = int(self.cb_mes_c.get()), int(self.cb_ano_c.get())
            import database
            pagamentos = database.fetch_comissoes_por_periodo(m, a, internal_only=False)
            if not pagamentos:
                ctk.CTkLabel(self.cont_c, text="Nenhuma comissão de corretor para este período.", font=("Inter", 16), text_color="#aaaaaa").pack(pady=50)
                return

            def fmt(v): return f"R$ {v:,.2f}".replace(",", "v").replace(".", ",").replace("v", ".")
            total_p = sum(float(p['valor_parcela']) for p in pagamentos if p['status'] == 'Paga')
            total_g = sum(float(p['valor_parcela']) for p in pagamentos)

            res = ctk.CTkFrame(self.cont_c, fg_color="#1c1c1c", corner_radius=10)
            res.pack(fill="x", pady=(0, 20))
            f1 = ctk.CTkFrame(res, fg_color="transparent"); f1.pack(side="left", padx=40, pady=20)
            ctk.CTkLabel(f1, text="PREVISTO CORRETORES", font=("Inter", 10, "bold"), text_color="#3498db").pack(anchor="w")
            ctk.CTkLabel(f1, text=fmt(total_g), font=("Inter", 20, "bold")).pack(anchor="w")
            
            f2 = ctk.CTkFrame(res, fg_color="transparent"); f2.pack(side="left", padx=40, pady=20)
            ctk.CTkLabel(f2, text="TOTAL JÁ PAGO", font=("Inter", 10, "bold"), text_color="#2ecc71").pack(anchor="w")
            ctk.CTkLabel(f2, text=fmt(total_p), font=("Inter", 20, "bold")).pack(anchor="w")

            # Agrupar
            agr = {}
            for p in pagamentos:
                n = p['corretor_nome'] or "Sem Nome"
                if n not in agr: agr[n] = []
                agr[n].append(p)
            for name, items in agr.items():
                s = ctk.CTkFrame(self.cont_c, fg_color="#1a1a1a", corner_radius=10); s.pack(fill="x", pady=10)
                ctk.CTkLabel(s, text=f"👤 {name}", font=("Inter", 14, "bold"), text_color="#3498db").pack(anchor="w", padx=20, pady=10)
                for p in items:
                    f = ctk.CTkFrame(s, fg_color="#121212", corner_radius=8, border_width=1, border_color="#333"); f.pack(fill="x", pady=2, padx=10)
                    is_p = p['status'] == 'Paga'
                    st_c = "#2ecc71" if is_p else "#e74c3c"
                    st_t = "PAGO" if is_p else "PENDENTE"
                    it_t = f"Parc. {p.get('numero_parcela',0):02d}" if p['tipo_item'] == 'Parcela' else "Sinal"
                    txt = f"{p['numero_contrato']} | {p['comprador_nome']} | {it_t}"
                    l_f = ctk.CTkFrame(f, fg_color="transparent"); l_f.pack(side="left", padx=15, pady=10, fill="x", expand=True)
                    ctk.CTkLabel(l_f, text=txt, font=("Inter", 13, "bold"), text_color=st_c).pack(anchor="w")
                    ctk.CTkLabel(l_f, text=f"Ref: {p['data_vencimento'].strftime('%d/%m/%Y')} | {st_t}", font=("Inter", 11)).pack(anchor="w")
                    v_f = ctk.CTkFrame(f, fg_color="transparent"); v_f.pack(side="right", padx=15)
                    ctk.CTkLabel(v_f, text=fmt(float(p['valor_parcela'])), font=("Inter", 15, "bold")).pack()
        except Exception as e: print(f"Erro: {e}")

    def export_c_mes(self):
        try:
            m, a = int(self.cb_mes_c.get()), int(self.cb_ano_c.get())
            import report_generator, os, tkinter.messagebox as mb
            path = report_generator.generate_commission_report_pdf(m, a, internal_only=False)
            os.startfile(path); mb.showinfo("Sucesso", "Relatório mensal gerado.")
        except Exception as e: print(e)

    def export_c_geral(self):
        try:
            import report_generator, os, tkinter.messagebox as mb
            path = report_generator.generate_commission_report_pdf(None, None, internal_only=False)
            os.startfile(path); mb.showinfo("Sucesso", "Relatório geral gerado.")
        except Exception as e: print(e)
    def show_cancelados_page(self):
        self.clear_content()
        ctk.CTkLabel(self.content_area, text="🚫 Contratos Cancelados (Histórico)", font=("Inter", 24, "bold")).pack(pady=(30, 10), padx=30, anchor="w")
        ctk.CTkLabel(self.content_area, text="Aqui você pode visualizar os contratos encerrados e gerar os relatórios individuais para fins judiciais ou de conferência.", font=("Inter", 12), text_color="#aaaaaa").pack(padx=30, anchor="w")

        filter_f = ctk.CTkFrame(self.content_area, fg_color="#1a1a1a", corner_radius=10)
        filter_f.pack(fill="x", padx=30, pady=20)
        
        ctk.CTkLabel(filter_f, text="🔍").pack(side="left", padx=(20, 5))
        self.ent_search_can = ctk.CTkEntry(filter_f, width=350, placeholder_text="Buscar por cliente ou número de contrato...")
        self.ent_search_can.pack(side="left", pady=15)
        self.ent_search_can.bind("<Return>", lambda e: self.render_cancelados())
        
        ctk.CTkButton(filter_f, text="FILTRAR", width=100, command=self.render_cancelados).pack(side="left", padx=20)

        self.can_container = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.can_container.pack(fill="both", expand=True, padx=30, pady=10)
        
        self.render_cancelados()

    def render_cancelados(self):
        for w in self.can_container.winfo_children(): w.destroy()
        
        import database
        busca = self.ent_search_can.get().strip()
        cancelados = database.fetch_contratos_cancelados(busca=busca)
        
        if not cancelados:
            ctk.CTkLabel(self.can_container, text="Nenhum contrato cancelado encontrado.", font=("Inter", 16), text_color="#666").pack(pady=50)
            return
            
        for c in cancelados:
            f = ctk.CTkFrame(self.can_container, fg_color="#1a1a1a", corner_radius=10, border_width=1, border_color="#333")
            f.pack(fill="x", pady=5)
            
            info_f = ctk.CTkFrame(f, fg_color="transparent")
            info_f.pack(side="left", fill="both", expand=True, padx=20, pady=15)
            
            dt_c = c['data_cancelamento'].strftime("%d/%m/%Y") if c['data_cancelamento'] else "-"
            val_p = f"R$ {float(c['total_pago'] or 0):,.2f}".replace(",", "v").replace(".", ",").replace("v", ".")
            
            ctk.CTkLabel(info_f, text=str(c['comprador_nome']).upper(), font=("Inter", 14, "bold"), text_color="#ecf0f1", anchor="w").pack(fill="x")
            ctk.CTkLabel(info_f, text=f"Contrato: {c['numero_contrato']} | Loteamento: {c['loteamento_nome']} | Lotes: {c['lotes']}", font=("Inter", 11), text_color="#777", anchor="w").pack(fill="x")
            ctk.CTkLabel(info_f, text=f"Cancelado em: {dt_c} | Total Pago: {val_p} ({c['qtd_pagas']} parcelas)", font=("Inter", 12), text_color="#e74c3c", anchor="w").pack(fill="x", pady=(5, 0))
            
            btn_f = ctk.CTkFrame(f, fg_color="transparent")
            btn_f.pack(side="right", padx=20)
            
            def export_individ(cid=c['id']):
                import report_generator, os, tkinter.messagebox as mb
                path = report_generator.generate_individual_cancelation_pdf(cid)
                if path:
                    os.startfile(path)
                    mb.showinfo("Sucesso", f"Relatório individual gerado!\nSalvo em: {path}")
                else:
                    mb.showerror("Erro", "Não foi possível gerar o relatório.")
            
            ctk.CTkButton(btn_f, text="📄 RELATÓRIO INDIVIDUAL (PDF)", fg_color="#2c3e50", hover_color="#34495e", 
                          font=("Inter", 11, "bold"), height=35, command=export_individ).pack()

if __name__ == "__main__":
    app = AdminSystem()
    app.mainloop()
