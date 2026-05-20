import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
import sqlite3
import re
import requests
import threading
from utils import formatar_cpf, validar_cpf, formatar_data, validar_data, calcular_idade, buscar_cep

class CadastroAlunos:
    def __init__(self, parent, db):
        self.parent = parent        
        self.db = db
        self.root = parent
        
        # Configurar tamanho da janela
        self.root.geometry("1200x800")  # Aumentar altura
        
        # Carregar cursos
        self.carregar_cursos()
        
        # Botão voltar
        self.criar_botao_voltar()
        
        self.criar_interface()
        self.listar_alunos()
    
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
        """Carrega os cursos do banco de dados"""
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("SELECT id, nome FROM cursos ORDER BY nome")
            self.cursos = cursor.fetchall()
        except:
            self.cursos = []
    
    def criar_interface(self):
        # Frame principal com scroll - MAIOR ALTURA
        self.main_frame = ctk.CTkScrollableFrame(self.root, height=800)
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=10)
    
        # Título
        titulo = ctk.CTkLabel(
             self.main_frame,
             text="👥 CADASTRO DE ALUNOS",
             font=ctk.CTkFont(size=24, weight="bold")
        )
        titulo.pack(pady=20)
    
        # Frame do formulário
        self.form_frame = ctk.CTkFrame(self.main_frame)
        self.form_frame.pack(fill="x", padx=20, pady=10)
    
        self.criar_formulario()
    
         # Área de pesquisa
        self.criar_area_pesquisa()
    
        # Tabela de alunos
        self.criar_tabela_alunos()

    def criar_formulario(self):
        """Cria o formulário de cadastro de alunos"""
    
        # ID do aluno (automático)
        ctk.CTkLabel(
            self.form_frame,
            text="ID do Aluno (Automático)",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
    
        self.id_label = ctk.CTkLabel(
            self.form_frame,
            text="Novo",
            font=ctk.CTkFont(size=14),
            fg_color="#2b5e8c",
            corner_radius=5,
            width=100,
            height=30
        )
        self.id_label.pack(anchor="w", padx=20, pady=(0, 10))
    
        # Nome
        ctk.CTkLabel(
            self.form_frame,
            text="👤 Nome Completo *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
    
        self.nome_entry = ctk.CTkEntry(
            self.form_frame,
            placeholder_text="Digite o nome completo do aluno",
            height=40,
            width=500
        )
        self.nome_entry.pack(anchor="w", padx=20, pady=(2, 10))
    
        # Linha: CPF e Data Nascimento
        row_frame1 = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        row_frame1.pack(anchor="w", padx=20, pady=5, fill="x")
    
        # CPF
        cpf_frame = ctk.CTkFrame(row_frame1, fg_color="transparent")
        cpf_frame.pack(side="left", padx=(0, 10), fill="x", expand=True)
    
        ctk.CTkLabel(
            cpf_frame,
            text="🆔 CPF",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
    
        self.cpf_entry = ctk.CTkEntry(  
            cpf_frame,
            placeholder_text="000.000.000-00",
            height=40
        )
        self.cpf_entry.pack(fill="x", pady=(2, 0))
        self.cpf_entry.bind('<KeyRelease>', self.formatar_cpf)
    
        self.cpf_status = ctk.CTkLabel(
            cpf_frame,
            text="",
            font=ctk.CTkFont(size=10)
        )
        self.cpf_status.pack(anchor="w", pady=(2, 0))
    
        # Data Nascimento
        data_frame = ctk.CTkFrame(row_frame1, fg_color="transparent")
        data_frame.pack(side="left", fill="x", expand=True)
    
        ctk.CTkLabel(
            data_frame,
            text="📅 Data de Nascimento",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
    
        self.data_entry = ctk.CTkEntry(
            data_frame,
            placeholder_text="DD/MM/AAAA",
            height=40
        )
        self.data_entry.pack(fill="x", pady=(2, 0))
        self.data_entry.bind('<KeyRelease>', self.formatar_data)
    
        self.data_status = ctk.CTkLabel(
            data_frame,
            text="",
            font=ctk.CTkFont(size=10)
        )
        self.data_status.pack(anchor="w", pady=(2, 0))
    
        # Sexo
        ctk.CTkLabel(
            self.form_frame,
            text="⚥ Sexo",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
    
        self.sexo_var = ctk.StringVar(value="")
        sexo_options = ctk.CTkSegmentedButton(
            self.form_frame,
            values=["Masculino", "Feminino", "Outro"],
            variable=self.sexo_var,
            height=40
        )
        sexo_options.pack(anchor="w", padx=20, pady=(2, 10))
    
        # Linha: Matrícula e Curso
        row_frame2 = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        row_frame2.pack(anchor="w", padx=20, pady=5, fill="x")
    
        # Matrícula
        matricula_frame = ctk.CTkFrame(row_frame2, fg_color="transparent")
        matricula_frame.pack(side="left", padx=(0, 10), fill="x", expand=True)
    
        ctk.CTkLabel(
            matricula_frame,
            text="🔢 Matrícula *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
    
        self.matricula_entry = ctk.CTkEntry(
            matricula_frame,
            placeholder_text="Ex: 2024001",
            height=40
        )
        self.matricula_entry.pack(fill="x", pady=(2, 0))
    
        # Curso
        curso_frame = ctk.CTkFrame(row_frame2, fg_color="transparent")
        curso_frame.pack(side="left", fill="x", expand=True)
    
        ctk.CTkLabel(
            curso_frame,
            text="📚 Curso *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
    
        self.curso_combobox = ctk.CTkComboBox(
            curso_frame,
            values=[curso[1] for curso in self.cursos],
            height=40,
            state="readonly"
        )
        if self.cursos:
            self.curso_combobox.set("Selecione um curso")
        else:
            self.curso_combobox.set("Nenhum curso cadastrado")
        self.curso_combobox.pack(fill="x", pady=(2, 0))
    
        # Linha: Email e Telefone
        row_frame3 = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        row_frame3.pack(anchor="w", padx=20, pady=5, fill="x")
    
        # Email
        email_frame = ctk.CTkFrame(row_frame3, fg_color="transparent")
        email_frame.pack(side="left", padx=(0, 10), fill="x", expand=True)
    
        ctk.CTkLabel(
            email_frame,
            text="📧 Email",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
    
        self.email_entry = ctk.CTkEntry(
            email_frame,
            placeholder_text="email@exemplo.com",
            height=40
        )
        self.email_entry.pack(fill="x", pady=(2, 0))
    
        # Telefone
        telefone_frame = ctk.CTkFrame(row_frame3, fg_color="transparent")
        telefone_frame.pack(side="left", fill="x", expand=True)
    
        ctk.CTkLabel(
            telefone_frame,
            text="📱 Telefone",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
    
        self.telefone_entry = ctk.CTkEntry(
            telefone_frame,
            placeholder_text="(11) 99999-9999",
            height=40
        )
        self.telefone_entry.pack(fill="x", pady=(2, 0))
        self.telefone_entry.bind("<KeyRelease>", self.formatar_telefone)

    
        # Status
        ctk.CTkLabel(
            self.form_frame,
            text="⚡ Status",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
    
        self.status_var = ctk.StringVar(value="Ativo")
        status_options = ctk.CTkSegmentedButton(
            self.form_frame,
            values=["Ativo", "Inativo", "Trancado"],
            variable=self.status_var,
            height=40
        )
        status_options.pack(anchor="w", padx=20, pady=(2, 10))
    
        # CEP
        cep_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        cep_frame.pack(anchor="w", padx=20, pady=5, fill="x")
    
        ctk.CTkLabel(
            cep_frame,
            text="📮 CEP",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
    
        cep_entry_frame = ctk.CTkFrame(cep_frame, fg_color="transparent")
        cep_entry_frame.pack(fill="x", pady=(2, 0))
    
        self.cep_entry = ctk.CTkEntry(
            cep_entry_frame,
            placeholder_text="00000-000",
            height=40,
            width=200
        )
        self.cep_entry.pack(side="left", padx=(0, 10))
        self.cep_entry.bind("<KeyRelease>", self.formatar_cep)
    
        self.buscar_cep_btn = ctk.CTkButton(
            cep_entry_frame,
            text="🔍 Buscar CEP",
            command=self.buscar_cep,
            height=40,
            width=120,
            fg_color="#3498db"
        )
        self.buscar_cep_btn.pack(side="left")
    
        self.cep_status = ctk.CTkLabel(
            cep_frame,
            text="",
            font=ctk.CTkFont(size=10)
        )
        self.cep_status.pack(anchor="w", pady=(2, 0))
    
        # Endereço (Logradouro)
        ctk.CTkLabel(
            self.form_frame,
            text="🏠 Logradouro",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
    
        self.endereco_entry = ctk.CTkEntry(
            self.form_frame,
            placeholder_text="Logradouro",
            height=40
        )
        self.endereco_entry.pack(anchor="w", padx=20, pady=(2, 10), fill="x")
    
        # Linha: Número e Complemento
        row_frame4 = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        row_frame4.pack(anchor="w", padx=20, pady=5, fill="x")
    
        # Número
        numero_frame = ctk.CTkFrame(row_frame4, fg_color="transparent")
        numero_frame.pack(side="left", padx=(0, 10), fill="x", expand=True)
    
        ctk.CTkLabel(
            numero_frame,
            text="🔢 Número",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
    
        self.numero_entry = ctk.CTkEntry(
            numero_frame,
            placeholder_text="Número",
            height=40
        )
        self.numero_entry.pack(fill="x", pady=(2, 0))
    
        # Complemento
        complemento_frame = ctk.CTkFrame(row_frame4, fg_color="transparent")
        complemento_frame.pack(side="left", fill="x", expand=True)
    
        ctk.CTkLabel(
            complemento_frame,
            text="➕ Complemento",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
    
        self.complemento_entry = ctk.CTkEntry(
            complemento_frame,
            placeholder_text="Complemento",
            height=40
        )
        self.complemento_entry.pack(fill="x", pady=(2, 0))
    
        # Bairro
        ctk.CTkLabel(
            self.form_frame,
            text="📍 Bairro",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
    
        self.bairro_entry = ctk.CTkEntry(
            self.form_frame,
            placeholder_text="Bairro",
            height=40
        )
        self.bairro_entry.pack(anchor="w", padx=20, pady=(2, 10), fill="x")
    
        # Linha: Cidade e Estado
        row_frame5 = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        row_frame5.pack(anchor="w", padx=20, pady=5, fill="x")
    
        # Cidade
        cidade_frame = ctk.CTkFrame(row_frame5, fg_color="transparent")
        cidade_frame.pack(side="left", padx=(0, 10), fill="x", expand=True)
    
        ctk.CTkLabel(
            cidade_frame,
            text="🏙️ Cidade",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
    
        self.cidade_entry = ctk.CTkEntry(
            cidade_frame,
            placeholder_text="Cidade",
            height=40
        )
        self.cidade_entry.pack(fill="x", pady=(2, 0))
    
        # Estado
        estado_frame = ctk.CTkFrame(row_frame5, fg_color="transparent")
        estado_frame.pack(side="left", fill="x", expand=True)
    
        ctk.CTkLabel(
            estado_frame,
            text="🗺️ Estado",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
    
        self.estados = ["AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", 
                       "MT", "MS", "MG", "PA", "PB", "PR", "PE", "PI", "RJ", "RN", 
                       "RS", "RO", "RR", "SC", "SP", "SE", "TO"]
    
        self.estado_combobox = ctk.CTkComboBox(
            estado_frame,
            values=self.estados,
            height=40,
            state="readonly"
        )
        self.estado_combobox.set("UF")
        self.estado_combobox.pack(fill="x", pady=(2, 0))
    
        # Botões
        btn_frame = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        btn_frame.pack(pady=20)
    
        ctk.CTkButton(
            btn_frame,
            text="💾 CADASTRAR",
            command=self.cadastrar_aluno,
            height=45,
            width=150,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#2e7d5e"
        ).pack(side="left", padx=5)
    
        ctk.CTkButton(
            btn_frame,
            text="🔄 LIMPAR",
            command=self.limpar_campos,
            height=45,
            width=150,
            fg_color="#7f8c8d"
        ).pack(side="left", padx=5)
    
        ctk.CTkButton(
            btn_frame,
            text="✏️ ATUALIZAR",
            command=self.atualizar_aluno,
            height=45,
            width=150,
            fg_color="#3498db"
        ).pack(side="left", padx=5)
    
    def criar_area_pesquisa(self):
        """Cria área de pesquisa"""
        frame_pesquisa = ctk.CTkFrame(self.main_frame)
        frame_pesquisa.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            frame_pesquisa,
            text="🔍 PESQUISAR ALUNOS",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=10)
        
        pesquisa_container = ctk.CTkFrame(frame_pesquisa, fg_color="transparent")
        pesquisa_container.pack(fill="x", padx=20, pady=10)
        
        self.pesquisa_entry = ctk.CTkEntry(
            pesquisa_container,
            placeholder_text="Digite nome, CPF, matrícula, curso ou cidade...",
            height=40
        )
        self.pesquisa_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        ctk.CTkButton(
            pesquisa_container,
            text="🔎 Buscar",
            command=self.pesquisar_alunos,
            height=40,
            width=100
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            pesquisa_container,
            text="🔄 Limpar",
            command=self.limpar_pesquisa,
            height=40,
            width=100,
            fg_color="#7f8c8d"
        ).pack(side="left", padx=2)
    
    def criar_tabela_alunos(self):
        """Cria tabela de alunos"""
        frame_tabela = ctk.CTkFrame(self.main_frame)
        frame_tabela.pack(fill="both", expand=True, padx=20, pady=10)
        
        ctk.CTkLabel(
            frame_tabela,
            text="📋 LISTA DE ALUNOS CADASTRADOS",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=10)
        
        tree_frame = ctk.CTkFrame(frame_tabela)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=('ID', 'Nome', 'CPF', 'Idade', 'Sexo', 'Matrícula', 'Curso', 'Status'),
            show='headings',
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set,
            height=8  # Reduzir altura da tabela
        )
        
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)
        
        colunas = {
            'ID': 50,
            'Nome': 250,
            'CPF': 120,
            'Idade': 50,
            'Sexo': 80,
            'Matrícula': 100,
            'Curso': 180,
            'Status': 80
        }
        
        for col, width in colunas.items():
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, minwidth=width)
        
        self.tree.tag_configure('odd', background='#f0f0f0')
        self.tree.tag_configure('even', background='#ffffff')
        self.tree.tag_configure('Ativo', foreground='green')
        self.tree.tag_configure('Inativo', foreground='red')
        self.tree.tag_configure('Trancado', foreground='orange')
        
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
            text="📊 VER DETALHES",
            command=self.ver_detalhes,
            height=35,
            width=120,
            fg_color="#f39c12"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            acao_frame,
            text="❌ EXCLUIR",
            command=self.excluir_aluno,
            height=35,
            width=100,
            fg_color="#e74c3c"
        ).pack(side="left", padx=5)
        
        self.tree.bind('<ButtonRelease-1>', self.selecionar_aluno)
    
    
    def formatar_cpf(self, event=None):
        """Formata o CPF enquanto digita"""
        cpf = re.sub(r'[^0-9]', '', self.cpf_entry.get())
        if len(cpf) > 11:
            cpf = cpf[:11]
        
        if len(cpf) > 9:
            cpf = f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
        elif len(cpf) > 6:
            cpf = f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:]}"
        elif len(cpf) > 3:
            cpf = f"{cpf[:3]}.{cpf[3:]}"
        
        self.cpf_entry.delete(0, 'end')
        self.cpf_entry.insert(0, cpf)
        
        # Validar CPF
        if len(cpf.replace('.', '').replace('-', '')) == 11:
            if validar_cpf(cpf):
                self.cpf_status.configure(text="✓ CPF válido", text_color="green")
            else:
                self.cpf_status.configure(text="✗ CPF inválido", text_color="red")
        else:
            self.cpf_status.configure(text="")
    
    def formatar_data(self, event=None):
        """Formata a data de nascimento enquanto digita"""
        data = re.sub(r'[^0-9]', '', self.data_entry.get())
        if len(data) > 8:
            data = data[:8]
        
        if len(data) > 4:
            data = f"{data[:2]}/{data[2:4]}/{data[4:]}"
        elif len(data) > 2:
            data = f"{data[:2]}/{data[2:]}"
        
        self.data_entry.delete(0, 'end')
        self.data_entry.insert(0, data)
        
        # Validar data
        if len(data.replace('/', '')) == 8:
            if validar_data(data):
                self.data_status.configure(text="✓ Data válida", text_color="green")
            else:
                self.data_status.configure(text="✗ Data inválida", text_color="red")
        else:
            self.data_status.configure(text="")

    def formatar_telefone(self, event):
        t = re.sub(r'\D', '', self.telefone_entry.get())[:11]
        novo = ""
        if len(t) > 0: novo = "(" + t[:2]
        if len(t) > 2: novo += ") " + t[2:7]
        if len(t) > 7: novo += "-" + t[7:]
        self.telefone_entry.delete(0, "end")
        self.telefone_entry.insert(0, novo)

    def formatar_cep(self, event):
        # Pega apenas os números digitados
        texto = ''.join(filter(str.isdigit, self.cep_entry.get()))

        # Limita a 8 dígitos
        texto = texto[:8]

        # Aplica a máscara 00000-000
        if len(texto) > 5:
            texto = f"{texto[:5]}-{texto[5:]}"

        # Atualiza o campo sem mover o cursor para o fim
        self.cep_entry.delete(0, 'end')
        self.cep_entry.insert(0, texto)
    
    def buscar_cep(self):
        """Busca endereço pelo CEP"""
        cep = self.cep_entry.get().strip().replace("-", "").replace(".", "")
        
        if not cep or len(cep) != 8:
            messagebox.showwarning("Aviso", "Digite um CEP válido com 8 dígitos!")
            return
        
        self.buscar_cep_btn.configure(state="disabled", text="⏳ Buscando...")
        self.cep_status.configure(text="Buscando...", text_color="yellow")
        
        def buscar():
            resultado = buscar_cep(cep)
            self.root.after(0, self.processar_cep, resultado)
        
        threading.Thread(target=buscar, daemon=True).start()
    
    def processar_cep(self, resultado):
        """Processa o resultado da busca do CEP"""
        if resultado:
            self.endereco_entry.delete(0, 'end')
            self.endereco_entry.insert(0, resultado.get('logradouro', ''))
            
            self.bairro_entry.delete(0, 'end')
            self.bairro_entry.insert(0, resultado.get('bairro', ''))
            
            self.cidade_entry.delete(0, 'end')
            self.cidade_entry.insert(0, resultado.get('cidade', ''))
            
            self.estado_combobox.set(resultado.get('estado', 'UF'))
            
            self.cep_status.configure(text="✓ CEP encontrado!", text_color="green")
            messagebox.showinfo("Sucesso", "Endereço preenchido automaticamente!")
            self.numero_entry.focus()
        else:
            self.cep_status.configure(text="✗ CEP não encontrado!", text_color="red")
            messagebox.showerror("Erro", "CEP não encontrado!")
        
        self.buscar_cep_btn.configure(state="normal", text="🔍 Buscar CEP")
    
    def cadastrar_aluno(self):
        """Cadastra um novo aluno"""
        nome = self.nome_entry.get().strip()
        cpf = self.cpf_entry.get().strip()
        data_nascimento = self.data_entry.get().strip()
        sexo = self.sexo_var.get()
        matricula = self.matricula_entry.get().strip()
        curso_nome = self.curso_combobox.get()
        email = self.email_entry.get().strip()
        telefone = self.telefone_entry.get().strip()
        status = self.status_var.get()
        cep = self.cep_entry.get().strip()
        endereco = self.endereco_entry.get().strip()
        numero = self.numero_entry.get().strip()
        complemento = self.complemento_entry.get().strip()
        bairro = self.bairro_entry.get().strip()
        cidade = self.cidade_entry.get().strip()
        estado = self.estado_combobox.get()
        
        # Validações
        if not nome or not matricula or curso_nome == "Selecione um curso" or not self.cursos:
            messagebox.showerror("Erro", "Nome, Matrícula e Curso são obrigatórios!")
            return
        
        # Buscar ID do curso
        curso_id = None
        for curso in self.cursos:
            if curso[1] == curso_nome:
                curso_id = curso[0]
                break
        
        if not curso_id:
            messagebox.showerror("Erro", "Curso inválido!")
            return
        
        # Validar CPF
        if cpf:
            cpf_limpo = re.sub(r'[^0-9]', '', cpf)
            if len(cpf_limpo) == 11 and not validar_cpf(cpf):
                messagebox.showerror("Erro", "CPF inválido!")
                return
        
        # Validar data de nascimento
        idade = 0
        if data_nascimento:
            if not validar_data(data_nascimento):
                messagebox.showerror("Erro", "Data de nascimento inválida!")
                return
            idade = calcular_idade(data_nascimento)
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO alunos (
                    nome, cpf, data_nascimento, idade, sexo, matricula, curso_id,
                    email, telefone, data_cadastro, status, cep, endereco,
                    numero, complemento, bairro, cidade, estado
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (nome, cpf, data_nascimento, idade, sexo, matricula, curso_id,
                  email, telefone, datetime.now().strftime("%d/%m/%Y %H:%M"),
                  status, cep, endereco, numero, complemento, bairro, cidade, estado))
            conn.commit()
            
            messagebox.showinfo("Sucesso", "✅ Aluno cadastrado com sucesso!")
            self.limpar_campos()
            self.listar_alunos()
            
        except sqlite3.IntegrityError as e:
            if "cpf" in str(e):
                messagebox.showerror("Erro", "❌ CPF já cadastrado!")
            elif "matricula" in str(e):
                messagebox.showerror("Erro", "❌ Matrícula já cadastrada!")
            else:
                messagebox.showerror("Erro", f"❌ Erro de integridade: {str(e)}")
        except Exception as e:
            messagebox.showerror("Erro", f"❌ Erro ao cadastrar: {str(e)}")
    
    def listar_alunos(self):
        """Lista todos os alunos na tabela"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT a.id, a.nome, a.cpf, a.idade, a.sexo, a.matricula, 
                       c.nome as curso, a.status
                FROM alunos a
                LEFT JOIN cursos c ON a.curso_id = c.id
                ORDER BY a.nome
            ''')
            alunos = cursor.fetchall()
            
            for i, aluno in enumerate(alunos):
                tag = 'even' if i % 2 == 0 else 'odd'
                status_tag = aluno[7] if aluno[7] in ['Ativo', 'Inativo', 'Trancado'] else ''
                self.tree.insert('', 'end', values=aluno, tags=(tag, status_tag))
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao listar alunos: {e}")
    
    def selecionar_aluno(self, event):
        """Seleciona um aluno para edição"""
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            self.aluno_selecionado = item['values'][0]
            self.id_label.configure(text=str(self.aluno_selecionado))
            
            # Buscar dados completos do aluno
            try:
                conn = self.db.get_conn()
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM alunos WHERE id=?", (self.aluno_selecionado,))
                aluno = cursor.fetchone()
                
                if aluno:
                    self.nome_entry.delete(0, 'end')
                    self.nome_entry.insert(0, aluno[1])
                    
                    self.cpf_entry.delete(0, 'end')
                    self.cpf_entry.insert(0, aluno[2] if aluno[2] else "")
                    
                    self.data_entry.delete(0, 'end')
                    self.data_entry.insert(0, aluno[3] if aluno[3] else "")
                    
                    self.sexo_var.set(aluno[4] if aluno[4] else "")
                    
                    self.matricula_entry.delete(0, 'end')
                    self.matricula_entry.insert(0, aluno[5])
                    
                    # Buscar nome do curso
                    curso_nome = "Selecione um curso"
                    for curso in self.cursos:
                        if curso[0] == aluno[6]:
                            curso_nome = curso[1]
                            break
                    self.curso_combobox.set(curso_nome)
                    
                    self.email_entry.delete(0, 'end')
                    self.email_entry.insert(0, aluno[8] if aluno[8] else "")
                    
                    self.telefone_entry.delete(0, 'end')
                    self.telefone_entry.insert(0, aluno[9] if aluno[9] else "")
                    
                    self.status_var.set(aluno[11])
                    
                    self.cep_entry.delete(0, 'end')
                    self.cep_entry.insert(0, aluno[12] if aluno[12] else "")
                    
                    self.endereco_entry.delete(0, 'end')
                    self.endereco_entry.insert(0, aluno[13] if aluno[13] else "")
                    
                    self.numero_entry.delete(0, 'end')
                    self.numero_entry.insert(0, aluno[14] if aluno[14] else "")
                    
                    self.complemento_entry.delete(0, 'end')
                    self.complemento_entry.insert(0, aluno[15] if aluno[15] else "")
                    
                    self.bairro_entry.delete(0, 'end')
                    self.bairro_entry.insert(0, aluno[16] if aluno[16] else "")
                    
                    self.cidade_entry.delete(0, 'end')
                    self.cidade_entry.insert(0, aluno[17] if aluno[17] else "")
                    
                    self.estado_combobox.set(aluno[18] if aluno[18] else "UF")
                    
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao carregar dados: {e}")
    
    def atualizar_aluno(self):
        """Atualiza os dados do aluno selecionado"""
        if not hasattr(self, 'aluno_selecionado'):
            messagebox.showwarning("Aviso", "Selecione um aluno para atualizar!")
            return
        
        nome = self.nome_entry.get().strip()
        cpf = self.cpf_entry.get().strip()
        data_nascimento = self.data_entry.get().strip()
        sexo = self.sexo_var.get()
        matricula = self.matricula_entry.get().strip()
        curso_nome = self.curso_combobox.get()
        email = self.email_entry.get().strip()
        telefone = self.telefone_entry.get().strip()
        status = self.status_var.get()
        cep = self.cep_entry.get().strip()
        endereco = self.endereco_entry.get().strip()
        numero = self.numero_entry.get().strip()
        complemento = self.complemento_entry.get().strip()
        bairro = self.bairro_entry.get().strip()
        cidade = self.cidade_entry.get().strip()
        estado = self.estado_combobox.get()
        
        if not nome or not matricula or curso_nome == "Selecione um curso":
            messagebox.showerror("Erro", "Nome, Matrícula e Curso são obrigatórios!")
            return
        
        # Buscar ID do curso
        curso_id = None
        for curso in self.cursos:
            if curso[1] == curso_nome:
                curso_id = curso[0]
                break
        
        # Validar CPF
        if cpf:
            cpf_limpo = re.sub(r'[^0-9]', '', cpf)
            if len(cpf_limpo) == 11 and not validar_cpf(cpf):
                messagebox.showerror("Erro", "CPF inválido!")
                return
        
        # Validar data de nascimento
        idade = 0
        if data_nascimento:
            if not validar_data(data_nascimento):
                messagebox.showerror("Erro", "Data de nascimento inválida!")
                return
            idade = calcular_idade(data_nascimento)
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE alunos 
                SET nome=?, cpf=?, data_nascimento=?, idade=?, sexo=?, matricula=?,
                    curso_id=?, email=?, telefone=?, status=?, cep=?, endereco=?,
                    numero=?, complemento=?, bairro=?, cidade=?, estado=?
                WHERE id=?
            ''', (nome, cpf, data_nascimento, idade, sexo, matricula, curso_id,
                  email, telefone, status, cep, endereco, numero, complemento,
                  bairro, cidade, estado, self.aluno_selecionado))
            conn.commit()
            
            messagebox.showinfo("Sucesso", "✅ Aluno atualizado com sucesso!")
            self.limpar_campos()
            self.listar_alunos()
            delattr(self, 'aluno_selecionado')
            
        except sqlite3.IntegrityError as e:
            if "cpf" in str(e):
                messagebox.showerror("Erro", "❌ CPF já cadastrado!")
            elif "matricula" in str(e):
                messagebox.showerror("Erro", "❌ Matrícula já cadastrada!")
            else:
                messagebox.showerror("Erro", f"❌ Erro de integridade: {str(e)}")
        except Exception as e:
            messagebox.showerror("Erro", f"❌ Erro ao atualizar: {str(e)}")
    
    def excluir_aluno(self):
        """Exclui o aluno selecionado"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecione um aluno para excluir!")
            return
        
        item = self.tree.item(selected[0])
        aluno_nome = item['values'][1]
        
        if messagebox.askyesno("Confirmar", 
            f"❓ Tem certeza que deseja excluir o aluno '{aluno_nome}'?\n\n"
            f"Esta ação não pode ser desfeita e todas as matrículas associadas "
            f"também serão excluídas!"):
            
            aluno_id = item['values'][0]
            
            try:
                conn = self.db.get_conn()
                cursor = conn.cursor()
                
                # Excluir matrículas associadas primeiro
                cursor.execute("DELETE FROM matriculas WHERE aluno_id=?", (aluno_id,))
                # Excluir aluno
                cursor.execute("DELETE FROM alunos WHERE id=?", (aluno_id,))
                conn.commit()
                
                messagebox.showinfo("Sucesso", "✅ Aluno excluído com sucesso!")
                self.limpar_campos()
                self.listar_alunos()
                
            except Exception as e:
                messagebox.showerror("Erro", f"❌ Erro ao excluir: {str(e)}")
    
    def ver_detalhes(self):
        """Exibe detalhes completos do aluno selecionado"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecione um aluno para ver detalhes!")
            return
        
        item = self.tree.item(selected[0])
        aluno_id = item['values'][0]
        
        # Buscar dados completos
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT a.*, c.nome as curso_nome 
                FROM alunos a
                LEFT JOIN cursos c ON a.curso_id = c.id
                WHERE a.id = ?
            """, (aluno_id,))
            aluno = cursor.fetchone()
            
            if not aluno:
                messagebox.showerror("Erro", "Aluno não encontrado!")
                return
            
            # Criar janela de detalhes
            detalhes_janela = ctk.CTkToplevel(self.root)
            detalhes_janela.title("📋 Detalhes do Aluno")
            detalhes_janela.geometry("550x650")
            
            # Centralizar
            detalhes_janela.update_idletasks()
            x = (detalhes_janela.winfo_screenwidth() // 2) - (275)
            y = (detalhes_janela.winfo_screenheight() // 2) - (325)
            detalhes_janela.geometry(f'+{x}+{y}')
            
            # Título
            ctk.CTkLabel(
                detalhes_janela,
                text=f"👤 {aluno[1]}",
                font=ctk.CTkFont(size=20, weight="bold")
            ).pack(pady=20)
            
            # Frame com scroll
            canvas = ctk.CTkCanvas(detalhes_janela)
            scrollbar = ctk.CTkScrollbar(detalhes_janela, orientation="vertical", command=canvas.yview)
            scrollable_frame = ctk.CTkFrame(canvas)
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            # Frame para informações
            info_frame = ctk.CTkFrame(scrollable_frame)
            info_frame.pack(fill="both", expand=True, padx=20, pady=10)
            
            # Informações
            infos = [
                ("📋 Matrícula", aluno[5]),
                ("📚 Curso", aluno[19] if len(aluno) > 19 else "Não informado"),
                ("🆔 CPF", aluno[2] if aluno[2] else "Não informado"),
                ("📅 Data Nascimento", aluno[3] if aluno[3] else "Não informado"),
                ("🎂 Idade", f"{aluno[4]} anos" if aluno[4] else "Não informado"),
                ("⚥ Sexo", aluno[5] if len(aluno) > 5 else "Não informado"),
                ("📧 Email", aluno[8] if aluno[8] else "Não informado"),
                ("📱 Telefone", aluno[9] if aluno[9] else "Não informado"),
                ("⚡ Status", aluno[11]),
                ("📅 Data Cadastro", aluno[10]),
                ("📮 CEP", aluno[12] if aluno[12] else "Não informado"),
                ("🏠 Endereço", f"{aluno[13]}, {aluno[14]} {aluno[15]}" if aluno[13] else "Não informado"),
                ("📍 Bairro", aluno[16] if aluno[16] else "Não informado"),
                ("🏙️ Cidade", aluno[17] if aluno[17] else "Não informado"),
                ("🗺️ Estado", aluno[18] if aluno[18] else "Não informado"),
            ]
            
            for label, valor in infos:
                frame_info = ctk.CTkFrame(info_frame, fg_color="transparent")
                frame_info.pack(fill="x", padx=20, pady=5)
                
                ctk.CTkLabel(
                    frame_info,
                    text=label,
                    font=ctk.CTkFont(size=12, weight="bold"),
                    width=130,
                    anchor="w"
                ).pack(side="left")
                
                # Cor diferente para status
                if label == "⚡ Status":
                    cor = {
                        "Ativo": "green",
                        "Inativo": "red",
                        "Trancado": "orange"
                    }.get(valor, "white")
                    
                    ctk.CTkLabel(
                        frame_info,
                        text=valor,
                        text_color=cor,
                        font=ctk.CTkFont(size=12, weight="bold"),
                        anchor="w"
                    ).pack(side="left", padx=(10, 0))
                else:
                    ctk.CTkLabel(
                        frame_info,
                        text=str(valor),
                        font=ctk.CTkFont(size=12),
                        anchor="w",
                        wraplength=300
                    ).pack(side="left", padx=(10, 0))
            
            # Empacotar canvas e scrollbar
            canvas.pack(side="left", fill="both", expand=True, padx=(20, 0), pady=10)
            scrollbar.pack(side="right", fill="y", pady=10)
            
            # Botão fechar
            ctk.CTkButton(
                detalhes_janela,
                text="FECHAR",
                command=detalhes_janela.destroy,
                height=40,
                width=200
            ).pack(pady=20)
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar detalhes: {e}")
    
    def pesquisar_alunos(self):
        """Pesquisa alunos por nome, CPF, matrícula ou curso"""
        termo = self.pesquisa_entry.get().strip()
        
        if not termo:
            self.listar_alunos()
            return
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT a.id, a.nome, a.cpf, a.idade, a.sexo, a.matricula, 
                       c.nome as curso, a.status
                FROM alunos a
                LEFT JOIN cursos c ON a.curso_id = c.id
                WHERE a.nome LIKE ? OR a.cpf LIKE ? OR a.matricula LIKE ? 
                   OR c.nome LIKE ? OR a.cidade LIKE ?
                ORDER BY a.nome
            """, (f'%{termo}%', f'%{termo}%', f'%{termo}%', f'%{termo}%', f'%{termo}%'))
            alunos = cursor.fetchall()
            
            for i, aluno in enumerate(alunos):
                tag = 'even' if i % 2 == 0 else 'odd'
                status_tag = aluno[7] if aluno[7] in ['Ativo', 'Inativo', 'Trancado'] else ''
                self.tree.insert('', 'end', values=aluno, tags=(tag, status_tag))
            
            if alunos:
                messagebox.showinfo("Resultado", f"🔎 Encontrados {len(alunos)} aluno(s)")
            else:
                messagebox.showinfo("Resultado", "❌ Nenhum aluno encontrado")
                
        except Exception as e:
            messagebox.showerror("Erro", f"Erro na pesquisa: {e}")
    
    def limpar_pesquisa(self):
        """Limpa o campo de pesquisa e recarrega a lista"""
        self.pesquisa_entry.delete(0, 'end')
        self.listar_alunos()
    
    def limpar_campos(self):
        """Limpa todos os campos do formulário"""
        self.id_label.configure(text="Novo")
        self.nome_entry.delete(0, 'end')
        self.cpf_entry.delete(0, 'end')
        self.cpf_status.configure(text="")
        self.data_entry.delete(0, 'end')
        self.data_status.configure(text="")
        self.sexo_var.set("")
        self.matricula_entry.delete(0, 'end')
        self.curso_combobox.set("Selecione um curso" if self.cursos else "Nenhum curso cadastrado")
        self.email_entry.delete(0, 'end')
        self.telefone_entry.delete(0, 'end')
        self.status_var.set("Ativo")
        self.cep_entry.delete(0, 'end')
        self.cep_status.configure(text="")
        self.endereco_entry.delete(0, 'end')
        self.numero_entry.delete(0, 'end')
        self.complemento_entry.delete(0, 'end')
        self.bairro_entry.delete(0, 'end')
        self.cidade_entry.delete(0, 'end')
        self.estado_combobox.set("UF")
        
        if hasattr(self, 'aluno_selecionado'):
            delattr(self, 'aluno_selecionado')