import sqlite3

import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime

class CadastroCursos:
    def __init__(self, parent, db):
        self.parent = parent
        self.db = db
        self.root = parent
        
        # Botão voltar
        self.criar_botao_voltar()
        
        self.criar_interface()
        self.listar_cursos()
    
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
        # Frame principal
        self.main_frame = ctk.CTkScrollableFrame(self.root, height=800)
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Título
        titulo = ctk.CTkLabel(
            self.main_frame,
            text="📚 CADASTRO DE CURSOS",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        titulo.pack(pady=20)
        
        # Frame do formulário
        form_frame = ctk.CTkFrame(self.main_frame)
        form_frame.pack(fill="x", padx=20, pady=10)
        
        # ID do curso (automático)
        ctk.CTkLabel(
            form_frame,
            text="ID do Curso (Automático)",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.id_label = ctk.CTkLabel(
            form_frame,
            text="Novo",
            font=ctk.CTkFont(size=14),
            fg_color="#2e7d5e",
            corner_radius=5,
            width=100,
            height=30
        )
        self.id_label.pack(anchor="w", padx=20, pady=(0, 10))
        
        # Nome do curso
        ctk.CTkLabel(
            form_frame,
            text="Nome do Curso *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.nome_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Ex: Engenharia de Software",
            height=40,
            width=400
        )
        self.nome_entry.pack(anchor="w", padx=20, pady=(2, 10))
        
        # Carga horária
        ctk.CTkLabel(
            form_frame,
            text="Carga Horária (horas) *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.ch_entry = ctk.CTkEntry(
            form_frame,
            placeholder_text="Ex: 3600",
            height=40,
            width=200
        )
        self.ch_entry.pack(anchor="w", padx=20, pady=(2, 10))
        self.ch_entry.bind('<KeyRelease>', self.formatar_carga_horaria)
        
        # Descrição
        ctk.CTkLabel(
            form_frame,
            text="Descrição",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.descricao_text = ctk.CTkTextbox(
            form_frame,
            height=100,
            width=500
        )
        self.descricao_text.pack(anchor="w", padx=20, pady=(2, 10))
        
        # Botões
        btn_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(
            btn_frame,
            text="💾 CADASTRAR",
            command=self.cadastrar_curso,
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
        
        # Tabela de cursos
        self.criar_tabela(self.main_frame)
    
    def criar_tabela(self, parent):
        frame_tabela = ctk.CTkFrame(parent)
        frame_tabela.pack(fill="both", expand=True, padx=20, pady=10)
        
        ctk.CTkLabel(
            frame_tabela,
            text="📋 LISTA DE CURSOS",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=10)
        
        tree_frame = ctk.CTkFrame(frame_tabela)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=('ID', 'Curso', 'Carga Horária', 'Data Cadastro'),
            show='headings',
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set,
            height=10
        )
        
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)
        
        colunas = {
            'ID': 50,
            'Curso': 300,
            'Carga Horária': 120,
            'Data Cadastro': 150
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
        acao_frame.pack(pady=20)
        
        ctk.CTkButton(
            acao_frame,
            text="✏️ EDITAR",
            command=self.editar_curso,
            height=35,
            width=100
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            acao_frame,
            text="❌ EXCLUIR",
            command=self.excluir_curso,
            height=35,
            width=100,
            fg_color="#e74c3c"
        ).pack(side="left", padx=5)
        
        self.tree.bind('<ButtonRelease-1>', self.selecionar_curso)
    
    def cadastrar_curso(self):
        nome = self.nome_entry.get().strip()
        carga_horaria = self.ch_entry.get().strip()
        descricao = self.descricao_text.get("1.0", "end-1c").strip()
        
        if not nome or not carga_horaria:
            messagebox.showerror("Erro", "Nome e Carga Horária são obrigatórios!")
            return
        
        try:
            carga_horaria = int(carga_horaria)
            if carga_horaria <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Erro", "Carga horária inválida!")
            return
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO cursos (nome, carga_horaria, descricao, data_cadastro)
                VALUES (?, ?, ?, ?)
            ''', (nome, carga_horaria, descricao, datetime.now().strftime("%d/%m/%Y %H:%M")))
            conn.commit()
            
            messagebox.showinfo("Sucesso", "Curso cadastrado com sucesso!")
            self.limpar_campos()
            self.listar_cursos()
        except sqlite3.IntegrityError:
            messagebox.showerror("Erro", "Curso já cadastrado!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao cadastrar: {str(e)}")

    def formatar_carga_horaria(self, event):

        texto = ''.join(filter(str.isdigit, self.ch_entry.get()))

        # Limita a 4 dígitos
        texto = texto[:4]

         # Atualiza o campo sem mover o cursor para o fim
        self.ch_entry.delete(0, 'end')
        self.ch_entry.insert(0, texto)

    
    def listar_cursos(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("SELECT id, nome, carga_horaria, data_cadastro FROM cursos ORDER BY nome")
            cursos = cursor.fetchall()
            
            for i, curso in enumerate(cursos):
                tag = 'even' if i % 2 == 0 else 'odd'
                self.tree.insert('', 'end', values=curso, tags=(tag,))
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao listar: {e}")
    
    def selecionar_curso(self, event):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            self.curso_selecionado = item['values'][0]
            self.id_label.configure(text=str(self.curso_selecionado))
            self.nome_entry.delete(0, 'end')
            self.nome_entry.insert(0, item['values'][1])
            self.ch_entry.delete(0, 'end')
            self.ch_entry.insert(0, item['values'][2])
    
    def editar_curso(self):
        if not hasattr(self, 'curso_selecionado'):
            messagebox.showwarning("Aviso", "Selecione um curso para editar!")
            return
        
        nome = self.nome_entry.get().strip()
        carga_horaria = self.ch_entry.get().strip()
        descricao = self.descricao_text.get("1.0", "end-1c").strip()
        
        if not nome or not carga_horaria:
            messagebox.showerror("Erro", "Nome e Carga Horária são obrigatórios!")
            return
        
        try:
            carga_horaria = int(carga_horaria)
        except ValueError:
            messagebox.showerror("Erro", "Carga horária inválida!")
            return
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE cursos 
                SET nome=?, carga_horaria=?, descricao=?
                WHERE id=?
            ''', (nome, carga_horaria, descricao, self.curso_selecionado))
            conn.commit()
            
            messagebox.showinfo("Sucesso", "Curso atualizado!")
            self.limpar_campos()
            self.listar_cursos()
            delattr(self, 'curso_selecionado')
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao atualizar: {e}")
    
    def excluir_curso(self):
        if not hasattr(self, 'curso_selecionado'):
            messagebox.showwarning("Aviso", "Selecione um curso para excluir!")
            return
        
        if messagebox.askyesno("Confirmar", "Tem certeza que deseja excluir este curso?"):
            try:
                conn = self.db.get_conn()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM cursos WHERE id=?", (self.curso_selecionado,))
                conn.commit()
                
                messagebox.showinfo("Sucesso", "Curso excluído!")
                self.limpar_campos()
                self.listar_cursos()
                delattr(self, 'curso_selecionado')
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao excluir: {e}")
    
    def limpar_campos(self):
        self.id_label.configure(text="Novo")
        self.nome_entry.delete(0, 'end')
        self.ch_entry.delete(0, 'end')
        self.descricao_text.delete("1.0", "end")
        if hasattr(self, 'curso_selecionado'):
            delattr(self, 'curso_selecionado')