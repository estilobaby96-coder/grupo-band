import customtkinter as ctk
import os
from database import *

class GerencialSystem(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Bandeirantes - Dashboard Gerencial & VPL")
        self.geometry("1000x700")
        ctk.set_appearance_mode("Dark")
        
        self.curr_frame = None
        self.show_dashboard()

    def show_dashboard(self):
        if self.curr_frame: self.curr_frame.destroy()
        self.curr_frame = ctk.CTkFrame(self)
        self.curr_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        ctk.CTkLabel(self.curr_frame, text="PAINEL GERENCIAL ESTRATÉGICO", font=("Inter", 24, "bold")).pack(pady=20)
        
        # Busca Dados Reais
        vpl = calcular_vpl_carteira(0.12)
        vpl_fmt = f"R$ {vpl:,.2f}".replace(",", "v").replace(".", ",").replace("v", ".")

        # Grid de KPI
        kpi_f = ctk.CTkFrame(self.curr_frame, fg_color="transparent")
        kpi_f.pack(fill="x", pady=20)
        
        self.add_kpi(kpi_f, "VALOR PRESENTE LÍQUIDO (VPL)", vpl_fmt, "#2ecc71")
        self.add_kpi(kpi_f, "TMA (TAXA MÍN. ATRATIVIDADE)", "12% a.a.", "#3498db")
        self.add_kpi(kpi_f, "DURAÇÃO MÉDIA CARTEIRA", "168 Meses", "#f1c40f")

    def add_kpi(self, parent, label, val, color):
        f = ctk.CTkFrame(parent, width=280, height=120, corner_radius=15)
        f.pack(side="left", padx=15, expand=True)
        ctk.CTkLabel(f, text=label, font=("Inter", 12, "bold"), text_color="#aaaaaa").pack(pady=(20, 5))
        ctk.CTkLabel(f, text=val, font=("Inter", 28, "bold"), text_color=color).pack(pady=(0, 20))

if __name__ == "__main__":
    app = GerencialSystem()
    app.mainloop()
