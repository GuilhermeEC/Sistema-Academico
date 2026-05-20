import customtkinter as ctk
from tkinter import messagebox, ttk, filedialog
from datetime import datetime
import sqlite3
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
import os

class Relatorios:
    def __init__(self, parent, db):
        self.parent = parent
        self.db = db
        self.root = parent

        # Botão voltar
        self.criar_botao_voltar()
        
        
        self.criar_interface()

    def criar_botao_voltar(self):
        btn_voltar = ctk.CTkButton(
            self.root,
            text="← VOLTAR",
            command=self.root.destroy,
            height=35,
            width=100,
            fg_color="#7f8c8d",
            hover_color="#5a6268"
        )
        btn_voltar.pack(anchor="nw", padx=10, pady=10)
    
    def criar_interface(self):
        # Título
        titulo = ctk.CTkLabel(
            self.root,
            text="📊 RELATÓRIOS CADASTRAIS",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        titulo.pack(pady=20)
        
        # Frame principal com abas
        self.tabview = ctk.CTkTabview(self.root, width=900, height=600)
        self.tabview.pack(padx=20, pady=20, fill="both", expand=True)
        
        # Adicionar abas
        self.tabview.add("👥 Relatório de Alunos")
        self.tabview.add("👨‍🏫 Relatório de Professores")
        self.tabview.add("📝 Relatório de Matrículas")
        
        # Criar cada relatório
        self.criar_relatorio_alunos()
        self.criar_relatorio_professores()
        self.criar_relatorio_matriculas()
        
        # Botão fechar
        btn_fechar = ctk.CTkButton(
            self.root,
            text="FECHAR",
            command=self.root.destroy,
            height=40,
            width=150,
            fg_color="#7f8c8d"
        )
        btn_fechar.pack(pady=10)
    
    # ==================== RELATÓRIO DE ALUNOS ====================
    def criar_relatorio_alunos(self):
        tab = self.tabview.tab("👥 Relatório de Alunos")
        
        # Frame de filtros
        filtros_frame = ctk.CTkFrame(tab)
        filtros_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            filtros_frame,
            text="🔍 Filtros",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=10, pady=5)
        
        # Linha de filtros
        row_frame = ctk.CTkFrame(filtros_frame, fg_color="transparent")
        row_frame.pack(fill="x", padx=10, pady=5)
        
        # Status
        ctk.CTkLabel(row_frame, text="Status:").pack(side="left", padx=5)
        self.status_aluno_filter = ctk.CTkComboBox(
            row_frame,
            values=["Todos", "Ativo", "Inativo", "Trancado"],
            width=120,
            state="readonly"
        )
        self.status_aluno_filter.set("Todos")
        self.status_aluno_filter.pack(side="left", padx=5)
        
        # Curso
        ctk.CTkLabel(row_frame, text="Curso:").pack(side="left", padx=5)
        self.curso_aluno_filter = ctk.CTkComboBox(
            row_frame,
            values=self.carregar_cursos(),
            width=200,
            state="readonly"
        )
        self.curso_aluno_filter.set("Todos")
        self.curso_aluno_filter.pack(side="left", padx=5)
        
        # Sexo
        ctk.CTkLabel(row_frame, text="Sexo:").pack(side="left", padx=5)
        self.sexo_aluno_filter = ctk.CTkComboBox(
            row_frame,
            values=["Todos", "Masculino", "Feminino", "Outro"],
            width=120,
            state="readonly"
        )
        self.sexo_aluno_filter.set("Todos")
        self.sexo_aluno_filter.pack(side="left", padx=5)
        
        # Botões de ação
        btn_frame = ctk.CTkFrame(filtros_frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkButton(
            btn_frame,
            text="🔎 Filtrar",
            command=self.filtrar_alunos,
            height=35,
            width=120
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="📄 Gerar PDF",
            command=self.gerar_pdf_alunos,
            height=35,
            width=120,
            fg_color="#e74c3c"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="📊 Limpar Filtros",
            command=self.limpar_filtros_alunos,
            height=35,
            width=120,
            fg_color="#7f8c8d"
        ).pack(side="left", padx=5)
        
        # Tabela de resultados
        self.criar_tabela_alunos(tab)
        
        # Status bar
        self.status_alunos_label = ctk.CTkLabel(
            tab,
            text="",
            font=ctk.CTkFont(size=12)
        )
        self.status_alunos_label.pack(pady=5)
    
    def criar_tabela_alunos(self, parent):
        frame_tabela = ctk.CTkFrame(parent)
        frame_tabela.pack(fill="both", expand=True, padx=20, pady=10)
        
        tree_frame = ctk.CTkFrame(frame_tabela)
        tree_frame.pack(fill="both", expand=True)
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
        
        self.tree_alunos = ttk.Treeview(
            tree_frame,
            columns=('ID', 'Nome', 'CPF', 'Idade', 'Sexo', 'Curso', 'Matrícula', 'Status', 'Cidade/UF'),
            show='headings',
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set,
            height=15
        )
        
        vsb.config(command=self.tree_alunos.yview)
        hsb.config(command=self.tree_alunos.xview)
        
        colunas = {
            'ID': 50,
            'Nome': 200,
            'CPF': 120,
            'Idade': 50,
            'Sexo': 80,
            'Curso': 150,
            'Matrícula': 100,
            'Status': 80,
            'Cidade/UF': 120
        }
        
        for col, width in colunas.items():
            self.tree_alunos.heading(col, text=col)
            self.tree_alunos.column(col, width=width, minwidth=width)
        
        self.tree_alunos.tag_configure('odd', background='#f0f0f0')
        self.tree_alunos.tag_configure('even', background='#ffffff')
        
        self.tree_alunos.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
    
    def carregar_cursos(self):
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("SELECT nome FROM cursos ORDER BY nome")
            cursos = ["Todos"] + [row[0] for row in cursor.fetchall()]
            return cursos
        except:
            return ["Todos"]
    
    def filtrar_alunos(self):
        for item in self.tree_alunos.get_children():
            self.tree_alunos.delete(item)
        
        status = self.status_aluno_filter.get()
        curso = self.curso_aluno_filter.get()
        sexo = self.sexo_aluno_filter.get()
        
        query = """
            SELECT a.id, a.nome, a.cpf, a.idade, a.sexo, c.nome as curso, 
                   a.matricula, a.status, a.cidade || '/' || a.estado as cidade_uf
            FROM alunos a
            LEFT JOIN cursos c ON a.curso_id = c.id
            WHERE 1=1
        """
        params = []
        
        if status != "Todos":
            query += " AND a.status = ?"
            params.append(status)
        
        if curso != "Todos":
            query += " AND c.nome = ?"
            params.append(curso)
        
        if sexo != "Todos":
            query += " AND a.sexo = ?"
            params.append(sexo)
        
        query += " ORDER BY a.nome"
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute(query, params)
            alunos = cursor.fetchall()
            
            for i, aluno in enumerate(alunos):
                tag = 'even' if i % 2 == 0 else 'odd'
                self.tree_alunos.insert('', 'end', values=aluno, tags=(tag,))
            
            self.status_alunos_label.configure(text=f"Total de alunos: {len(alunos)}")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao filtrar: {e}")
    
    def limpar_filtros_alunos(self):
        self.status_aluno_filter.set("Todos")
        self.curso_aluno_filter.set("Todos")
        self.sexo_aluno_filter.set("Todos")
        self.filtrar_alunos()
    
    def gerar_pdf_alunos(self):
        if not self.tree_alunos.get_children():
            messagebox.showwarning("Aviso", "Não há dados para gerar o relatório!")
            return
        
        # Pedir local para salvar
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"relatorio_alunos_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        
        if not filename:
            return
        
        try:
            # Coletar dados da tabela
            dados = []
            dados.append(["ID", "Nome", "CPF", "Idade", "Sexo", "Curso", "Matrícula", "Status", "Cidade/UF"])
            
            for item in self.tree_alunos.get_children():
                valores = self.tree_alunos.item(item)['values']
                dados.append(valores)
            
            # Criar PDF
            doc = SimpleDocTemplate(filename, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm)
            elementos = []
            
            # Estilos
            styles = getSampleStyleSheet()
            titulo_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=16,
                alignment=1,
                spaceAfter=20
            )
            
            # Título
            titulo = Paragraph("RELATÓRIO DE ALUNOS", titulo_style)
            elementos.append(titulo)
            
            # Data
            data_texto = Paragraph(f"Data de emissão: {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles['Normal'])
            elementos.append(data_texto)
            elementos.append(Spacer(1, 20))
            
            # Tabela
            tabela = Table(dados)
            tabela.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
            ]))
            
            elementos.append(tabela)
            elementos.append(Spacer(1, 20))
            
            # Rodapé com total
            total = len(self.tree_alunos.get_children())
            rodape = Paragraph(f"Total de alunos: {total}", styles['Normal'])
            elementos.append(rodape)
            
            doc.build(elementos)
            messagebox.showinfo("Sucesso", f"PDF gerado com sucesso!\nSalvo em: {filename}")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao gerar PDF: {str(e)}")
    
    # ==================== RELATÓRIO DE PROFESSORES ====================
    def criar_relatorio_professores(self):
        tab = self.tabview.tab("👨‍🏫 Relatório de Professores")
        
        # Frame de filtros
        filtros_frame = ctk.CTkFrame(tab)
        filtros_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            filtros_frame,
            text="🔍 Filtros",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=10, pady=5)
        
        row_frame = ctk.CTkFrame(filtros_frame, fg_color="transparent")
        row_frame.pack(fill="x", padx=10, pady=5)
        
        # Status
        ctk.CTkLabel(row_frame, text="Status:").pack(side="left", padx=5)
        self.status_prof_filter = ctk.CTkComboBox(
            row_frame,
            values=["Todos", "Ativo", "Inativo", "Afastado"],
            width=120,
            state="readonly"
        )
        self.status_prof_filter.set("Todos")
        self.status_prof_filter.pack(side="left", padx=5)
        
        # Sexo
        ctk.CTkLabel(row_frame, text="Sexo:").pack(side="left", padx=5)
        self.sexo_prof_filter = ctk.CTkComboBox(
            row_frame,
            values=["Todos", "Masculino", "Feminino", "Outro"],
            width=120,
            state="readonly"
        )
        self.sexo_prof_filter.set("Todos")
        self.sexo_prof_filter.pack(side="left", padx=5)
        
        # Especialidade
        ctk.CTkLabel(row_frame, text="Especialidade:").pack(side="left", padx=5)
        self.espec_prof_filter = ctk.CTkEntry(row_frame, placeholder_text="Digite a especialidade", width=150)
        self.espec_prof_filter.pack(side="left", padx=5)
        
        # Botões
        btn_frame = ctk.CTkFrame(filtros_frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkButton(
            btn_frame,
            text="🔎 Filtrar",
            command=self.filtrar_professores,
            height=35,
            width=120
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="📄 Gerar PDF",
            command=self.gerar_pdf_professores,
            height=35,
            width=120,
            fg_color="#e74c3c"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="📊 Limpar Filtros",
            command=self.limpar_filtros_professores,
            height=35,
            width=120,
            fg_color="#7f8c8d"
        ).pack(side="left", padx=5)
        
        # Tabela
        self.criar_tabela_professores(tab)
        
        self.status_prof_label = ctk.CTkLabel(tab, text="", font=ctk.CTkFont(size=12))
        self.status_prof_label.pack(pady=5)
    
    def criar_tabela_professores(self, parent):
        frame_tabela = ctk.CTkFrame(parent)
        frame_tabela.pack(fill="both", expand=True, padx=20, pady=10)
        
        tree_frame = ctk.CTkFrame(frame_tabela)
        tree_frame.pack(fill="both", expand=True)
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
        
        self.tree_professores = ttk.Treeview(
            tree_frame,
            columns=('ID', 'Nome', 'CPF', 'Idade', 'Sexo', 'Especialidade', 'Status', 'Cidade/UF'),
            show='headings',
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set,
            height=15
        )
        
        vsb.config(command=self.tree_professores.yview)
        hsb.config(command=self.tree_professores.xview)
        
        colunas = {
            'ID': 50,
            'Nome': 200,
            'CPF': 120,
            'Idade': 50,
            'Sexo': 80,
            'Especialidade': 200,
            'Status': 80,
            'Cidade/UF': 120
        }
        
        for col, width in colunas.items():
            self.tree_professores.heading(col, text=col)
            self.tree_professores.column(col, width=width, minwidth=width)
        
        self.tree_professores.tag_configure('odd', background='#f0f0f0')
        self.tree_professores.tag_configure('even', background='#ffffff')
        
        self.tree_professores.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
    
    def filtrar_professores(self):
        for item in self.tree_professores.get_children():
            self.tree_professores.delete(item)
        
        status = self.status_prof_filter.get()
        sexo = self.sexo_prof_filter.get()
        especialidade = self.espec_prof_filter.get().strip()
        
        query = """
            SELECT id, nome, cpf, idade, sexo, especialidade, status, 
                   cidade || '/' || estado as cidade_uf
            FROM professores
            WHERE 1=1
        """
        params = []
        
        if status != "Todos":
            query += " AND status = ?"
            params.append(status)
        
        if sexo != "Todos":
            query += " AND sexo = ?"
            params.append(sexo)
        
        if especialidade:
            query += " AND especialidade LIKE ?"
            params.append(f"%{especialidade}%")
        
        query += " ORDER BY nome"
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute(query, params)
            professores = cursor.fetchall()
            
            for i, prof in enumerate(professores):
                tag = 'even' if i % 2 == 0 else 'odd'
                self.tree_professores.insert('', 'end', values=prof, tags=(tag,))
            
            self.status_prof_label.configure(text=f"Total de professores: {len(professores)}")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao filtrar: {e}")
    
    def limpar_filtros_professores(self):
        self.status_prof_filter.set("Todos")
        self.sexo_prof_filter.set("Todos")
        self.espec_prof_filter.delete(0, 'end')
        self.filtrar_professores()
    
    def gerar_pdf_professores(self):
        if not self.tree_professores.get_children():
            messagebox.showwarning("Aviso", "Não há dados para gerar o relatório!")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"relatorio_professores_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        
        if not filename:
            return
        
        try:
            dados = []
            dados.append(["ID", "Nome", "CPF", "Idade", "Sexo", "Especialidade", "Status", "Cidade/UF"])
            
            for item in self.tree_professores.get_children():
                valores = self.tree_professores.item(item)['values']
                dados.append(valores)
            
            doc = SimpleDocTemplate(filename, pagesize=A4)
            elementos = []
            
            styles = getSampleStyleSheet()
            titulo_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=16, alignment=1, spaceAfter=20)
            
            titulo = Paragraph("RELATÓRIO DE PROFESSORES", titulo_style)
            elementos.append(titulo)
            elementos.append(Paragraph(f"Data de emissão: {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles['Normal']))
            elementos.append(Spacer(1, 20))
            
            tabela = Table(dados)
            tabela.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
            ]))
            
            elementos.append(tabela)
            elementos.append(Spacer(1, 20))
            elementos.append(Paragraph(f"Total de professores: {len(self.tree_professores.get_children())}", styles['Normal']))
            
            doc.build(elementos)
            messagebox.showinfo("Sucesso", f"PDF gerado com sucesso!\nSalvo em: {filename}")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao gerar PDF: {str(e)}")
    
    # ==================== RELATÓRIO DE MATRÍCULAS ====================
    def criar_relatorio_matriculas(self):
        tab = self.tabview.tab("📝 Relatório de Matrículas")
        
        # Frame de filtros
        filtros_frame = ctk.CTkFrame(tab)
        filtros_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            filtros_frame,
            text="🔍 Filtros",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=10, pady=5)
        
        row_frame = ctk.CTkFrame(filtros_frame, fg_color="transparent")
        row_frame.pack(fill="x", padx=10, pady=5)
        
        # Status da Matrícula
        ctk.CTkLabel(row_frame, text="Status:").pack(side="left", padx=5)
        self.status_mat_filter = ctk.CTkComboBox(
            row_frame,
            values=["Todos", "Ativa", "Cancelada", "Concluída", "Trancada"],
            width=120,
            state="readonly"
        )
        self.status_mat_filter.set("Todos")
        self.status_mat_filter.pack(side="left", padx=5)
        
        # Curso
        ctk.CTkLabel(row_frame, text="Curso:").pack(side="left", padx=5)
        self.curso_mat_filter = ctk.CTkComboBox(
            row_frame,
            values=self.carregar_cursos(),
            width=150,
            state="readonly"
        )
        self.curso_mat_filter.set("Todos")
        self.curso_mat_filter.pack(side="left", padx=5)
        
        # Bolsista
        ctk.CTkLabel(row_frame, text="Bolsista:").pack(side="left", padx=5)
        self.bolsista_mat_filter = ctk.CTkComboBox(
            row_frame,
            values=["Todos", "SIM", "NÃO"],
            width=100,
            state="readonly"
        )
        self.bolsista_mat_filter.set("Todos")
        self.bolsista_mat_filter.pack(side="left", padx=5)
        
        # Botões
        btn_frame = ctk.CTkFrame(filtros_frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkButton(
            btn_frame,
            text="🔎 Filtrar",
            command=self.filtrar_matriculas,
            height=35,
            width=120
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="📄 Gerar PDF",
            command=self.gerar_pdf_matriculas,
            height=35,
            width=120,
            fg_color="#e74c3c"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="📊 Limpar Filtros",
            command=self.limpar_filtros_matriculas,
            height=35,
            width=120,
            fg_color="#7f8c8d"
        ).pack(side="left", padx=5)
        
        # Tabela
        self.criar_tabela_matriculas(tab)
        
        self.status_mat_label = ctk.CTkLabel(tab, text="", font=ctk.CTkFont(size=12))
        self.status_mat_label.pack(pady=5)
    
    def criar_tabela_matriculas(self, parent):
        frame_tabela = ctk.CTkFrame(parent)
        frame_tabela.pack(fill="both", expand=True, padx=20, pady=10)
        
        tree_frame = ctk.CTkFrame(frame_tabela)
        tree_frame.pack(fill="both", expand=True)
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
        
        self.tree_matriculas = ttk.Treeview(
            tree_frame,
            columns=('ID', 'Aluno', 'Disciplina', 'Curso', 'Professor', 'Data Matrícula', 'Valor', 'Bolsista', 'Status'),
            show='headings',
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set,
            height=15
        )
        
        vsb.config(command=self.tree_matriculas.yview)
        hsb.config(command=self.tree_matriculas.xview)
        
        colunas = {
            'ID': 50,
            'Aluno': 200,
            'Disciplina': 150,
            'Curso': 120,
            'Professor': 150,
            'Data Matrícula': 100,
            'Valor': 80,
            'Bolsista': 70,
            'Status': 80
        }
        
        for col, width in colunas.items():
            self.tree_matriculas.heading(col, text=col)
            self.tree_matriculas.column(col, width=width, minwidth=width)
        
        self.tree_matriculas.tag_configure('odd', background='#f0f0f0')
        self.tree_matriculas.tag_configure('even', background='#ffffff')
        
        self.tree_matriculas.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
    
    def filtrar_matriculas(self):
        for item in self.tree_matriculas.get_children():
            self.tree_matriculas.delete(item)
        
        status = self.status_mat_filter.get()
        curso = self.curso_mat_filter.get()
        bolsista = self.bolsista_mat_filter.get()
        
        query = """
            SELECT m.id, a.nome as aluno, d.nome as disciplina, c.nome as curso,
                   p.nome as professor, m.data_matricula, m.valor_mensalidade,
                   m.bolsista, m.status
            FROM matriculas m
            LEFT JOIN turmas t ON m.turma_id = t.id
            LEFT JOIN alunos a ON m.aluno_id = a.id
            LEFT JOIN disciplinas d ON t.disciplina_id = d.id
            LEFT JOIN cursos c ON t.curso_id = c.id
            LEFT JOIN professores p ON t.professor_id = p.id
            WHERE 1=1
        """
        params = []
        
        if status != "Todos":
            query += " AND m.status = ?"
            params.append(status)
        
        if curso != "Todos":
            query += " AND c.nome = ?"
            params.append(curso)
        
        if bolsista != "Todos":
            query += " AND m.bolsista = ?"
            params.append(bolsista)
        
        query += " ORDER BY m.data_matricula DESC"
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute(query, params)
            matriculas = cursor.fetchall()
            
            total_valor = 0
            for i, mat in enumerate(matriculas):
                tag = 'even' if i % 2 == 0 else 'odd'
                valores = list(mat)
                valores[6] = f"R$ {valores[6]:.2f}" if valores[6] else "R$ 0,00"
                total_valor += mat[6] if mat[6] else 0
                self.tree_matriculas.insert('', 'end', values=valores, tags=(tag,))
            
            self.status_mat_label.configure(
                text=f"Total de matrículas: {len(matriculas)} | Valor total: R$ {total_valor:.2f}"
            )
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao filtrar: {e}")
    
    def limpar_filtros_matriculas(self):
        self.status_mat_filter.set("Todos")
        self.curso_mat_filter.set("Todos")
        self.bolsista_mat_filter.set("Todos")
        self.filtrar_matriculas()
    
    def gerar_pdf_matriculas(self):
        if not self.tree_matriculas.get_children():
            messagebox.showwarning("Aviso", "Não há dados para gerar o relatório!")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"relatorio_matriculas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        
        if not filename:
            return
        
        try:
            dados = []
            dados.append(["ID", "Aluno", "Disciplina", "Curso", "Professor", "Data", "Valor", "Bolsista", "Status"])
            
            for item in self.tree_matriculas.get_children():
                valores = self.tree_matriculas.item(item)['values']
                dados.append(valores)
            
            doc = SimpleDocTemplate(filename, pagesize=landscape(A4))
            elementos = []
            
            styles = getSampleStyleSheet()
            titulo_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=16, alignment=1, spaceAfter=20)
            
            titulo = Paragraph("RELATÓRIO DE MATRÍCULAS", titulo_style)
            elementos.append(titulo)
            elementos.append(Paragraph(f"Data de emissão: {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles['Normal']))
            elementos.append(Spacer(1, 20))
            
            tabela = Table(dados)
            tabela.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 7),
            ]))
            
            elementos.append(tabela)
            elementos.append(Spacer(1, 20))
            
            total = len(self.tree_matriculas.get_children())
            elementos.append(Paragraph(f"Total de matrículas: {total}", styles['Normal']))
            
            doc.build(elementos)
            messagebox.showinfo("Sucesso", f"PDF gerado com sucesso!\nSalvo em: {filename}")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao gerar PDF: {str(e)}")