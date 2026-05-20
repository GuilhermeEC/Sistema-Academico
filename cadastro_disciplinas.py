import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
import sqlite3

class CadastroDisciplinas:
    def __init__(self, parent, db):
        self.parent = parent
        self.db = db
        self.root = parent
        
        # Carregar dados
        self.carregar_cursos()
        self.carregar_professores()
        
        # Botão voltar
        self.criar_botao_voltar()
        
        self.criar_interface()
        self.listar_disciplinas()
    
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
    
    def carregar_cursos(self):
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("SELECT id, nome FROM cursos ORDER BY nome")
            self.cursos = cursor.fetchall()
        except:
            self.cursos = []
    
    def carregar_professores(self):
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("SELECT id, nome FROM professores WHERE status='Ativo' ORDER BY nome")
            self.professores = cursor.fetchall()
        except:
            self.professores = []
    
    def criar_interface(self):
        # Frame principal
        main_frame = ctk.CTkScrollableFrame(self.root)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Título
        titulo = ctk.CTkLabel(
            main_frame,
            text="📖 CADASTRO DE DISCIPLINAS",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        titulo.pack(pady=20)
        
        # Frame do formulário
        form_frame = ctk.CTkFrame(main_frame)
        form_frame.pack(fill="x", padx=20, pady=10)
        
        # ID da disciplina (automático)
        ctk.CTkLabel(
            form_frame,
            text="ID da Disciplina (Automático)",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.id_label = ctk.CTkLabel(
            form_frame,
            text="Novo",
            font=ctk.CTkFont(size=14),
            fg_color="#b36b3c",
            corner_radius=5,
            width=100,
            height=30
        )
        self.id_label.pack(anchor="w", padx=20, pady=(0, 10))
        
        # Nome da disciplina
        ctk.CTkLabel(
            form_frame,
            text="Nome da Disciplina *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.nome_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Ex: Programação Orientada a Objetos",
            height=40,
            width=500
        )
        self.nome_entry.pack(anchor="w", padx=20, pady=(2, 10))
        
        # Curso
        ctk.CTkLabel(
            form_frame,
            text="Curso *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.curso_combobox = ctk.CTkComboBox(
            form_frame,
            values=[curso[1] for curso in self.cursos],
            height=40,
            width=400,
            state="readonly"
        )
        if self.cursos:
            self.curso_combobox.set("Selecione um curso")
        else:
            self.curso_combobox.set("Nenhum curso cadastrado")
        self.curso_combobox.pack(anchor="w", padx=20, pady=(2, 10))
        
        # Professor
        ctk.CTkLabel(
            form_frame,
            text="Professor",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.professor_combobox = ctk.CTkComboBox(
            form_frame,
            values=[prof[1] for prof in self.professores],
            height=40,
            width=400,
            state="readonly"
        )
        if self.professores:
            self.professor_combobox.set("Selecione um professor")
        else:
            self.professor_combobox.set("Nenhum professor cadastrado")
        self.professor_combobox.pack(anchor="w", padx=20, pady=(2, 10))
        
        # Carga horária e Semestre
        row_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        row_frame.pack(anchor="w", padx=20, pady=10, fill="x")
        
        ctk.CTkLabel(
            row_frame,
            text="Carga Horária (horas) *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(side="left", padx=(0, 10))
        
        self.ch_entry = ctk.CTkEntry(
            row_frame,
            placeholder_text="80",
            height=40,
            width=150
        )
        self.ch_entry.pack(side="left", padx=(0, 20))
        self.ch_entry.bind('<KeyRelease>', self.formatar_carga_horaria)
        
        ctk.CTkLabel(
            row_frame,
            text="Semestre",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(side="left", padx=(0, 10))
        
        self.semestre_combobox = ctk.CTkComboBox(
            row_frame,
            values=["1º Semestre", "2º Semestre", "3º Semestre", "4º Semestre", "5º Semestre", "6º Semestre", "7º Semestre", "8º Semestre"],
            height=40,
            width=120,
            state="readonly"
        )
        self.semestre_combobox.set("1º Semestre")
        self.semestre_combobox.pack(side="left")
        
        # Botões
        btn_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(
            btn_frame,
            text="💾 CADASTRAR",
            command=self.cadastrar_disciplina,
            height=40,
            width=150,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#2e7d5e"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="🔄 LIMPAR",
            command=self.limpar_campos,
            height=40,
            width=150,
            fg_color="#7f8c8d"
        ).pack(side="left", padx=5)
        
        # Tabela de disciplinas
        self.criar_tabela(main_frame)
    
    def criar_tabela(self, parent):
        frame_tabela = ctk.CTkFrame(parent)
        frame_tabela.pack(fill="both", expand=True, padx=20, pady=10)
        
        ctk.CTkLabel(
            frame_tabela,
            text="📋 LISTA DE DISCIPLINAS",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=10)
        
        tree_frame = ctk.CTkFrame(frame_tabela)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=('ID', 'Disciplina', 'Curso', 'Professor', 'CH', 'Semestre'),
            show='headings',
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set,
            height=10
        )
        
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)
        
        colunas = {
            'ID': 50,
            'Disciplina': 250,
            'Curso': 200,
            'Professor': 200,
            'CH': 80,
            'Semestre': 100
        }
        
        for col, width in colunas.items():
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, minwidth=width)
        
        self.tree.tag_configure('odd', background='#f0f0f0')
        self.tree.tag_configure('even', background='#ffffff')
        
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Botões de ação
        acao_frame = ctk.CTkFrame(frame_tabela, fg_color="transparent")
        acao_frame.pack(pady=10)
        
        ctk.CTkButton(
            acao_frame,
            text="✏️ EDITAR",
            command=self.editar_disciplina,
            height=35,
            width=100
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            acao_frame,
            text="❌ EXCLUIR",
            command=self.excluir_disciplina,
            height=35,
            width=100,
            fg_color="#e74c3c"
        ).pack(side="left", padx=5)
        
        self.tree.bind('<ButtonRelease-1>', self.selecionar_disciplina)

    
    def formatar_carga_horaria(self, event):

        texto = ''.join(filter(str.isdigit, self.ch_entry.get()))

        # Limita a 2 dígitos
        texto = texto[:2]

         # Atualiza o campo sem mover o cursor para o fim
        self.ch_entry.delete(0, 'end')
        self.ch_entry.insert(0, texto)
    
    def cadastrar_disciplina(self):
        nome = self.nome_entry.get().strip()
        curso_nome = self.curso_combobox.get()
        professor_nome = self.professor_combobox.get()
        carga_horaria = self.ch_entry.get().strip()
        semestre = self.semestre_combobox.get()
        
        if not nome or curso_nome == "Selecione um curso" or not carga_horaria:
            messagebox.showerror("Erro", "Nome, Curso e Carga Horária são obrigatórios!")
            return
        
        # Buscar IDs
        curso_id = None
        for curso in self.cursos:
            if curso[1] == curso_nome:
                curso_id = curso[0]
                break
        
        professor_id = None
        for prof in self.professores:
            if prof[1] == professor_nome:
                professor_id = prof[0]
                break
        
        try:
            carga_horaria = int(carga_horaria)
        except ValueError:
            messagebox.showerror("Erro", "Carga horária inválida!")
            return
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO disciplinas (nome, curso_id, professor_id, carga_horaria, semestre, data_cadastro)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (nome, curso_id, professor_id, carga_horaria, semestre, datetime.now().strftime("%d/%m/%Y %H:%M")))
            conn.commit()
            
            messagebox.showinfo("Sucesso", "Disciplina cadastrada com sucesso!")
            self.limpar_campos()
            self.listar_disciplinas()
        except sqlite3.IntegrityError:
            messagebox.showerror("Erro", "Disciplina já cadastrada!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao cadastrar: {str(e)}")
    
    def listar_disciplinas(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT d.id, d.nome, c.nome as curso, p.nome as professor, 
                       d.carga_horaria, d.semestre
                FROM disciplinas d
                LEFT JOIN cursos c ON d.curso_id = c.id
                LEFT JOIN professores p ON d.professor_id = p.id
                ORDER BY d.nome
            ''')
            disciplinas = cursor.fetchall()
            
            for i, disc in enumerate(disciplinas):
                tag = 'even' if i % 2 == 0 else 'odd'
                self.tree.insert('', 'end', values=disc, tags=(tag,))
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao listar: {e}")
    
    def selecionar_disciplina(self, event):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            self.disciplina_selecionada = item['values'][0]
            self.id_label.configure(text=str(self.disciplina_selecionada))
            self.nome_entry.delete(0, 'end')
            self.nome_entry.insert(0, item['values'][1])
            self.curso_combobox.set(item['values'][2] if item['values'][2] else "Selecione um curso")
            self.professor_combobox.set(item['values'][3] if item['values'][3] else "Selecione um professor")
            self.ch_entry.delete(0, 'end')
            self.ch_entry.insert(0, item['values'][4])
            self.semestre_combobox.set(item['values'][5])
    
    def editar_disciplina(self):
        if not hasattr(self, 'disciplina_selecionada'):
            messagebox.showwarning("Aviso", "Selecione uma disciplina para editar!")
            return
        
        nome = self.nome_entry.get().strip()
        curso_nome = self.curso_combobox.get()
        professor_nome = self.professor_combobox.get()
        carga_horaria = self.ch_entry.get().strip()
        semestre = self.semestre_combobox.get()
        
        if not nome or curso_nome == "Selecione um curso" or not carga_horaria:
            messagebox.showerror("Erro", "Nome, Curso e Carga Horária são obrigatórios!")
            return
        
        # Buscar IDs
        curso_id = None
        for curso in self.cursos:
            if curso[1] == curso_nome:
                curso_id = curso[0]
                break
        
        professor_id = None
        for prof in self.professores:
            if prof[1] == professor_nome:
                professor_id = prof[0]
                break
        
        try:
            carga_horaria = int(carga_horaria)
        except ValueError:
            messagebox.showerror("Erro", "Carga horária inválida!")
            return
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE disciplinas 
                SET nome=?, curso_id=?, professor_id=?, carga_horaria=?, semestre=?
                WHERE id=?
            ''', (nome, curso_id, professor_id, carga_horaria, semestre, self.disciplina_selecionada))
            conn.commit()
            
            messagebox.showinfo("Sucesso", "Disciplina atualizada!")
            self.limpar_campos()
            self.listar_disciplinas()
            delattr(self, 'disciplina_selecionada')
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao atualizar: {e}")
    
    def excluir_disciplina(self):
        if not hasattr(self, 'disciplina_selecionada'):
            messagebox.showwarning("Aviso", "Selecione uma disciplina para excluir!")
            return
        
        if messagebox.askyesno("Confirmar", "Tem certeza que deseja excluir esta disciplina?"):
            try:
                conn = self.db.get_conn()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM disciplinas WHERE id=?", (self.disciplina_selecionada,))
                conn.commit()
                
                messagebox.showinfo("Sucesso", "Disciplina excluída!")
                self.limpar_campos()
                self.listar_disciplinas()
                delattr(self, 'disciplina_selecionada')
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao excluir: {e}")
    
    def limpar_campos(self):
        self.id_label.configure(text="Novo")
        self.nome_entry.delete(0, 'end')
        self.curso_combobox.set("Selecione um curso" if self.cursos else "Nenhum curso cadastrado")
        self.professor_combobox.set("Selecione um professor" if self.professores else "Nenhum professor cadastrado")
        self.ch_entry.delete(0, 'end')
        self.semestre_combobox.set("1º Semestre")
        if hasattr(self, 'disciplina_selecionada'):
            delattr(self, 'disciplina_selecionada')