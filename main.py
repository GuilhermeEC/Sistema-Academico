import customtkinter as ctk
from datetime import datetime
from database import Database
from cadastro_alunos import CadastroAlunos
from cadastro_cursos import CadastroCursos
from cadastro_disciplinas import CadastroDisciplinas
from cadastro_professores import CadastroProfessores
from cadastro_matriculas import CadastroMatriculas
from cadastro_turmas import CadastroTurmas
from relatorios import Relatorios
from dashboard_graficos import DashboardGraficos

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class SistemaGestaoAcademica:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("🎓 Sistema de Gestão Acadêmica")
        self.root.geometry("1300x800")
        
        # Centralizar janela
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (1300 // 2)
        y = (self.root.winfo_screenheight() // 2) - (800 // 2)
        self.root.geometry(f'{1300}x{800}+{x}+{y}')
        
        # Inicializar banco de dados
        self.db = Database()
        
        # Criar interface
        self.criar_tela_principal()
        
        self.root.mainloop()
    
    def criar_tela_principal(self):
        # Frame principal
        main_frame = ctk.CTkFrame(self.root)
        main_frame.pack(fill="both", expand=True, padx=40, pady=40)
        
        # Título
        titulo = ctk.CTkLabel(
            main_frame,
            text="🎓 SISTEMA DE GESTÃO ACADÊMICA",
            font=ctk.CTkFont(size=32, weight="bold")
        )
        titulo.pack(pady=(0, 10))
        
        subtitulo = ctk.CTkLabel(
            main_frame,
            text="Gerencie alunos, professores, cursos, disciplinas e matrículas",
            font=ctk.CTkFont(size=14)
        )
        subtitulo.pack(pady=(0, 40))
        
        # Frame dos botões
        botoes_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        botoes_frame.pack(expand=True)
        
        # Configurar grid 3x3
        for i in range(3):
            botoes_frame.columnconfigure(i, weight=1)
        for i in range(3):
            botoes_frame.rowconfigure(i, weight=1)
        
        # Botões
        botoes = [
            ("👥 ALUNOS", "Gerenciar alunos cadastrados", "#2b5e8c", self.abrir_cadastro_alunos, 0, 0),
            ("📚 CURSOS", "Gerenciar cursos da faculdade", "#2e7d5e", self.abrir_cadastro_cursos, 0, 1),
            ("📖 DISCIPLINAS", "Gerenciar disciplinas", "#b36b3c", self.abrir_cadastro_disciplinas, 0, 2),
            ("👨‍🏫 PROFESSORES", "Gerenciar professores", "#8e44ad", self.abrir_cadastro_professores, 1, 0),
            ("🏫 TURMAS", "Gerenciar turmas", "#16a085", self.abrir_cadastro_turmas, 1, 1),
            ("📝 MATRÍCULAS", "Realizar matrículas", "#e67e22", self.abrir_cadastro_matriculas, 1, 2),
            ("📊 RELATÓRIOS", "Gerar relatórios do sistema", "#2980b9", self.abrir_relatorios, 2, 0),
            ("📈 GRÁFICOS", "Visualizar gráficos estatísticos", "#5c386b", self.abrir_graficos, 2, 1),
            ("🚪 SAIR", "Fechar o sistema", "#7f8c8d", self.root.quit, 2, 2)
        ]
        
        for texto, desc, cor, comando, row, col in botoes:
            btn = ctk.CTkButton(
                botoes_frame,
                text=f"{texto}\n\n{desc}",
                command=comando,
                height=180,
                width=280,
                font=ctk.CTkFont(size=16, weight="bold"),
                fg_color=cor,
                hover_color=self.escurecer_cor(cor),
                corner_radius=15
            )
            btn.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
        
        # Status bar
        status_frame = ctk.CTkFrame(main_frame, height=30)
        status_frame.pack(fill="x", pady=(20, 0))
        
        ctk.CTkLabel(
            status_frame,
            text="✅ Sistema pronto para uso",
            font=ctk.CTkFont(size=12)
        ).pack(side="left", padx=10)
        
        data_hora = datetime.now().strftime("%d/%m/%Y %H:%M")
        ctk.CTkLabel(
            status_frame,
            text=f"📅 {data_hora}",
            font=ctk.CTkFont(size=12)
        ).pack(side="right", padx=10)
    
    def escurecer_cor(self, cor):
        """Escurece uma cor para hover effect"""
        cores = {
            "#2b5e8c": "#1a3b5c",
            "#2e7d5e": "#1d4e3c",
            "#b36b3c": "#704623",
            "#8e44ad": "#6c3483",
            "#e67e22": "#b85e0a",
            "#7f8c8d": "#5a6268"
        }
        return cores.get(cor, "#5a6268")
    
    def abrir_cadastro_alunos(self):
        janela = ctk.CTkToplevel(self.root)
        janela.title("👥 Cadastro de Alunos")
        janela.geometry("1300x800")

        janela.transient(self.root)  
        janela.grab_set()  
        janela.focus_force()  
        janela.lift()

            # Centralizar
        janela.update_idletasks()
        x = (janela.winfo_screenwidth() // 2) - (1300 // 2)
        y = (janela.winfo_screenheight() // 2) - (800 // 2)
        janela.geometry(f'1300x800+{x}+{y}')
    
        # Garantir que a janela não está minimizada
        janela.state('normal')

        CadastroAlunos(janela, self.db)
    
    def abrir_cadastro_cursos(self):
        janela = ctk.CTkToplevel(self.root)
        janela.title("📚 Cadastro de Cursos")
        janela.geometry("1000x700")

        janela.transient(self.root)
        janela.grab_set()
        janela.focus_force()
        janela.lift()
    
        janela.update_idletasks()
        x = (janela.winfo_screenwidth() // 2) - (1000 // 2)
        y = (janela.winfo_screenheight() // 2) - (700 // 2)
        janela.geometry(f'1000x700+{x}+{y}')
    
        janela.state('normal')

        CadastroCursos(janela, self.db)
    
    def abrir_cadastro_disciplinas(self):
        janela = ctk.CTkToplevel(self.root)
        janela.title("📖 Cadastro de Disciplinas")
        janela.geometry("1000x700")
        
        janela.transient(self.root)
        janela.grab_set()
        janela.focus_force()
        janela.lift()
    
        janela.update_idletasks()
        x = (janela.winfo_screenwidth() // 2) - (1000 // 2)
        y = (janela.winfo_screenheight() // 2) - (700 // 2)
        janela.geometry(f'1000x700+{x}+{y}')
    
        janela.state('normal')
        
        CadastroDisciplinas(janela, self.db)
    
    def abrir_cadastro_professores(self):
        janela = ctk.CTkToplevel(self.root)
        janela.title("👨‍🏫 Cadastro de Professores")
        janela.geometry("1100x750")
        
        janela.transient(self.root)
        janela.grab_set()
        janela.focus_force()
        janela.lift()
    
        janela.update_idletasks()
        x = (janela.winfo_screenwidth() // 2) - (1100 // 2)
        y = (janela.winfo_screenheight() // 2) - (750 // 2)
        janela.geometry(f'1100x750+{x}+{y}')
    
        janela.state('normal')
        
        CadastroProfessores(janela, self.db)

    def abrir_cadastro_turmas(self):
        janela = ctk.CTkToplevel(self.root)
        janela.title("🏫 Cadastro de Turmas")
        janela.geometry("1300x800")
        
        janela.transient(self.root)
        janela.grab_set()
        janela.focus_force()
        janela.lift()
    
        janela.update_idletasks()
        x = (janela.winfo_screenwidth() // 2) - (1300 // 2)
        y = (janela.winfo_screenheight() // 2) - (800 // 2)
        janela.geometry(f'1300x800+{x}+{y}')
    
        janela.state('normal')
        
        CadastroTurmas(janela, self.db)
    
    def abrir_cadastro_matriculas(self):
        janela = ctk.CTkToplevel(self.root)
        janela.title("📝 Cadastro de Matrículas")
        janela.geometry("1300x800")
        
        janela.transient(self.root)
        janela.grab_set()
        janela.focus_force()
        janela.lift()
    
        janela.update_idletasks()
        x = (janela.winfo_screenwidth() // 2) - (1300 // 2)
        y = (janela.winfo_screenheight() // 2) - (800 // 2)
        janela.geometry(f'1300x800+{x}+{y}')
    
        janela.state('normal')
        
        CadastroMatriculas(janela, self.db)
    
    def abrir_relatorios(self):
        janela = ctk.CTkToplevel(self.root)
        janela.title("📊 Relatórios do Sistema")
        janela.geometry("1000x700")
        
        janela.transient(self.root)
        janela.grab_set()
        janela.focus_force()
        janela.lift()
    
        janela.update_idletasks()
        x = (janela.winfo_screenwidth() // 2) - (1000 // 2)
        y = (janela.winfo_screenheight() // 2) - (700 // 2)
        janela.geometry(f'1000x700+{x}+{y}')
    
        janela.state('normal')
        
        Relatorios(janela, self.db)

    def abrir_graficos(self):
        janela = ctk.CTkToplevel(self.root)
        janela.title("📊 Dashboard de Gráficos")
        janela.geometry("1250x750")
        
        janela.transient(self.root)
        janela.grab_set()
        janela.focus_force()
        janela.lift()
    
        janela.update_idletasks()
        x = (janela.winfo_screenwidth() // 2) - (1250 // 2)
        y = (janela.winfo_screenheight() // 2) - (750 // 2)
        janela.geometry(f'1250x750+{x}+{y}')
    
        janela.state('normal')
        
        DashboardGraficos(janela, self.db)

if __name__ == "__main__":
    app = SistemaGestaoAcademica()