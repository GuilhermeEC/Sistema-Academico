import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
import sqlite3

class CadastroTurmas:
    def __init__(self, parent, db):
        self.parent = parent
        self.db = db
        self.root = parent
        
        # Configurar tamanho da janela
        self.root.geometry("1300x900")
        
        # Botão voltar
        self.criar_botao_voltar()
        
        # Variável para controle de edição
        self.turma_selecionada = None
        
        # Carregar dados
        self.carregar_cursos()
        self.carregar_disciplinas()
        self.carregar_professores()
        
        self.criar_interface()
        self.listar_turmas()
    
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
    
    def carregar_disciplinas(self):
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT d.id, d.nome, c.nome as curso, d.curso_id
                FROM disciplinas d
                LEFT JOIN cursos c ON d.curso_id = c.id
                ORDER BY d.nome
            """)
            self.disciplinas = cursor.fetchall()
        except:
            self.disciplinas = []
    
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
        self.main_frame = ctk.CTkFrame(self.root)
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Título
        titulo = ctk.CTkLabel(
            self.main_frame,
            text="🏫 CADASTRO DE TURMAS",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        titulo.pack(pady=20)
        
        # Frame do formulário COM SCROLL
        self.form_scroll_frame = ctk.CTkScrollableFrame(self.main_frame, height=550)
        self.form_scroll_frame.pack(fill="x", padx=20, pady=10)
        
        self.criar_formulario()
        
        # Tabela de turmas - FORA DO SCROLL
        self.criar_tabela()
    
    def criar_formulario(self):
        """Cria o formulário de cadastro de turmas"""
        
        # ID da turma (automático)
        ctk.CTkLabel(
            self.form_scroll_frame,
            text="ID da Turma (Automático)",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.id_label = ctk.CTkLabel(
            self.form_scroll_frame,
            text="Novo",
            font=ctk.CTkFont(size=14),
            fg_color="#16a085",
            corner_radius=5,
            width=100,
            height=30
        )
        self.id_label.pack(anchor="w", padx=20, pady=(0, 10))
        
        # Curso
        ctk.CTkLabel(
            self.form_scroll_frame,
            text="📚 Curso *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.curso_combobox = ctk.CTkComboBox(
            self.form_scroll_frame,
            values=[f"{curso[1]}" for curso in self.cursos],
            height=40,
            width=500,
            state="readonly",
            command=self.atualizar_disciplinas_por_curso
        )
        if self.cursos:
            self.curso_combobox.set("Selecione um curso")
        else:
            self.curso_combobox.set("Nenhum curso cadastrado")
        self.curso_combobox.pack(anchor="w", padx=20, pady=(2, 10))
        
        # Disciplina
        ctk.CTkLabel(
            self.form_scroll_frame,
            text="📖 Disciplina *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.disciplina_combobox = ctk.CTkComboBox(
            self.form_scroll_frame,
            values=[f"{disc[1]}" for disc in self.disciplinas],
            height=40,
            width=500,
            state="readonly"
        )
        if self.disciplinas:
            self.disciplina_combobox.set("Selecione uma disciplina")
        else:
            self.disciplina_combobox.set("Nenhuma disciplina cadastrada")
        self.disciplina_combobox.pack(anchor="w", padx=20, pady=(2, 10))
        
        # Professor
        ctk.CTkLabel(
            self.form_scroll_frame,
            text="👨‍🏫 Professor *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.professor_combobox = ctk.CTkComboBox(
            self.form_scroll_frame,
            values=[f"{prof[1]}" for prof in self.professores],
            height=40,
            width=500,
            state="readonly"
        )
        if self.professores:
            self.professor_combobox.set("Selecione um professor")
        else:
            self.professor_combobox.set("Nenhum professor cadastrado")
        self.professor_combobox.pack(anchor="w", padx=20, pady=(2, 10))
        
        # Linha: Dia da Semana e Turno
        row_frame1 = ctk.CTkFrame(self.form_scroll_frame, fg_color="transparent")
        row_frame1.pack(anchor="w", padx=20, pady=5, fill="x")
        
        # Dia da Semana
        dias_frame = ctk.CTkFrame(row_frame1, fg_color="transparent")
        dias_frame.pack(side="left", padx=(0, 10), fill="x", expand=True)
        
        ctk.CTkLabel(
            dias_frame,
            text="📅 Dia da Semana *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
        
        self.dias_semana = ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado"]
        self.dia_combobox = ctk.CTkComboBox(
            dias_frame,
            values=self.dias_semana,
            height=40,
            state="readonly"
        )
        self.dia_combobox.set("Selecione o dia")
        self.dia_combobox.pack(fill="x", pady=(2, 0))
        
        # Turno
        turno_frame = ctk.CTkFrame(row_frame1, fg_color="transparent")
        turno_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(
            turno_frame,
            text="⏰ Turno *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
        
        self.turno_var = ctk.StringVar(value="")
        turno_options = ctk.CTkSegmentedButton(
            turno_frame,
            values=["Matutino", "Vespertino", "Noturno"],
            variable=self.turno_var,
            height=40
        )
        turno_options.pack(fill="x", pady=(2, 0))
        
        # Linha: Nº Vagas e Nº Matriculados
        row_frame2 = ctk.CTkFrame(self.form_scroll_frame, fg_color="transparent")
        row_frame2.pack(anchor="w", padx=20, pady=5, fill="x")
        
        # Nº Vagas
        vagas_frame = ctk.CTkFrame(row_frame2, fg_color="transparent")
        vagas_frame.pack(side="left", padx=(0, 10), fill="x", expand=True)
        
        ctk.CTkLabel(
            vagas_frame,
            text="🎯 Número de Vagas *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
        
        self.vagas_entry = ctk.CTkEntry(
            vagas_frame,
            placeholder_text="Ex: 30",
            height=40
        )
        self.vagas_entry.pack(fill="x", pady=(2, 0))
        self.vagas_entry.bind('<KeyRelease>', self.formatar_vagas)
        
        # Nº Matriculados (automático)
        matriculados_frame = ctk.CTkFrame(row_frame2, fg_color="transparent")
        matriculados_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(
            matriculados_frame,
            text="👥 Matriculados (Automático)",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
        
        self.matriculados_label = ctk.CTkLabel(
            matriculados_frame,
            text="0",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#2b5e8c",
            corner_radius=5,
            height=40
        )
        self.matriculados_label.pack(fill="x", pady=(2, 0))
        
        # Valor Mensalidade
        ctk.CTkLabel(
            self.form_scroll_frame,
            text="💰 Valor da Mensalidade *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.valor_entry = ctk.CTkEntry(
            self.form_scroll_frame,
            placeholder_text="R$ 0,00",
            height=40,
            width=200
        )
        self.valor_entry.pack(anchor="w", padx=20, pady=(2, 10))
        self.valor_entry.bind('<KeyRelease>', self.formatar_valor)
        
        # Status
        ctk.CTkLabel(
            self.form_scroll_frame,
            text="⚡ Status",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.status_var = ctk.StringVar(value="Ativa")
        status_options = ctk.CTkSegmentedButton(
            self.form_scroll_frame,
            values=["Ativa", "Inativa", "Concluída"],
            variable=self.status_var,
            height=40
        )
        status_options.pack(anchor="w", padx=20, pady=(2, 10))
        
        # Botões
        btn_frame = ctk.CTkFrame(self.form_scroll_frame, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(
            btn_frame,
            text="💾 CADASTRAR TURMA",
            command=self.cadastrar_turma,
            height=45,
            width=180,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#16a085"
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
            command=self.atualizar_turma,
            height=45,
            width=150,
            fg_color="#3498db"
        ).pack(side="left", padx=5)
    
    def atualizar_disciplinas_por_curso(self, choice):
        """Atualiza a lista de disciplinas baseado no curso selecionado"""
        curso_nome = self.curso_combobox.get()
        
        # Buscar ID do curso
        curso_id = None
        for curso in self.cursos:
            if curso[1] == curso_nome:
                curso_id = curso[0]
                break
        
        if curso_id:
            try:
                # Filtrar disciplinas pelo curso
                disciplinas_filtradas = [f"{disc[1]}" for disc in self.disciplinas if disc[3] == curso_id]
                
                if disciplinas_filtradas:
                    self.disciplina_combobox.configure(values=disciplinas_filtradas)
                    self.disciplina_combobox.set("Selecione uma disciplina")
                else:
                    self.disciplina_combobox.configure(values=["Nenhuma disciplina para este curso"])
                    self.disciplina_combobox.set("Nenhuma disciplina para este curso")
            except:
                pass
    
    def verificar_turma_repetida(self, disciplina_id, professor_id, dia_semana, turno, turma_id=None):
        """Verifica se já existe uma turma com os mesmos dados"""
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            
            query = """
                SELECT COUNT(*) FROM turmas 
                WHERE disciplina_id = ? 
                AND professor_id = ? 
                AND dia_semana = ? 
                AND turno = ?
                AND status != 'Concluída'
            """
            params = [disciplina_id, professor_id, dia_semana, turno]
            
            if turma_id:
                query += " AND id != ?"
                params.append(turma_id)
            
            cursor.execute(query, params)
            count = cursor.fetchone()[0]
            
            return count > 0
        except Exception as e:
            return False
    
    def criar_tabela(self):
        """Cria a tabela de turmas"""
        frame_tabela = ctk.CTkFrame(self.main_frame)
        frame_tabela.pack(fill="both", expand=True, padx=20, pady=10)
        
        ctk.CTkLabel(
            frame_tabela,
            text="📋 LISTA DE TURMAS CADASTRADAS",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=10)
        
        tree_frame = ctk.CTkFrame(frame_tabela)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=('ID', 'Curso', 'Disciplina', 'Professor', 'Dia', 'Turno', 'Vagas', 'Matriculados', 'Mensalidade', 'Status'),
            show='headings',
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set,
            height=8
        )
        
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)
        
        colunas = {
            'ID': 50,
            'Curso': 180,
            'Disciplina': 180,
            'Professor': 180,
            'Dia': 120,
            'Turno': 100,
            'Vagas': 70,
            'Matriculados': 100,
            'Mensalidade': 100,
            'Status': 80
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
            command=self.editar_turma,
            height=35,
            width=100,
            fg_color="#3498db"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            acao_frame,
            text="❌ EXCLUIR",
            command=self.excluir_turma,
            height=35,
            width=100,
            fg_color="#e74c3c"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            acao_frame,
            text="📊 VER DETALHES",
            command=self.ver_detalhes,
            height=35,
            width=120,
            fg_color="#f39c12"
        ).pack(side="left", padx=5)
        
        self.tree.bind('<ButtonRelease-1>', self.selecionar_turma)
    
    def listar_turmas(self):
        """Lista todas as turmas na tabela"""
        if not hasattr(self, 'tree'):
            return
            
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT t.id, c.nome as curso, d.nome as disciplina, p.nome as professor,
                       t.dia_semana, t.turno, t.n_vagas, t.n_matriculados, 
                       t.valor_mensalidade, t.status
                FROM turmas t
                LEFT JOIN cursos c ON t.curso_id = c.id
                LEFT JOIN disciplinas d ON t.disciplina_id = d.id
                LEFT JOIN professores p ON t.professor_id = p.id
                ORDER BY t.id DESC
            """)
            turmas = cursor.fetchall()
            
            for i, turma in enumerate(turmas):
                tag = 'even' if i % 2 == 0 else 'odd'
                valores = list(turma)
                valores[8] = f"R$ {valores[8]:.2f}" if valores[8] else "R$ 0,00"
                self.tree.insert('', 'end', values=valores, tags=(tag,))
        except Exception as e:
            pass

    def formatar_vagas(self, event):

        texto = ''.join(filter(str.isdigit, self.vagas_entry.get()))

        # Limita a 2 dígitos
        texto = texto[:2]

         # Atualiza o campo sem mover o cursor para o fim
        self.vagas_entry.delete(0, 'end')
        self.vagas_entry.insert(0, texto)

    def formatar_valor(self, event):


        # Mantém apenas dígitos
        numeros = ''.join(filter(str.isdigit, self.valor_entry.get()))
    
        if not numeros:
           texto = "0,00"
        else:
            # Converte para inteiro e depois para float com 2 casas decimais
            valor_float = int(numeros) / 100
    
            # Formata no padrão brasileiro: milhar com ponto e centavos com vírgula
            texto = f"{valor_float:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        
        # Atualiza o campo sem mover o cursor para o fim
        posicao_cursor = self.valor_entry.index("insert")
        self.valor_entry.delete(0, 'end')
        self.valor_entry.insert(0, texto)
        self.valor_entry.icursor(posicao_cursor)


    
    def cadastrar_turma(self):
        curso_nome = self.curso_combobox.get()
        disciplina_nome = self.disciplina_combobox.get()
        professor_nome = self.professor_combobox.get()
        dia_semana = self.dia_combobox.get()
        turno = self.turno_var.get()
        n_vagas = self.vagas_entry.get()
        valor_mensalidade = self.valor_entry.get()
        status = self.status_var.get()
        
        # Validações
        if curso_nome == "Selecione um curso" or not self.cursos:
            messagebox.showerror("Erro", "Selecione um curso!")
            return
        
        if disciplina_nome == "Selecione uma disciplina" or not self.disciplinas:
            messagebox.showerror("Erro", "Selecione uma disciplina!")
            return
        
        if professor_nome == "Selecione um professor" or not self.professores:
            messagebox.showerror("Erro", "Selecione um professor!")
            return
        
        if dia_semana == "Selecione o dia":
            messagebox.showerror("Erro", "Selecione o dia da semana!")
            return
        
        if not turno:
            messagebox.showerror("Erro", "Selecione o turno!")
            return
        
        try:
            n_vagas = int(n_vagas)
            if n_vagas <= 0:
                raise ValueError
        except:
            messagebox.showerror("Erro", "Número de vagas inválido!")
            return
        
        try:
            valor_mensalidade = float(valor_mensalidade.replace("R$", "").replace(",", ".").strip())
            if valor_mensalidade <= 0:
                raise ValueError
        except:
            messagebox.showerror("Erro", "Valor da mensalidade inválido!")
            return
        
        # Buscar IDs
        curso_id = None
        for curso in self.cursos:
            if curso[1] == curso_nome:
                curso_id = curso[0]
                break
        
        disciplina_id = None
        for disc in self.disciplinas:
            if disc[1] == disciplina_nome:
                disciplina_id = disc[0]
                break
        
        professor_id = None
        for prof in self.professores:
            if prof[1] == professor_nome:
                professor_id = prof[0]
                break
        
        # Verificar se a turma já existe
        if self.verificar_turma_repetida(disciplina_id, professor_id, dia_semana, turno):
            messagebox.showerror("Erro", 
                "❌ Já existe uma turma com esta disciplina, professor, dia e turno!\n\n"
                "Não é possível criar turmas repetidas.")
            return
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO turmas 
                (curso_id, disciplina_id, professor_id, dia_semana, turno, 
                 n_vagas, n_matriculados, valor_mensalidade, status, data_cadastro)
                VALUES (?, ?, ?, ?, ?, ?, 0, ?, ?, ?)
            ''', (curso_id, disciplina_id, professor_id, dia_semana, turno,
                  n_vagas, valor_mensalidade, status, datetime.now().strftime("%d/%m/%Y %H:%M")))
            conn.commit()
            
            messagebox.showinfo("Sucesso", "✅ Turma cadastrada com sucesso!")
            self.limpar_campos()
            self.listar_turmas()
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao cadastrar: {str(e)}")
    
    def selecionar_turma(self, event):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            self.turma_selecionada = item['values'][0]
            self.id_label.configure(text=str(self.turma_selecionada))
            
            # Preencher campos
            self.curso_combobox.set(item['values'][1])
            self.disciplina_combobox.set(item['values'][2])
            self.professor_combobox.set(item['values'][3])
            self.dia_combobox.set(item['values'][4])
            self.turno_var.set(item['values'][5])
            self.vagas_entry.delete(0, 'end')
            self.vagas_entry.insert(0, item['values'][6])
            self.matriculados_label.configure(text=str(item['values'][7]))
            
            valor = item['values'][8].replace("R$ ", "").replace(",", ".")
            self.valor_entry.delete(0, 'end')
            self.valor_entry.insert(0, valor)
            self.status_var.set(item['values'][9])
    
    def editar_turma(self):
        if not self.turma_selecionada:
            messagebox.showwarning("Aviso", "Selecione uma turma para editar!")
            return
        
        disciplina_nome = self.disciplina_combobox.get()
        professor_nome = self.professor_combobox.get()
        dia_semana = self.dia_combobox.get()
        turno = self.turno_var.get()
        n_vagas = self.vagas_entry.get()
        valor_mensalidade = self.valor_entry.get()
        status = self.status_var.get()
        
        try:
            n_vagas = int(n_vagas)
        except:
            messagebox.showerror("Erro", "Número de vagas inválido!")
            return
        
        try:
            valor_mensalidade = float(valor_mensalidade)
        except:
            messagebox.showerror("Erro", "Valor inválido!")
            return
        
        # Buscar IDs
        disciplina_id = None
        for disc in self.disciplinas:
            if disc[1] == disciplina_nome:
                disciplina_id = disc[0]
                break
        
        professor_id = None
        for prof in self.professores:
            if prof[1] == professor_nome:
                professor_id = prof[0]
                break
        
        # Verificar se a turma já existe (excluindo a atual)
        if self.verificar_turma_repetida(disciplina_id, professor_id, dia_semana, turno, self.turma_selecionada):
            messagebox.showerror("Erro", 
                "❌ Já existe outra turma com esta disciplina, professor, dia e turno!\n\n"
                "Não é possível criar turmas repetidas.")
            return
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE turmas 
                SET disciplina_id=?, professor_id=?, dia_semana=?, turno=?, 
                    n_vagas=?, valor_mensalidade=?, status=?
                WHERE id=?
            ''', (disciplina_id, professor_id, dia_semana, turno,
                  n_vagas, valor_mensalidade, status, self.turma_selecionada))
            conn.commit()
            
            messagebox.showinfo("Sucesso", "✅ Turma atualizada com sucesso!")
            self.limpar_campos()
            self.listar_turmas()
            self.turma_selecionada = None
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao atualizar: {e}")
    
    def excluir_turma(self):
        if not self.turma_selecionada:
            selected = self.tree.selection()
            if not selected:
                messagebox.showwarning("Aviso", "Selecione uma turma para excluir!")
                return
            item = self.tree.item(selected[0])
            self.turma_selecionada = item['values'][0]
        
        if messagebox.askyesno("Confirmar", 
            "❓ Tem certeza que deseja excluir esta turma?\n\n"
            "Todas as matrículas associadas também serão excluídas!"):
            
            try:
                conn = self.db.get_conn()
                cursor = conn.cursor()
                
                # Excluir matrículas associadas primeiro
                cursor.execute("DELETE FROM matriculas WHERE turma_id=?", (self.turma_selecionada,))
                # Excluir turma
                cursor.execute("DELETE FROM turmas WHERE id=?", (self.turma_selecionada,))
                conn.commit()
                
                messagebox.showinfo("Sucesso", "✅ Turma excluída com sucesso!")
                self.limpar_campos()
                self.listar_turmas()
                self.turma_selecionada = None
                
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao excluir: {e}")
    
    def ver_detalhes(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecione uma turma para ver detalhes!")
            return
        
        item = self.tree.item(selected[0])
        turma_id = item['values'][0]
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT t.*, c.nome as curso, d.nome as disciplina, p.nome as professor
                FROM turmas t
                LEFT JOIN cursos c ON t.curso_id = c.id
                LEFT JOIN disciplinas d ON t.disciplina_id = d.id
                LEFT JOIN professores p ON t.professor_id = p.id
                WHERE t.id = ?
            """, (turma_id,))
            turma = cursor.fetchone()
            
            if not turma:
                messagebox.showerror("Erro", "Turma não encontrada!")
                return
            
            detalhes_janela = ctk.CTkToplevel(self.root)
            detalhes_janela.title("📋 Detalhes da Turma")
            detalhes_janela.geometry("500x550")
            
            detalhes_janela.update_idletasks()
            x = (detalhes_janela.winfo_screenwidth() // 2) - (250)
            y = (detalhes_janela.winfo_screenheight() // 2) - (275)
            detalhes_janela.geometry(f'+{x}+{y}')
            
            ctk.CTkLabel(
                detalhes_janela,
                text=f"🏫 Turma ID: {turma[0]}",
                font=ctk.CTkFont(size=20, weight="bold")
            ).pack(pady=20)
            
            info_frame = ctk.CTkFrame(detalhes_janela)
            info_frame.pack(fill="both", expand=True, padx=20, pady=10)
            
            infos = [
                ("📚 Curso", turma[11] if len(turma) > 11 else "Não informado"),
                ("📖 Disciplina", turma[12] if len(turma) > 12 else "Não informado"),
                ("👨‍🏫 Professor", turma[13] if len(turma) > 13 else "Não informado"),
                ("📅 Dia da Semana", turma[4]),
                ("⏰ Turno", turma[5]),
                ("🎯 Vagas", f"{turma[6]} vagas"),
                ("👥 Matriculados", f"{turma[7]} alunos"),
                ("💰 Mensalidade", f"R$ {turma[8]:.2f}" if turma[8] else "R$ 0,00"),
                ("⚡ Status", turma[10]),
                ("📅 Data Cadastro", turma[9]),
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
                
                if label == "⚡ Status":
                    cor = {"Ativa": "green", "Inativa": "red", "Concluída": "blue"}.get(valor, "white")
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
                        anchor="w"
                    ).pack(side="left", padx=(10, 0))
            
            ctk.CTkButton(
                detalhes_janela,
                text="FECHAR",
                command=detalhes_janela.destroy,
                height=40,
                width=200
            ).pack(pady=20)
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar detalhes: {e}")
    
    def limpar_campos(self):
        self.id_label.configure(text="Novo")
        self.curso_combobox.set("Selecione um curso" if self.cursos else "Nenhum curso cadastrado")
        self.disciplina_combobox.set("Selecione uma disciplina" if self.disciplinas else "Nenhuma disciplina cadastrada")
        self.professor_combobox.set("Selecione um professor" if self.professores else "Nenhum professor cadastrado")
        self.dia_combobox.set("Selecione o dia")
        self.turno_var.set("")
        self.vagas_entry.delete(0, 'end')
        self.matriculados_label.configure(text="0")
        self.valor_entry.delete(0, 'end')
        self.status_var.set("Ativa")
        self.turma_selecionada = None