import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
import sqlite3
import re
import requests
import threading
from utils import formatar_cpf, validar_cpf, formatar_data, validar_data, calcular_idade, buscar_cep

class CadastroProfessores:
    def __init__(self, parent, db):
        self.parent = parent
        self.db = db
        self.root = parent
        
        # Configurar tamanho da janela
        self.root.geometry("1200x800")
        
        # Botão voltar
        self.criar_botao_voltar()
        
        # Variável para controle de edição
        self.professor_selecionado = None
        
        self.criar_interface()
        self.listar_professores()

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
        # Frame principal - sem altura fixa para expandir totalmente
        self.main_frame = ctk.CTkFrame(self.root)
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Título
        titulo = ctk.CTkLabel(
            self.main_frame,
            text="👨‍🏫 CADASTRO DE PROFESSORES",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        titulo.pack(pady=20)
        
        # Frame do formulário COM SCROLL
        self.form_scroll_frame = ctk.CTkScrollableFrame(self.main_frame, height=800)
        self.form_scroll_frame.pack(fill="x", padx=20, pady=10)
        
        self.criar_formulario()
        
        # Tabela de professores - FORA DO SCROLL, abaixo do formulário
        self.criar_tabela()
    
    def criar_formulario(self):
        """Cria o formulário de cadastro de professores"""
        
        # ID do professor (automático)
        ctk.CTkLabel(
            self.form_scroll_frame,
            text="ID do Professor (Automático)",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.id_label = ctk.CTkLabel(
            self.form_scroll_frame,
            text="Novo",
            font=ctk.CTkFont(size=14),
            fg_color="#8e44ad",
            corner_radius=5,
            width=100,
            height=30
        )
        self.id_label.pack(anchor="w", padx=20, pady=(0, 10))
        
        # Nome
        ctk.CTkLabel(
            self.form_scroll_frame,
            text="👤 Nome Completo *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.nome_entry = ctk.CTkEntry(
            self.form_scroll_frame,
            placeholder_text="Digite o nome completo do professor",
            height=40,
            width=500
        )
        self.nome_entry.pack(anchor="w", padx=20, pady=(2, 10))
        
        # Linha: CPF e Data Nascimento
        row_frame1 = ctk.CTkFrame(self.form_scroll_frame, fg_color="transparent")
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
            self.form_scroll_frame,
            text="⚥ Sexo",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.sexo_var = ctk.StringVar(value="")
        sexo_options = ctk.CTkSegmentedButton(
            self.form_scroll_frame,
            values=["Masculino", "Feminino", "Outro"],
            variable=self.sexo_var,
            height=40
        )
        sexo_options.pack(anchor="w", padx=20, pady=(2, 10))
        
        # Linha: Email e Telefone
        row_frame2 = ctk.CTkFrame(self.form_scroll_frame, fg_color="transparent")
        row_frame2.pack(anchor="w", padx=20, pady=5, fill="x")
        
        # Email
        email_frame = ctk.CTkFrame(row_frame2, fg_color="transparent")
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
        telefone_frame = ctk.CTkFrame(row_frame2, fg_color="transparent")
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
        
        # Especialidade
        ctk.CTkLabel(
            self.form_scroll_frame,
            text="🎓 Especialidade",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.especialidade_entry = ctk.CTkEntry(
            self.form_scroll_frame,
            placeholder_text="Ex: Engenharia de Software, Banco de Dados...",
            height=40,
            width=500
        )
        self.especialidade_entry.pack(anchor="w", padx=20, pady=(2, 10))
        
        # Data Contratação
        ctk.CTkLabel(
            self.form_scroll_frame,
            text="📅 Data de Contratação",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.contratacao_entry = ctk.CTkEntry(
            self.form_scroll_frame,
            placeholder_text="DD/MM/AAAA",
            height=40,
            width=150
        )
        self.contratacao_entry.pack(anchor="w", padx=20, pady=(2, 10))
        self.contratacao_entry.insert(0, datetime.now().strftime("%d/%m/%Y"))
        self.contratacao_entry.bind('<KeyRelease>', self.formatar_data_contratacao)
        
        self.contratacao_status = ctk.CTkLabel(
            self.form_scroll_frame,
            text="",
            font=ctk.CTkFont(size=10)
        )
        self.contratacao_status.pack(anchor="w", padx=20, pady=(2, 0))
        
        # Status
        ctk.CTkLabel(
            self.form_scroll_frame,
            text="⚡ Status",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.status_var = ctk.StringVar(value="Ativo")
        status_options = ctk.CTkSegmentedButton(
            self.form_scroll_frame,
            values=["Ativo", "Inativo", "Afastado"],
            variable=self.status_var,
            height=40
        )
        status_options.pack(anchor="w", padx=20, pady=(2, 10))
        
        # ========== CEP e ENDEREÇO ==========
        
        # CEP
        cep_frame = ctk.CTkFrame(self.form_scroll_frame, fg_color="transparent")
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
            self.form_scroll_frame,
            text="🏠 Logradouro",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.endereco_entry = ctk.CTkEntry(
            self.form_scroll_frame,
            placeholder_text="Logradouro",
            height=40
        )
        self.endereco_entry.pack(anchor="w", padx=20, pady=(2, 10), fill="x")
        
        # Linha: Número e Complemento
        row_frame3 = ctk.CTkFrame(self.form_scroll_frame, fg_color="transparent")
        row_frame3.pack(anchor="w", padx=20, pady=5, fill="x")
        
        # Número
        numero_frame = ctk.CTkFrame(row_frame3, fg_color="transparent")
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
        complemento_frame = ctk.CTkFrame(row_frame3, fg_color="transparent")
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
            self.form_scroll_frame,
            text="📍 Bairro",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.bairro_entry = ctk.CTkEntry(
            self.form_scroll_frame,
            placeholder_text="Bairro",
            height=40
        )
        self.bairro_entry.pack(anchor="w", padx=20, pady=(2, 10), fill="x")
        
        # Linha: Cidade e Estado
        row_frame4 = ctk.CTkFrame(self.form_scroll_frame, fg_color="transparent")
        row_frame4.pack(anchor="w", padx=20, pady=5, fill="x")
        
        # Cidade
        cidade_frame = ctk.CTkFrame(row_frame4, fg_color="transparent")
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
        estado_frame = ctk.CTkFrame(row_frame4, fg_color="transparent")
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
        btn_frame = ctk.CTkFrame(self.form_scroll_frame, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(
            btn_frame,
            text="💾 CADASTRAR",
            command=self.cadastrar_professor,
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
            command=self.atualizar_professor,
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
            text="🔍 PESQUISAR PROFESSORES",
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
            command=self.pesquisar_professores,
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
    
    def criar_tabela(self):
        """Cria a tabela de professores - FORA DO SCROLL"""
        frame_tabela = ctk.CTkFrame(self.main_frame)
        frame_tabela.pack(fill="both", expand=True, padx=20, pady=10)
        
        ctk.CTkLabel(
            frame_tabela,
            text="📋 LISTA DE PROFESSORES CADASTRADOS",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=10)
        
        tree_frame = ctk.CTkFrame(frame_tabela)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=('ID', 'Nome', 'CPF', 'Idade', 'Sexo', 'Especialidade', 'Status', 'Cidade/UF'),
            show='headings',
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set,
            height=8
        )
        
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)
        
        colunas = {
            'ID': 50,
            'Nome': 250,
            'CPF': 120,
            'Idade': 50,
            'Sexo': 80,
            'Especialidade': 200,
            'Status': 80,
            'Cidade/UF': 120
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
            command=self.editar_professor,
            height=35,
            width=100,
            fg_color="#3498db"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            acao_frame,
            text="❌ EXCLUIR",
            command=self.excluir_professor,
            height=35,
            width=100,
            fg_color="#e74c3c"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            acao_frame,
            text="📊 DETALHES",
            command=self.ver_detalhes,
            height=35,
            width=100,
            fg_color="#f39c12"
        ).pack(side="left", padx=5)
        
        self.tree.bind('<ButtonRelease-1>', self.selecionar_professor)
    
    def listar_professores(self):
        """Lista todos os professores na tabela"""
        # Verificar se o tree existe
        if not hasattr(self, 'tree'):
            return
            
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, nome, cpf, idade, sexo, especialidade, status, 
                       cidade || '/' || estado as cidade_uf
                FROM professores 
                ORDER BY nome
            """)
            professores = cursor.fetchall()
            
            for i, prof in enumerate(professores):
                tag = 'even' if i % 2 == 0 else 'odd'
                self.tree.insert('', 'end', values=prof, tags=(tag,))
        except Exception as e:
            pass  # Não mostrar erro se a tabela ainda não existir
    
    # ========== MÉTODOS DE FORMATAÇÃO ==========
    def formatar_cpf(self, event=None):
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
        
        if len(cpf.replace('.', '').replace('-', '')) == 11:
            if validar_cpf(cpf):
                self.cpf_status.configure(text="✓ CPF válido", text_color="green")
            else:
                self.cpf_status.configure(text="✗ CPF inválido", text_color="red")
        else:
            self.cpf_status.configure(text="")
    
    def formatar_data(self, event=None):
        data = re.sub(r'[^0-9]', '', self.data_entry.get())
        if len(data) > 8:
            data = data[:8]
        
        if len(data) > 4:
            data = f"{data[:2]}/{data[2:4]}/{data[4:]}"
        elif len(data) > 2:
            data = f"{data[:2]}/{data[2:]}"
        
        self.data_entry.delete(0, 'end')
        self.data_entry.insert(0, data)
        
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
        texto = ''.join(filter(str.isdigit, self.cep_entry.get()))
        texto = texto[:8]
        if len(texto) > 5:
            texto = f"{texto[:5]}-{texto[5:]}"
        self.cep_entry.delete(0, 'end')
        self.cep_entry.insert(0, texto)
    
    def formatar_data_contratacao(self, event=None):
        data = re.sub(r'[^0-9]', '', self.contratacao_entry.get())
        if len(data) > 8:
            data = data[:8]
        
        if len(data) > 4:
            data = f"{data[:2]}/{data[2:4]}/{data[4:]}"
        elif len(data) > 2:
            data = f"{data[:2]}/{data[2:]}"
        
        self.contratacao_entry.delete(0, 'end')
        self.contratacao_entry.insert(0, data)
        
        if len(data.replace('/', '')) == 8:
            if validar_data(data):
                self.contratacao_status.configure(text="✓ Data válida", text_color="green")
            else:
                self.contratacao_status.configure(text="✗ Data inválida", text_color="red")
        else:
            self.contratacao_status.configure(text="")
    
    # ========== MÉTODOS DE BUSCA CEP ==========
    def buscar_cep(self):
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
    
    # ========== MÉTODOS PRINCIPAIS ==========
    def cadastrar_professor(self):
        nome = self.nome_entry.get().strip()
        cpf = self.cpf_entry.get().strip()
        data_nascimento = self.data_entry.get().strip()
        sexo = self.sexo_var.get()
        email = self.email_entry.get().strip()
        telefone = self.telefone_entry.get().strip()
        especialidade = self.especialidade_entry.get().strip()
        data_contratacao = self.contratacao_entry.get().strip()
        status = self.status_var.get()
        
        cep = self.cep_entry.get().strip()
        endereco = self.endereco_entry.get().strip()
        numero = self.numero_entry.get().strip()
        complemento = self.complemento_entry.get().strip()
        bairro = self.bairro_entry.get().strip()
        cidade = self.cidade_entry.get().strip()
        estado = self.estado_combobox.get()
        
        if not nome:
            messagebox.showerror("Erro", "Nome é obrigatório!")
            return
        
        if cpf:
            cpf_limpo = re.sub(r'[^0-9]', '', cpf)
            if len(cpf_limpo) == 11 and not validar_cpf(cpf):
                messagebox.showerror("Erro", "CPF inválido!")
                return
        
        idade = 0
        if data_nascimento:
            if not validar_data(data_nascimento):
                messagebox.showerror("Erro", "Data de nascimento inválida!")
                return
            idade = calcular_idade(data_nascimento)
        
        if data_contratacao and not validar_data(data_contratacao):
            messagebox.showerror("Erro", "Data de contratação inválida!")
            return
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO professores (
                    nome, cpf, data_nascimento, idade, sexo, email, telefone,
                    especialidade, data_contratacao, status, data_cadastro,
                    cep, endereco, numero, complemento, bairro, cidade, estado
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (nome, cpf, data_nascimento, idade, sexo, email, telefone,
                  especialidade, data_contratacao, status, datetime.now().strftime("%d/%m/%Y %H:%M"),
                  cep, endereco, numero, complemento, bairro, cidade, estado))
            conn.commit()
            
            messagebox.showinfo("Sucesso", "Professor cadastrado com sucesso!")
            self.limpar_campos()
            self.listar_professores()
            
        except sqlite3.IntegrityError:
            messagebox.showerror("Erro", "CPF já cadastrado!")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao cadastrar: {str(e)}")
    
    def selecionar_professor(self, event):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            self.professor_selecionado = item['values'][0]
            self.id_label.configure(text=str(self.professor_selecionado))
            
            try:
                conn = self.db.get_conn()
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM professores WHERE id=?", (self.professor_selecionado,))
                professor = cursor.fetchone()
                
                if professor:
                    self.nome_entry.delete(0, 'end')
                    self.nome_entry.insert(0, professor[1])
                    
                    self.cpf_entry.delete(0, 'end')
                    self.cpf_entry.insert(0, professor[2] if professor[2] else "")
                    
                    self.data_entry.delete(0, 'end')
                    self.data_entry.insert(0, professor[3] if professor[3] else "")
                    
                    self.sexo_var.set(professor[5] if professor[5] else "")
                    
                    self.email_entry.delete(0, 'end')
                    self.email_entry.insert(0, professor[6] if professor[6] else "")
                    
                    self.telefone_entry.delete(0, 'end')
                    self.telefone_entry.insert(0, professor[7] if professor[7] else "")
                    
                    self.especialidade_entry.delete(0, 'end')
                    self.especialidade_entry.insert(0, professor[8] if professor[8] else "")
                    
                    self.contratacao_entry.delete(0, 'end')
                    self.contratacao_entry.insert(0, professor[9] if professor[9] else "")
                    
                    self.status_var.set(professor[10] if professor[10] else "Ativo")
                    
                    self.cep_entry.delete(0, 'end')
                    self.cep_entry.insert(0, professor[13] if len(professor) > 13 and professor[13] else "")
                    
                    self.endereco_entry.delete(0, 'end')
                    self.endereco_entry.insert(0, professor[14] if len(professor) > 14 and professor[14] else "")
                    
                    self.numero_entry.delete(0, 'end')
                    self.numero_entry.insert(0, professor[15] if len(professor) > 15 and professor[15] else "")
                    
                    self.complemento_entry.delete(0, 'end')
                    self.complemento_entry.insert(0, professor[16] if len(professor) > 16 and professor[16] else "")
                    
                    self.bairro_entry.delete(0, 'end')
                    self.bairro_entry.insert(0, professor[17] if len(professor) > 17 and professor[17] else "")
                    
                    self.cidade_entry.delete(0, 'end')
                    self.cidade_entry.insert(0, professor[18] if len(professor) > 18 and professor[18] else "")
                    
                    self.estado_combobox.set(professor[19] if len(professor) > 19 and professor[19] else "UF")
                    
            except Exception as e:
                pass
    
    def editar_professor(self):
        if not self.professor_selecionado:
            messagebox.showwarning("Aviso", "Selecione um professor para editar!")
            return
        
        nome = self.nome_entry.get().strip()
        cpf = self.cpf_entry.get().strip()
        data_nascimento = self.data_entry.get().strip()
        sexo = self.sexo_var.get()
        email = self.email_entry.get().strip()
        telefone = self.telefone_entry.get().strip()
        especialidade = self.especialidade_entry.get().strip()
        data_contratacao = self.contratacao_entry.get().strip()
        status = self.status_var.get()
        
        cep = self.cep_entry.get().strip()
        endereco = self.endereco_entry.get().strip()
        numero = self.numero_entry.get().strip()
        complemento = self.complemento_entry.get().strip()
        bairro = self.bairro_entry.get().strip()
        cidade = self.cidade_entry.get().strip()
        estado = self.estado_combobox.get()
        
        if not nome:
            messagebox.showerror("Erro", "Nome é obrigatório!")
            return
        
        idade = 0
        if data_nascimento and validar_data(data_nascimento):
            idade = calcular_idade(data_nascimento)
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE professores 
                SET nome=?, cpf=?, data_nascimento=?, idade=?, sexo=?, email=?,
                    telefone=?, especialidade=?, data_contratacao=?, status=?,
                    cep=?, endereco=?, numero=?, complemento=?, bairro=?, cidade=?, estado=?
                WHERE id=?
            ''', (nome, cpf, data_nascimento, idade, sexo, email, telefone,
                  especialidade, data_contratacao, status,
                  cep, endereco, numero, complemento, bairro, cidade, estado,
                  self.professor_selecionado))
            conn.commit()
            
            messagebox.showinfo("Sucesso", "Professor atualizado com sucesso!")
            self.limpar_campos()
            self.listar_professores()
            self.professor_selecionado = None
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao atualizar: {str(e)}")
    
    def excluir_professor(self):
        if not self.professor_selecionado:
            selected = self.tree.selection()
            if not selected:
                messagebox.showwarning("Aviso", "Selecione um professor para excluir!")
                return
            item = self.tree.item(selected[0])
            self.professor_selecionado = item['values'][0]
        
        if messagebox.askyesno("Confirmar", "Tem certeza que deseja excluir este professor?"):
            try:
                conn = self.db.get_conn()
                cursor = conn.cursor()
                cursor.execute("DELETE FROM professores WHERE id=?", (self.professor_selecionado,))
                conn.commit()
                
                messagebox.showinfo("Sucesso", "Professor excluído com sucesso!")
                self.limpar_campos()
                self.listar_professores()
                self.professor_selecionado = None
                
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao excluir: {str(e)}")
    
    def ver_detalhes(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecione um professor para ver detalhes!")
            return
        
        item = self.tree.item(selected[0])
        professor_id = item['values'][0]
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM professores WHERE id=?", (professor_id,))
            professor = cursor.fetchone()
            
            if not professor:
                messagebox.showerror("Erro", "Professor não encontrado!")
                return
            
            detalhes_janela = ctk.CTkToplevel(self.root)
            detalhes_janela.title("📋 Detalhes do Professor")
            detalhes_janela.geometry("550x650")
            
            detalhes_janela.update_idletasks()
            x = (detalhes_janela.winfo_screenwidth() // 2) - (275)
            y = (detalhes_janela.winfo_screenheight() // 2) - (325)
            detalhes_janela.geometry(f'+{x}+{y}')
            
            ctk.CTkLabel(
                detalhes_janela,
                text=f"👨‍🏫 {professor[1]}",
                font=ctk.CTkFont(size=20, weight="bold")
            ).pack(pady=20)
            
            canvas = ctk.CTkCanvas(detalhes_janela)
            scrollbar = ctk.CTkScrollbar(detalhes_janela, orientation="vertical", command=canvas.yview)
            scrollable_frame = ctk.CTkFrame(canvas)
            
            scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            info_frame = ctk.CTkFrame(scrollable_frame)
            info_frame.pack(fill="both", expand=True, padx=20, pady=10)
            
            endereco_completo = f"{professor[14]}, {professor[15]}"
            if professor[16]:
                endereco_completo += f" - {professor[16]}"
            
            infos = [
                ("🆔 CPF", professor[2] if professor[2] else "Não informado"),
                ("📅 Data Nascimento", professor[3] if professor[3] else "Não informado"),
                ("🎂 Idade", f"{professor[4]} anos" if professor[4] else "Não informado"),
                ("⚥ Sexo", professor[5] if professor[5] else "Não informado"),
                ("📧 Email", professor[6] if professor[6] else "Não informado"),
                ("📱 Telefone", professor[7] if professor[7] else "Não informado"),
                ("🎓 Especialidade", professor[8] if professor[8] else "Não informado"),
                ("📅 Data Contratação", professor[9] if professor[9] else "Não informado"),
                ("⚡ Status", professor[10]),
                ("📮 CEP", professor[13] if len(professor) > 13 and professor[13] else "Não informado"),
                ("🏠 Endereço", endereco_completo if professor[14] else "Não informado"),
                ("📍 Bairro", professor[17] if len(professor) > 17 and professor[17] else "Não informado"),
                ("🏙️ Cidade", professor[18] if len(professor) > 18 and professor[18] else "Não informado"),
                ("🗺️ Estado", professor[19] if len(professor) > 19 and professor[19] else "Não informado"),
            ]
            
            for label, valor in infos:
                frame_info = ctk.CTkFrame(info_frame, fg_color="transparent")
                frame_info.pack(fill="x", padx=20, pady=5)
                
                ctk.CTkLabel(
                    frame_info,
                    text=label,
                    font=ctk.CTkFont(size=12, weight="bold"),
                    width=140,
                    anchor="w"
                ).pack(side="left")
                
                if label == "⚡ Status":
                    cor = {"Ativo": "green", "Inativo": "red", "Afastado": "orange"}.get(valor, "white")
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
            
            canvas.pack(side="left", fill="both", expand=True, padx=(20, 0), pady=10)
            scrollbar.pack(side="right", fill="y", pady=10)
            
            ctk.CTkButton(
                detalhes_janela,
                text="FECHAR",
                command=detalhes_janela.destroy,
                height=40,
                width=200
            ).pack(pady=20)
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar detalhes: {e}")

    def pesquisar_professores(self):
        """Pesquisa professores por nome, CPF, matrícula ou curso"""
        termo = self.pesquisa_entry.get().strip()
        
        if not termo:
            self.listar_professores()
            return
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT a.id, a.nome, a.cpf, a.idade, a.sexo, a.matricula, 
                       c.nome as curso, a.status
                FROM professores a
                LEFT JOIN cursos c ON a.curso_id = c.id
                WHERE a.nome LIKE ? OR a.cpf LIKE ? OR a.matricula LIKE ? 
                   OR c.nome LIKE ? OR a.cidade LIKE ?
                ORDER BY a.nome
            """, (f'%{termo}%', f'%{termo}%', f'%{termo}%', f'%{termo}%', f'%{termo}%'))
            professores = cursor.fetchall()
            
            for i, professores in enumerate(professores):
                tag = 'even' if i % 2 == 0 else 'odd'
                status_tag = professores[7] if professores[7] in ['Ativo', 'Inativo', 'Trancado'] else ''
                self.tree.insert('', 'end', values=professores, tags=(tag, status_tag))
            
            if professores:
                messagebox.showinfo("Resultado", f"🔎 Encontrados {len(professores)} professores(s)")
            else:
                messagebox.showinfo("Resultado", "❌ Nenhum professores encontrado")
                
        except Exception as e:
            messagebox.showerror("Erro", f"Erro na pesquisa: {e}")

    def limpar_pesquisa(self):
        """Limpa o campo de pesquisa e recarrega a lista"""
        self.pesquisa_entry.delete(0, 'end')
        self.listar_professores()
    
    def limpar_campos(self):
        self.id_label.configure(text="Novo")
        self.nome_entry.delete(0, 'end')
        self.cpf_entry.delete(0, 'end')
        self.cpf_status.configure(text="")
        self.data_entry.delete(0, 'end')
        self.data_status.configure(text="")
        self.sexo_var.set("")
        self.email_entry.delete(0, 'end')
        self.telefone_entry.delete(0, 'end')
        self.especialidade_entry.delete(0, 'end')
        self.contratacao_entry.delete(0, 'end')
        self.contratacao_entry.insert(0, datetime.now().strftime("%d/%m/%Y"))
        self.contratacao_status.configure(text="")
        self.status_var.set("Ativo")
        
        self.cep_entry.delete(0, 'end')
        self.cep_status.configure(text="")
        self.endereco_entry.delete(0, 'end')
        self.numero_entry.delete(0, 'end')
        self.complemento_entry.delete(0, 'end')
        self.bairro_entry.delete(0, 'end')
        self.cidade_entry.delete(0, 'end')
        self.estado_combobox.set("UF")
        
        self.professor_selecionado = None