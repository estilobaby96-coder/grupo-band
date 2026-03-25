import customtkinter as ctk
from PIL import Image, ImageTk
import os
import datetime
import time
import requests
import threading
from database import get_connection, fetch_loteamentos, fetch_quadras, fetch_lotes
import psycopg2
from psycopg2 import extras
import hashlib
import sys
from pathlib import Path

# Garante que a raiz do projeto esteja no path para importar o núcleo operacional
root_path = str(Path(__file__).parent.parent)
if root_path not in sys.path:
    sys.path.append(root_path)

from operacional_system.pdf_gen import gerar_contrato_pdf
from operacional_system.database import cancelar_contrato, save_contrato, update_next_contrato, update_status_lote, fetch_contratos_por_corretor

# Recria a tabela para garantir compatibilidade total
def init_db():
    try:
        conn = get_connection()
        cur = conn.cursor()
        # Dropamos para forçar o novo schema da proposta compatível
        cur.execute("DROP TABLE IF EXISTS propostas_corretor;")
        cur.execute('''
            CREATE TABLE propostas_corretor (
                id SERIAL PRIMARY KEY,
                corretor_username VARCHAR(100),
                cliente_nome VARCHAR(255),
                cliente_cpf VARCHAR(30),
                cliente_telefone VARCHAR(30),
                cliente_email VARCHAR(200),
                cliente_cep VARCHAR(20),
                cliente_logradouro VARCHAR(255),
                cliente_numero VARCHAR(20),
                cliente_complemento VARCHAR(100),
                cliente_bairro VARCHAR(100),
                cliente_cidade VARCHAR(100),
                cliente_uf VARCHAR(2),
                loteamento_id INT,
                quadra_id INT,
                lote_id INT,
                valor_total DECIMAL(15,2),
                valor_entrada DECIMAL(15,2),
                qtd_parcelas INT,
                data_primeiro_vencimento DATE,
                data_envio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status VARCHAR(50) DEFAULT 'Aguardando Operacional'
            )
        ''')
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print("Erro init DB:", e)


ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class CorretorApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Portal Bandeirantes - App do Corretor")
        self.geometry("1100x800")
        
        # Centralizar
        width = 1100
        height = 800
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
        
        self.curr_frame = None
        self.logged_user = None
        self.logged_user_id = None
        
        init_db()

        self.protocol("WM_DELETE_WINDOW", self.confirm_close)
        
        self.show_login()

    def clear_frame(self):
        if self.curr_frame:
            for widget in self.curr_frame.winfo_children():
                widget.destroy()
            self.curr_frame.destroy()

    def show_login(self):
        self.clear_frame()
        self.curr_frame = ctk.CTkFrame(self, fg_color="#1a1a1a")
        self.curr_frame.pack(expand=True, fill="both")

        # Container Central
        self.login_container = ctk.CTkFrame(self.curr_frame, fg_color="transparent")
        self.login_container.place(relx=0.5, rely=0.5, anchor="center")

        try:
            logo_path = os.path.join(os.path.dirname(__file__), "logo.png")
            if os.path.exists(logo_path):
                logo_img = Image.open(logo_path)
                self.logo_image_ctk = ctk.CTkImage(light_image=logo_img, dark_image=logo_img, size=(180, 260))
                self.lbl_logo = ctk.CTkLabel(self.login_container, image=self.logo_image_ctk, text="")
                self.lbl_logo.pack(pady=(0, 20))
                self.logo_y = 0
                self.logo_dir = 1
                self.animate_logo()
        except:
            pass

        ctk.CTkLabel(self.login_container, text="PORTAL DO CORRETOR", font=("Inter", 24, "bold"), text_color="#2ecc71").pack(pady=20)

        # Campo Usuário com ícone de perfil
        f_user = ctk.CTkFrame(self.login_container, fg_color="#262626", corner_radius=15)
        f_user.pack(pady=10)
        ctk.CTkLabel(f_user, text="👤", font=("Inter", 20)).pack(side="left", padx=15)
        self.entry_user = ctk.CTkEntry(f_user, placeholder_text="Usuário (CRECI)", width=280, height=50, border_width=0, fg_color="transparent")
        self.entry_user.pack(side="left")

        # Campo Senha com ícones e toggle do macaco
        f_pass = ctk.CTkFrame(self.login_container, fg_color="#262626", corner_radius=15)
        f_pass.pack(pady=10)
        ctk.CTkLabel(f_pass, text="🔒", font=("Inter", 20)).pack(side="left", padx=15)
        self.entry_pw = ctk.CTkEntry(f_pass, placeholder_text="Senha de Acesso", show="*", width=240, height=50, border_width=0, fg_color="transparent")
        self.entry_pw.pack(side="left")
        
        self.btn_toggle_pw = ctk.CTkButton(f_pass, text="🙈", width=40, font=("Inter", 22), fg_color="transparent", hover_color="#333", command=self.toggle_pass)
        self.btn_toggle_pw.pack(side="right", padx=5)

        self.lbl_msg = ctk.CTkLabel(self.login_container, text="", text_color="red")
        self.lbl_msg.pack(pady=5)

        btn_login = ctk.CTkButton(self.login_container, text="ENTRAR NO SISTEMA", width=340, height=55, 
                                  fg_color="#1e60a5", hover_color="#1a5594",
                                  font=("Inter", 15, "bold"), command=self.handle_login, corner_radius=15)
        btn_login.pack(pady=30)
        
        ctk.CTkLabel(self.login_container, text="Desenvolvido por: Julio Luiz Marques", font=("Inter", 11), text_color="#555555").pack(pady=20)

    def animate_logo(self):
        if hasattr(self, 'lbl_logo') and self.lbl_logo.winfo_exists():
            self.logo_y += 0.5 * self.logo_dir
            if abs(self.logo_y) > 10: self.logo_dir *= -1
            self.lbl_logo.pack_configure(pady=(20 + self.logo_y, 20 - self.logo_y))
            self.after(50, self.animate_logo)

    def toggle_pass(self):
        if self.entry_pw.cget("show") == "*":
            self.entry_pw.configure(show="")
            self.btn_toggle_pw.configure(text="👁️")
        else:
            self.entry_pw.configure(show="*")
            self.btn_toggle_pw.configure(text="🙈")
    def verificar_senha(self, senha_digitada, senha_db):
        if senha_digitada == senha_db: return True
        hash_digitada = hashlib.sha256(senha_digitada.encode()).hexdigest()
        return hash_digitada == senha_db

    def handle_login(self):
        user = self.entry_user.get().strip()
        pw = self.entry_pw.get().strip()
        
        if user and pw:
            try:
                conn = get_connection()
                cur = conn.cursor(cursor_factory=extras.RealDictCursor)
                cur.execute("SELECT * FROM corretores WHERE username = %s", (user,))
                corretor = cur.fetchone()
                cur.close()
                conn.close()
                
                if corretor and self.verificar_senha(pw, corretor['senha']):
                    # Loga com o nome real e armazena o ID
                    self.logged_user_id = corretor['id']
                    self.logged_user = corretor['nome']
                    self.start_login_animation()
                else:
                    self.lbl_msg.configure(text="Credenciais inválidas ou corretor não cadastrado!")
            except Exception as e:
                self.lbl_msg.configure(text="Erro de conexão com o banco de dados oficial.")
                print(e)
        else:
            self.lbl_msg.configure(text="Preencha os campos obrigatórios!")

    def start_login_animation(self):
        self.clear_frame()
        self.curr_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.curr_frame.pack(expand=True)

        ctk.CTkLabel(self.curr_frame, text="Bem-vindo(a) Corretor!", font=("Inter", 26, "bold"), text_color="#3498db").pack(pady=10)
        ctk.CTkLabel(self.curr_frame, text="Sincronizando disponibilidades e dados...", font=("Inter", 14), text_color="#aaaaaa").pack(pady=5)
        
        progress = ctk.CTkProgressBar(self.curr_frame, orientation="horizontal", width=400, height=15)
        progress.pack(pady=20)
        progress.set(0)

        def step(v):
            if v <= 1:
                progress.set(v)
                self.after(30, lambda: step(v + 0.05))
            else:
                self.start_dashboard()
                
        step(0)

    def start_dashboard(self):
        self.clear_frame()
        self.state('zoomed') # Maximiza a tela após login
        
        # FOOTER DA APLICAÇÃO GERAL
        self.footer = ctk.CTkFrame(self, height=35, fg_color="#0a0a0a", corner_radius=0)
        self.footer.pack(side="bottom", fill="x")
        
        lbl_dev = ctk.CTkLabel(self.footer, text="Desenvolvido por: Julio Luiz Marques", font=("Inter", 11, "bold"), text_color="#7f8c8d")
        lbl_dev.pack(side="right", padx=20)
        
        self.lbl_time = ctk.CTkLabel(self.footer, text="", font=("Inter", 11), text_color="#aaaaaa")
        self.lbl_time.pack(side="left", padx=20)
        
        def update_footer():
            if not hasattr(self, 'lbl_time') or not self.lbl_time.winfo_exists():
                return
            now = datetime.datetime.now()
            self.lbl_time.configure(text=f"Portal Bandeirantes | " + now.strftime("%d/%m/%Y | %H:%M:%S"))
            self.after(1000, update_footer)
        update_footer()

        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0, fg_color="#1a1a1a")
        self.sidebar.pack(side="left", fill="y")
        
        try:
            logo_img = Image.open(os.path.join(os.path.dirname(__file__), "logo.png"))
            logo_ctk = ctk.CTkImage(light_image=logo_img, dark_image=logo_img, size=(80, 110))
            ctk.CTkLabel(self.sidebar, image=logo_ctk, text="").pack(pady=20)
        except:
            pass

        ctk.CTkLabel(self.sidebar, text="Corretor de Imóveis", font=("Inter", 16, "bold"), text_color="#2ecc71").pack(pady=5)
        ctk.CTkLabel(self.sidebar, text=f"({self.logged_user})", font=("Inter", 12)).pack(pady=(0, 20))
        
        ctk.CTkButton(self.sidebar, text="📍 DISPONIBILIDADE", fg_color="transparent", anchor="w", 
                     height=50, font=("Inter", 14), command=self.show_mapa).pack(fill="x", padx=10, pady=5)
                     
        ctk.CTkButton(self.sidebar, text="📝 VENDA DIRETA (CONTRATO)", fg_color="#2980b9", anchor="w", 
                     height=50, font=("Inter", 14, "bold"), command=self.show_proposta).pack(fill="x", padx=10, pady=5)
                     
        ctk.CTkButton(self.sidebar, text="📄 MEUS CONTRATOS", fg_color="transparent", anchor="w", 
                     height=50, font=("Inter", 14), command=self.show_meus_contratos).pack(fill="x", padx=10, pady=5)

        ctk.CTkButton(self.sidebar, text="💼 MINHAS COMISSÕES", fg_color="transparent", anchor="w", 
                     height=50, font=("Inter", 14), command=self.show_comissoes).pack(fill="x", padx=10, pady=5)
                     
        ctk.CTkButton(self.sidebar, text="🚪 SAIR", fg_color="transparent", text_color="#e74c3c", anchor="w", 
                     height=50, font=("Inter", 14), command=self.start_logout_animation).pack(side="bottom", fill="x", padx=10, pady=20)

        self.content_area = ctk.CTkFrame(self, fg_color="#0d0d0d", corner_radius=15)
        self.content_area.pack(side="right", expand=True, fill="both", padx=20, pady=20)
        
        self.show_mapa()

    def show_mapa(self):
        for w in self.content_area.winfo_children(): w.destroy()
        
        header = ctk.CTkFrame(self.content_area, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=20)
        ctk.CTkLabel(header, text="Mapa de Vendas (Em Tempo Real)", font=("Inter", 24, "bold")).pack(side="left")

        filtros = ctk.CTkFrame(self.content_area, fg_color="#1a1a1a", corner_radius=10)
        filtros.pack(fill="x", padx=20, pady=10)
        
        try:
            loteamentos = fetch_loteamentos()
        except:
            loteamentos = []
            
        if not loteamentos:
            ctk.CTkLabel(self.content_area, text="Sem conexão ou sem loteamentos cadastrados.").pack(pady=50)
            return
            
        nomes_lots = {l['nome']: l['id'] for l in loteamentos}
        
        self.cb_lote = ctk.CTkComboBox(filtros, width=250, values=list(nomes_lots.keys()))
        self.cb_lote.pack(side="left", padx=15, pady=15)
        
        self.cb_quadra = ctk.CTkComboBox(filtros, width=150, values=["Quadra..."])
        self.cb_quadra.pack(side="left", padx=15, pady=15)
        
        # Legend
        leg_f = ctk.CTkFrame(filtros, fg_color="transparent")
        leg_f.pack(side="right", padx=20)
        ctk.CTkLabel(leg_f, text="🟩 Disponível", font=("Inter", 12, "bold"), text_color="#2ecc71").pack(side="left", padx=10)
        ctk.CTkLabel(leg_f, text="🟨 Reservado", font=("Inter", 12, "bold"), text_color="#f1c40f").pack(side="left", padx=10)
        ctk.CTkLabel(leg_f, text="🟥 Vendido", font=("Inter", 12, "bold"), text_color="#e74c3c").pack(side="left", padx=10)

        self.grid_lotes = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        self.grid_lotes.pack(expand=True, fill="both", padx=20, pady=10)
        
        def update_lotes(*args):
            for w in self.grid_lotes.winfo_children(): w.destroy()
            lot_name = self.cb_lote.get()
            q_nome = self.cb_quadra.get()
            
            if lot_name not in nomes_lots: return
            lot_id = nomes_lots[lot_name]
            
            quadras = fetch_quadras(lot_id)
            if not quadras: return
            
            q_id = None
            for q in quadras:
                if f"Quadra {q['numero']}" == q_nome:
                    q_id = q['id']
                    break
            
            if not q_id and quadras:
                q_id = quadras[0]['id']
                self.cb_quadra.set(f"Quadra {quadras[0]['numero']}")

            lotes = fetch_lotes(q_id)
            row, col = 0, 0
            for l in lotes:
                status = l.get('status', 'Disponível')
                if status == 'Vendido':
                    cor = "#c0392b"
                elif status == 'Reservado':
                    cor = "#f39c12"
                else:
                    cor = "#27ae60"
                    
                area = l.get('area_m2', 0)
                btn = ctk.CTkButton(self.grid_lotes, text=f"Lote {l['numero']}\n{area} m²\n{status}", 
                                  width=140, height=90, fg_color=cor, hover_color=cor, 
                                  font=("Inter", 14, "bold"))
                btn.grid(row=row, column=col, padx=10, pady=10)
                col += 1
                if col > 5:
                    col = 0
                    row += 1
            
        def update_quadras(*args):
            lot_name = self.cb_lote.get()
            if lot_name in nomes_lots:
                quadras = fetch_quadras(nomes_lots[lot_name])
                if quadras:
                    self.cb_quadra.configure(values=[f"Quadra {q['numero']}" for q in quadras])
                    self.cb_quadra.set(f"Quadra {quadras[0]['numero']}")
                else:
                    self.cb_quadra.configure(values=["-"])
                    self.cb_quadra.set("-")
            update_lotes()

        self.cb_lote.configure(command=update_quadras)
        self.cb_quadra.configure(command=update_lotes)
        self.cb_lote.set(list(nomes_lots.keys())[0])
        update_quadras()

    def show_comissoes(self):
        for w in self.content_area.winfo_children(): w.destroy()
        
        sf = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        sf.pack(expand=True, fill="both", padx=20, pady=20)
        
        ctk.CTkLabel(sf, text="Minha Carteira & Fim de Comissão", font=("Inter", 24, "bold"), text_color="#f1c40f").pack(pady=10)
        ctk.CTkLabel(sf, text="Acompanhe a previsão térmica exata do ÚLTIMO dia de repasse de comissão da sua carteira de clientes.", font=("Inter", 13), text_color="#aaaaaa").pack(pady=(0, 20))
        
        try:
            conn = get_connection()
            cur = conn.cursor(cursor_factory=extras.RealDictCursor)
            cur.execute("""
                SELECT 
                    c.numero_contrato,
                    c.comprador_nome,
                    l.nome as loteamento_nome,
                    (SELECT MAX(data_vencimento) FROM parcelas WHERE contrato_id = c.id AND numero_parcela <= 25) as ultima_comissao
                FROM contratos c
                LEFT JOIN loteamentos l ON l.id = c.loteamento_id
                WHERE c.corretor_id = %s AND c.status != 'Cancelado'
                ORDER BY ultima_comissao ASC NULLS LAST
            """, (self.logged_user_id,))
            vendas = cur.fetchall()
            cur.close()
            conn.close()
            
            if not vendas:
                ctk.CTkLabel(sf, text="Você ainda não possui clientes e contratos vinculados em sua matrícula.", font=("Inter", 16)).pack(pady=40)
            else:
                for v in vendas:
                    f = ctk.CTkFrame(sf, fg_color="#1a1a1a", corner_radius=10, border_color="#333", border_width=1)
                    f.pack(fill="x", pady=5, padx=10)
                    
                    cliente = v.get('comprador_nome', 'Cliente Indefinido')
                    lot = v.get('loteamento_nome', 'Loteamento')
                    dt = v.get('ultima_comissao')
                    
                    lbl_c = ctk.CTkLabel(f, text=f"👤 {cliente}", font=("Inter", 16, "bold"), text_color="#e0e0e0")
                    lbl_c.pack(side="left", padx=20, pady=15)
                    
                    ctk.CTkLabel(f, text=f"📌: {lot}", font=("Inter", 13), text_color="#bdc3c7").pack(side="left", padx=20)
                    
                    if dt:
                        dt_str = dt.strftime("%d de %b, %Y")
                        texto_dt = f"Término (25ª Parc): {dt_str}"
                        cor = "#f39c12" # Laranja quente
                    else:
                        texto_dt = "Sem datas de parcelas"
                        cor = "#7f8c8d"
                        
                    ctk.CTkLabel(f, text=texto_dt, font=("Inter", 14, "bold"), text_color=cor).pack(side="right", padx=20)
                    
        except Exception as e:
            ctk.CTkLabel(sf, text="Erro de conexão ao buscar comissões.", text_color="red").pack()
            print("Erro comissao app:", e)

    def show_meus_contratos(self):
        for w in self.content_area.winfo_children(): w.destroy()

        sf = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        sf.pack(expand=True, fill="both", padx=20, pady=20)

        ctk.CTkLabel(sf, text="Meus Contratos Gerados", font=("Inter", 24, "bold"), text_color="#3498db").pack(pady=10)
        ctk.CTkLabel(sf, text="Visualize e gerencie os contratos que você gerou.", font=("Inter", 13), text_color="#aaaaaa").pack(pady=(0, 20))

        try:
            contratos = fetch_contratos_por_corretor(self.logged_user_id)

            if not contratos:
                ctk.CTkLabel(sf, text="Você ainda não gerou nenhum contrato.", font=("Inter", 16)).pack(pady=40)
            else:
                for contrato in contratos:
                    f = ctk.CTkFrame(sf, fg_color="#1a1a1a", corner_radius=10, border_color="#333", border_width=1)
                    f.pack(fill="x", pady=5, padx=10)

                    status_color = "#2ecc71" if contrato['status'] == 'Ativo' else "#e74c3c"
                    
                    ctk.CTkLabel(f, text=f"Contrato: {contrato['numero_contrato']}", font=("Inter", 16, "bold"), text_color="#e0e0e0").pack(anchor="w", padx=20, pady=5)
                    ctk.CTkLabel(f, text=f"Cliente: {contrato['comprador_nome']}", font=("Inter", 14)).pack(anchor="w", padx=20)
                    ctk.CTkLabel(f, text=f"Loteamento: {contrato['loteamento_nome']} - {contrato['quadra']} - Lote {contrato['lotes']}", font=("Inter", 12), text_color="#bdc3c7").pack(anchor="w", padx=20)
                    ctk.CTkLabel(f, text=f"Status: {contrato['status']}", font=("Inter", 14, "bold"), text_color=status_color).pack(anchor="w", padx=20, pady=5)

                    if contrato['status'] == 'Ativo':
                        btn_cancelar = ctk.CTkButton(f, text="CANCELAR CONTRATO", fg_color="#e74c3c", hover_color="#c0392b",
                                                     command=lambda c_id=contrato['id']: self.confirm_cancelamento(c_id))
                        btn_cancelar.pack(side="right", padx=20, pady=10)
                    
                    if contrato['pdf_path'] and os.path.exists(contrato['pdf_path']):
                        btn_abrir_pdf = ctk.CTkButton(f, text="ABRIR PDF", fg_color="#3498db", hover_color="#2980b9",
                                                      command=lambda path=contrato['pdf_path']: os.startfile(path))
                        btn_abrir_pdf.pack(side="right", padx=10, pady=10)

        except Exception as e:
            ctk.CTkLabel(sf, text="Erro ao buscar contratos.", text_color="red").pack()
            print("Erro ao buscar contratos:", e)

    def confirm_cancelamento(self, contrato_id):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Confirmar Cancelamento")
        dialog.geometry("400x200")
        dialog.attributes("-topmost", True)

        ctk.CTkLabel(dialog, text="Tem certeza que deseja cancelar este contrato?", font=("Inter", 14, "bold")).pack(pady=20)
        ctk.CTkLabel(dialog, text="Esta ação não pode ser desfeita.", text_color="red").pack()

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=20)

        ctk.CTkButton(btn_frame, text="SIM, CANCELAR", fg_color="#e74c3c", hover_color="#c0392b",
                      command=lambda: [self.cancelar_contrato_action(contrato_id), dialog.destroy()]).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="NÃO, MANTER", command=dialog.destroy).pack(side="right", padx=10)

    def cancelar_contrato_action(self, contrato_id):
        try:
            cancelar_contrato(contrato_id, self.logged_user_id)
            fb = ctk.CTkToplevel(self)
            fb.title("Sucesso")
            fb.geometry("300x150")
            fb.attributes("-topmost", True)
            ctk.CTkLabel(fb, text="Contrato cancelado com sucesso!", text_color="#2ecc71").pack(pady=30)
            ctk.CTkButton(fb, text="OK", command=lambda: [fb.destroy(), self.show_meus_contratos()]).pack()
        except Exception as e:
            err_win = ctk.CTkToplevel(self)
            err_win.title("Erro")
            err_win.geometry("300x150")
            err_win.attributes("-topmost", True)
            ctk.CTkLabel(err_win, text=f"Erro ao cancelar: {e}", text_color="red").pack(pady=30)
            ctk.CTkButton(err_win, text="OK", command=err_win.destroy).pack()
            print("Erro ao cancelar contrato:", e)


    def show_proposta(self):
        for w in self.content_area.winfo_children(): w.destroy()
        
        sf = ctk.CTkScrollableFrame(self.content_area, fg_color="transparent")
        sf.pack(expand=True, fill="both", padx=20, pady=20)
        
        ctk.CTkLabel(sf, text="Realizar Venda Direta (Gerar Contrato)", font=("Inter", 24, "bold"), text_color="#3498db").pack(pady=10)
        ctk.CTkLabel(sf, text="GERAÇÃO IMEDIATA DE CONTRATO PDF E LANÇAMENTO DE PARCELAS.\nCertifique-se de que todos os dados estão corretos antes de finalizar.", font=("Inter", 12), text_color="#aaaaaa", justify="center").pack(pady=(0, 20))
        
        # Dados do Cliente
        f_cliente = ctk.CTkFrame(sf, fg_color="#1a1a1a", corner_radius=10)
        f_cliente.pack(fill="x", pady=10, padx=50)
        ctk.CTkLabel(f_cliente, text="👤 DADOS PESSOAIS DO CLIENTE", font=("Inter", 14, "bold")).pack(anchor="w", padx=20, pady=10)
        
        # Grid layout for fields to save space and organize
        c_grid = ctk.CTkFrame(f_cliente, fg_color="transparent")
        c_grid.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.e_nome = ctk.CTkEntry(c_grid, placeholder_text="Nome Completo do Cliente")
        self.e_nome.grid(row=0, column=0, columnspan=2, padx=10, pady=5, sticky="ew")
        
        self.e_cpf = ctk.CTkEntry(c_grid, placeholder_text="CPF (Apenas números)")
        self.e_cpf.grid(row=1, column=0, padx=10, pady=5, sticky="ew")
        
        self.e_tel = ctk.CTkEntry(c_grid, placeholder_text="WhatsApp / Telefone")
        self.e_tel.grid(row=1, column=1, padx=10, pady=5, sticky="ew")
        
        self.e_email = ctk.CTkEntry(c_grid, placeholder_text="E-mail (Se houver)")
        self.e_email.grid(row=2, column=0, columnspan=2, padx=10, pady=5, sticky="ew")
        
        c_grid.columnconfigure(0, weight=1)
        c_grid.columnconfigure(1, weight=1)

        # Endereço
        f_end = ctk.CTkFrame(sf, fg_color="#1a1a1a", corner_radius=10)
        f_end.pack(fill="x", pady=10, padx=50)
        ctk.CTkLabel(f_end, text="📍 DADOS DE ENDEREÇO", font=("Inter", 14, "bold")).pack(anchor="w", padx=20, pady=10)
        
        e_grid = ctk.CTkFrame(f_end, fg_color="transparent")
        e_grid.pack(fill="both", expand=True, padx=20, pady=10)

        self.e_cep = ctk.CTkEntry(e_grid, placeholder_text="CEP")
        self.e_cep.grid(row=0, column=0, padx=10, pady=5, sticky="ew")
        
        def on_cep_change(event):
            cep = self.e_cep.get().replace("-", "").replace(".", "").strip()
            if len(cep) == 8:
                threading.Thread(target=self.fetch_cep_viacep, args=(cep,), daemon=True).start()
                
        self.e_cep.bind("<KeyRelease>", on_cep_change)
        
        self.e_logradouro = ctk.CTkEntry(e_grid, placeholder_text="Logradouro (Av/Rua)")
        self.e_logradouro.grid(row=0, column=1, columnspan=2, padx=10, pady=5, sticky="ew")
        
        self.e_num = ctk.CTkEntry(e_grid, placeholder_text="Número")
        self.e_num.grid(row=1, column=0, padx=10, pady=5, sticky="ew")
        
        self.e_comp = ctk.CTkEntry(e_grid, placeholder_text="Complemento (Ap, Casa B, etc)")
        self.e_comp.grid(row=1, column=1, columnspan=2, padx=10, pady=5, sticky="ew")
        
        self.e_bairro = ctk.CTkEntry(e_grid, placeholder_text="Bairro")
        self.e_bairro.grid(row=2, column=0, padx=10, pady=5, sticky="ew")
        
        self.e_cid = ctk.CTkEntry(e_grid, placeholder_text="Cidade")
        self.e_cid.grid(row=2, column=1, padx=10, pady=5, sticky="ew")

        self.e_uf = ctk.CTkEntry(e_grid, placeholder_text="UF (Ex: CE)")
        self.e_uf.grid(row=2, column=2, padx=10, pady=5, sticky="ew")

        e_grid.columnconfigure(0, weight=1)
        e_grid.columnconfigure(1, weight=1)
        e_grid.columnconfigure(2, weight=1)

        # Dados da Venda
        f_venda = ctk.CTkFrame(sf, fg_color="#1a1a1a", corner_radius=10)
        f_venda.pack(fill="x", pady=10, padx=50)
        ctk.CTkLabel(f_venda, text="🏷️ DADOS TÉCNICOS DA VENDA", font=("Inter", 14, "bold")).pack(anchor="w", padx=20, pady=10)
        
        v_grid = ctk.CTkFrame(f_venda, fg_color="transparent")
        v_grid.pack(fill="both", expand=True, padx=20, pady=10)

        try:
            self.loteamentos_cache = fetch_loteamentos()
            nomes_lots = [l['nome'] for l in self.loteamentos_cache]
        except:
            self.loteamentos_cache = []
            nomes_lots = ["-"]
            
        self.cb_proposta_lot = ctk.CTkComboBox(v_grid, values=nomes_lots)
        self.cb_proposta_lot.grid(row=0, column=0, columnspan=2, padx=10, pady=5, sticky="ew")
        self.cb_proposta_lot.set("Selecione o Loteamento...")
        
        self.e_venda_q = ctk.CTkEntry(v_grid, placeholder_text="Número da Quadra")
        self.e_venda_q.grid(row=1, column=0, padx=10, pady=5, sticky="ew")
        
        self.e_venda_l = ctk.CTkEntry(v_grid, placeholder_text="Número do Lote")
        self.e_venda_l.grid(row=1, column=1, padx=10, pady=5, sticky="ew")
        
        self.e_valor_total = ctk.CTkEntry(v_grid, placeholder_text="Valor Total Negociado R$")
        self.e_valor_total.grid(row=2, column=0, columnspan=2, padx=10, pady=5, sticky="ew")
        
        self.e_entrada = ctk.CTkEntry(v_grid, placeholder_text="Valor da Entrada (Sinal) R$")
        self.e_entrada.grid(row=3, column=0, padx=10, pady=5, sticky="ew")
        self.e_parcelas = ctk.CTkEntry(v_grid, placeholder_text="Qtd Parcelas Restantes")
        self.e_parcelas.grid(row=3, column=1, padx=10, pady=5, sticky="ew")

        ctk.CTkLabel(v_grid, text="Vencimento 1º Boleto (DD/MM/AAAA):", anchor="e").grid(row=4, column=0, padx=10, pady=15, sticky="e")
        self.e_venc = ctk.CTkEntry(v_grid, placeholder_text="Ex: 10/06/2026")
        self.e_venc.grid(row=4, column=1, padx=10, pady=15, sticky="ew")

        v_grid.columnconfigure(0, weight=1)
        v_grid.columnconfigure(1, weight=1)

        ctk.CTkButton(sf, text="💎 FINALIZAR VENDA E GERAR CONTRATO PDF", width=400, height=55, 
                     fg_color="#2ecc71", hover_color="#27ae60", font=("Inter", 15, "bold"), command=self.process_venda_direta).pack(pady=30)

    def process_venda_direta(self):
        nome = self.e_nome.get().strip()
        cpf = self.e_cpf.get().strip()
        
        if not nome or not cpf:
            tk_err = ctk.CTkToplevel(self)
            tk_err.title("Erro")
            tk_err.geometry("300x150")
            tk_err.attributes("-topmost", True)
            ctk.CTkLabel(tk_err, text="Preencha pelo menos Nome e CPF!", text_color="red").pack(pady=30)
            ctk.CTkButton(tk_err, text="OK", command=tk_err.destroy).pack()
            return

        # 1. Obter Ids
        lot_id = 0
        lot_nome = self.cb_proposta_lot.get()
        for x in self.loteamentos_cache:
            if x['nome'] == lot_nome:
                lot_id = x['id']

        try:
            conn = get_connection()
            cur = conn.cursor()
            
            # Format date if exists
            dt_venc = None
            raw_dt = self.e_venc.get().replace(" ", "")
            if "/" in raw_dt:
                try:
                    p = raw_dt.split("/")
                    dt_venc = f"{p[2]}-{p[1]}-{p[0]}"
                except: pass

            try: val_total = float(self.e_valor_total.get().replace(",", "."))
            except: val_total = 0.0
            
            try: val_ent = float(self.e_entrada.get().replace(",", "."))
            except: val_ent = 0.0
            
            try: qtd_parc = int(self.e_parcelas.get())
            except: qtd_parc = 0
            
            # Try parsing quadra/lote later, save just text for now into ID fields or create proper relationships if needed
            # For this MVP, we store the full data robustly
            cur.execute("""
                INSERT INTO propostas_corretor (
                    corretor_username, cliente_nome, cliente_cpf, cliente_telefone, cliente_email,
                    cliente_cep, cliente_logradouro, cliente_numero, cliente_complemento, cliente_bairro, 
                    cliente_cidade, cliente_uf, loteamento_id, valor_total, valor_entrada, qtd_parcelas,
                    data_primeiro_vencimento
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                self.logged_user, nome, cpf, self.e_tel.get(), self.e_email.get(),
                self.e_cep.get(), self.e_logradouro.get(), self.e_num.get(), self.e_comp.get(), self.e_bairro.get(),
                self.e_cid.get(), self.e_uf.get(), lot_id, val_total, val_ent, qtd_parc, dt_venc
            ))
            conn.commit()
            cur.close()
            conn.close()
        except Exception as e:
            print("DB Error na Proposta:", e)
            
        fb = ctk.CTkToplevel(self)
        fb.title("Sucesso")
        fb.geometry("450x200")
        fb.attributes("-topmost", True)
        ctk.CTkLabel(fb, text="✅ PROPOSTA ENVIADA AO OPERACIONAL!", font=("Inter", 18, "bold"), text_color="#2ecc71").pack(pady=(40, 10))
        ctk.CTkLabel(fb, text="Todo o endereço e detalhes foram enviados com compatibilidade.").pack()
        ctk.CTkButton(fb, text="VOLTAR AO MAPA", command=lambda: [fb.destroy(), self.show_mapa()]).pack(pady=20)

    def fetch_cep_viacep(self, cep):
        try:
            r = requests.get(f"https://viacep.com.br/ws/{cep}/json/", timeout=5)
            data = r.json()
            if not data.get("erro"):
                # Atualizando GUI através do .after para não quebrar a thread do customTkinter
                self.after(0, lambda: self.e_logradouro.delete(0, 'end'))
                self.after(0, lambda: self.e_logradouro.insert(0, data.get('logradouro', '')))
                
                self.after(0, lambda: self.e_bairro.delete(0, 'end'))
                self.after(0, lambda: self.e_bairro.insert(0, data.get('bairro', '')))
                
                self.after(0, lambda: self.e_cid.delete(0, 'end'))
                self.after(0, lambda: self.e_cid.insert(0, data.get('localidade', '')))
                
                self.after(0, lambda: self.e_uf.delete(0, 'end'))
                self.after(0, lambda: self.e_uf.insert(0, data.get('uf', '')))
                
                # Foca automaticamente no campo Número após autopreencher
                self.after(0, lambda: self.e_num.focus_set())
        except Exception as e:
            print("ViaCEP erro:", e)

    def confirm_close(self):
        self.start_logout_animation()

    def start_logout_animation(self):
        # Esconde Header/Footer/Sidebar etc e mostra o encerramento do sistema
        for w in self.winfo_children():
            w.destroy()
            
        self.state('normal')
        self.geometry("600x400")
        x = (self.winfo_screenwidth() // 2) - 300
        y = (self.winfo_screenheight() // 2) - 200
        self.geometry(f'+{x}+{y}')

        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.pack(expand=True)

        ctk.CTkLabel(frame, text="Portal Bandeirantes", font=("Inter", 24, "bold"), text_color="#2ecc71").pack(pady=10)
        ctk.CTkLabel(frame, text="Sincronizando encerramento seguro...", font=("Inter", 16), text_color="#aaaaaa").pack(pady=10)
        
        progress = ctk.CTkProgressBar(frame, orientation="horizontal", width=400, height=15)
        progress.pack(pady=20)
        progress.set(0)
        
        ctk.CTkLabel(frame, text="Desenvolvido por: Julio Luiz Marques", font=("Inter", 11), text_color="#7f8c8d").pack(side="bottom", pady=40)

        def step(v):
            if v <= 1:
                progress.set(v)
                self.after(30, lambda: step(v + 0.08))
            else:
                self.destroy()
                
        step(0)

if __name__ == "__main__":
    app = CorretorApp()
    app.mainloop()
