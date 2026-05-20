import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
import sqlite3

class CadastroMatriculas:
    def __init__(self, parent, db):
        self.parent = parent
        self.db = db
        self.root = parent
        
        # Carregar dados
        self.carregar_alunos()
        self.carregar_turmas()
        
        # Botão voltar
        self.criar_botao_voltar()
        
        self.criar_interface()
        self.listar_matriculas()
    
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
    
    def carregar_alunos(self):
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("SELECT id, nome, matricula FROM alunos WHERE status='Ativo' ORDER BY nome")
            self.alunos = cursor.fetchall()
        except:
            self.alunos = []
    
    def carregar_turmas(self):
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT t.id, d.nome as disciplina, c.nome as curso, p.nome as professor,
                       t.dia_semana, t.turno, t.n_vagas, t.n_matriculados, t.valor_mensalidade
                FROM turmas t
                LEFT JOIN disciplinas d ON t.disciplina_id = d.id
                LEFT JOIN cursos c ON t.curso_id = c.id
                LEFT JOIN professores p ON t.professor_id = p.id
                WHERE t.status = 'Ativa' AND t.n_matriculados < t.n_vagas
                ORDER BY d.nome
            """)
            self.turmas = cursor.fetchall()
        except:
            self.turmas = []
    
    def criar_interface(self):
        # Frame principal
        self.main_frame = ctk.CTkScrollableFrame(self.root, height=700)
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Título
        titulo = ctk.CTkLabel(
            self.main_frame,
            text="📝 CADASTRO DE MATRÍCULAS",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        titulo.pack(pady=20)
        
        # Frame do formulário
        form_frame = ctk.CTkFrame(self.main_frame)
        form_frame.pack(fill="x", padx=20, pady=10)

        self.criar_formulario(form_frame)

         # Tabela de matrículas
        self.criar_tabela(form_frame)

    def criar_formulario(self, parent):
        # ID da matrícula (automático)
        ctk.CTkLabel(
            parent,
            text="ID da Matrícula (Automático)",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.id_label = ctk.CTkLabel(
            parent,
            text="Novo",
            font=ctk.CTkFont(size=14),
            fg_color="#e67e22",
            corner_radius=5,
            width=100,
            height=30
        )
        self.id_label.pack(anchor="w", padx=20, pady=(0, 10))

        # Aluno
        ctk.CTkLabel(
            parent,
            text="👨‍🎓 Aluno *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.aluno_combobox = ctk.CTkComboBox(
            parent,
            values=[f"{aluno[1]} - {aluno[2]}" for aluno in self.alunos],
            height=40,
            width=500,
            state="readonly",
            command=self.atualizar_turmas_por_aluno
        )
        if self.alunos:
            self.aluno_combobox.set("Selecione um aluno")
        else:
            self.aluno_combobox.set("Nenhum aluno cadastrado")
        self.aluno_combobox.pack(anchor="w", padx=20, pady=(2, 10))

        # Turma
        ctk.CTkLabel(
            parent,
            text="🏫 Turma *",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.turma_combobox = ctk.CTkComboBox(
            parent,
            values=[f"{turma[1]} - {turma[2]} - {turma[3]} - {turma[4]} - {turma[5]}" for turma in self.turmas],
            height=40,
            width=700,
            state="readonly",
            command=self.carregar_valor_mensalidade
        )
        if self.turmas:
            self.turma_combobox.set("Selecione uma turma")
        else:
            self.turma_combobox.set("Nenhuma turma disponível")
        self.turma_combobox.pack(anchor="w", padx=20, pady=(2, 10))

        # Valor da Mensalidade
        ctk.CTkLabel(
            parent,
            text="💰 Valor da Mensalidade",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.valor_label = ctk.CTkLabel(
            parent,
            text="R$ 0,00",
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#2b5e8c",
            corner_radius=5,
            height=40,
            width=200
        )
        self.valor_label.pack(anchor="w", padx=20, pady=(2, 10))

        # Bolsista
        ctk.CTkLabel(
            parent,
            text="🎓 Bolsista",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.bolsista_var = ctk.StringVar(value="NÃO")
        bolsista_options = ctk.CTkSegmentedButton(
            parent,
            values=["SIM", "NÃO"],
            variable=self.bolsista_var,
            height=40,
            command=self.mostrar_percentual_bolsa
        )
        bolsista_options.pack(anchor="w", padx=20, pady=(2, 10))

        # Percentual de Bolsa
        self.bolsa_frame = ctk.CTkFrame(parent, fg_color="transparent")
        
        ctk.CTkLabel(
            self.bolsa_frame,
            text="Percentual de Bolsa (%)",
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w")
        
        self.perc_bolsa_entry = ctk.CTkEntry(
            self.bolsa_frame,
            placeholder_text="Ex: 50",
            height=40,
            width=150
        )
        self.perc_bolsa_entry.pack(anchor="w", pady=(2, 10))
        self.perc_bolsa_entry.bind('<KeyRelease>', self.formatar_perc_bolsa)
        
        # Botões
        btn_frame = ctk.CTkFrame(parent, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(
            btn_frame,
            text="💾 REALIZAR MATRÍCULA",
            command=self.realizar_matricula,
            height=45,
            width=200,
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
            text="❌ CANCELAR MATRÍCULA",
            command=self.cancelar_matricula,
            height=45,
            width=200,
            fg_color="#e74c3c"
        ).pack(side="left", padx=5)

    def mostrar_percentual_bolsa(self, choice):
        if choice == "SIM":
            self.bolsa_frame.pack(anchor="w", padx=20, pady=5, fill="x")
        else:
            self.bolsa_frame.pack_forget()
            self.perc_bolsa_entry.delete(0, 'end')

    def formatar_perc_bolsa(self, event):
        # Mantém apenas dígitos
        numeros = ''.join(filter(str.isdigit, self.perc_bolsa_entry.get()))
    
        if not numeros:
           texto = "0%"
        else:
          # Converte para inteiro
           valor_int = int(numeros)
        
        # Limita entre 0 e 100
        if valor_int < 0:
            valor_int = 0
        elif valor_int > 100:
            valor_int = 100
        
        texto = f"{valor_int}"
    
        # Atualiza o campo sem mover o cursor para o fim
        posicao_cursor = self.perc_bolsa_entry.index("insert")
        self.perc_bolsa_entry.delete(0, 'end')
        self.perc_bolsa_entry.insert(0, texto)
        self.perc_bolsa_entry.icursor(posicao_cursor)

    
    def atualizar_turmas_por_aluno(self, choice):
        """Atualiza a lista de turmas baseado no curso do aluno"""
        # Aqui você pode filtrar turmas pelo curso do aluno
        pass
    
    def carregar_valor_mensalidade(self, choice):
        """Carrega o valor da mensalidade da turma selecionada"""
        turma_selecionada = self.turma_combobox.get()
        
        for turma in self.turmas:
            turma_str = f"{turma[1]} - {turma[2]} - {turma[3]} - {turma[4]} - {turma[5]}"
            if turma_str == turma_selecionada:
                valor = turma[8]
                self.valor_label.configure(text=f"R$ {valor:.2f}")
                self.turma_id = turma[0]
                self.vagas_disponiveis = turma[7]
                self.vagas_totais = turma[6]
                break

    def realizar_matricula(self):
        aluno_selecionado = self.aluno_combobox.get()
        turma_selecionada = self.turma_combobox.get()
        
        if aluno_selecionado == "Selecione um aluno" or not self.alunos:
            messagebox.showerror("Erro", "Selecione um aluno!")
            return
        
        if turma_selecionada == "Selecione uma turma" or not self.turmas:
            messagebox.showerror("Erro", "Selecione uma turma!")
            return
        
        if not hasattr(self, 'turma_id'):
            messagebox.showerror("Erro", "Turma inválida!")
            return
        
        # Verificar vagas disponíveis
        if self.vagas_disponiveis >= self.vagas_totais:
            messagebox.showerror("Erro", "Turma sem vagas disponíveis!")
            return
        
        # Verificar se aluno já está matriculado nesta turma
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id FROM matriculas 
                WHERE turma_id = ? AND aluno_id = ? AND status = 'Ativa'
            """, (self.turma_id, self.buscar_aluno_id(aluno_selecionado)))
            
            if cursor.fetchone():
                messagebox.showerror("Erro", "Aluno já está matriculado nesta turma!")
                return
        except:
            pass
        
        # Calcular valor com bolsa
        valor_mensalidade = float(self.valor_label.cget("text").replace("R$ ", ""))
        bolsista = self.bolsista_var.get()
        perc_bolsa = 0
        
        if bolsista == "SIM":
            try:
                perc_bolsa = float(self.perc_bolsa_entry.get())
                if perc_bolsa < 0 or perc_bolsa > 100:
                    raise ValueError
                valor_mensalidade = valor_mensalidade * (1 - perc_bolsa / 100)
            except:
                messagebox.showerror("Erro", "Percentual de bolsa inválido!")
                return
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            
            # Inserir matrícula
            cursor.execute('''
                INSERT INTO matriculas 
                (turma_id, aluno_id, data_matricula, valor_mensalidade, bolsista, perc_bolsa, status)
                VALUES (?, ?, ?, ?, ?, ?, 'Ativa')
            ''', (self.turma_id, self.buscar_aluno_id(aluno_selecionado), 
                  datetime.now().strftime("%d/%m/%Y %H:%M"), valor_mensalidade, bolsista, perc_bolsa))
            
            # Atualizar número de matriculados na turma
            cursor.execute("UPDATE turmas SET n_matriculados = n_matriculados + 1 WHERE id = ?", (self.turma_id,))
            
            conn.commit()
            
            messagebox.showinfo("Sucesso", f"✅ Matrícula realizada com sucesso!\nValor da mensalidade: R$ {valor_mensalidade:.2f}")
            self.limpar_campos()
            self.listar_matriculas()
            self.carregar_turmas()  # Recarregar turmas disponíveis
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao realizar matrícula: {str(e)}")


    def cancelar_matricula(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecione uma matrícula para cancelar!")
            return
        
        item = self.tree.item(selected[0])
        matricula_id = item['values'][0]
        aluno_nome = item['values'][1]
        disciplina_nome = item['values'][2]
        
        if messagebox.askyesno("Confirmar", 
            f"❓ Tem certeza que deseja cancelar a matrícula do aluno\n"
            f"'{aluno_nome}' na disciplina '{disciplina_nome}'?\n\n"
            f"Esta ação não pode ser desfeita!"):
            
            try:
                conn = self.db.get_conn()
                cursor = conn.cursor()
                
                # Buscar turma_id antes de cancelar
                cursor.execute("SELECT turma_id FROM matriculas WHERE id = ?", (matricula_id,))
                turma_id = cursor.fetchone()[0]
                
                # Cancelar matrícula
                cursor.execute("""
                    UPDATE matriculas 
                    SET status='Cancelada', data_cancelamento=?
                    WHERE id=?
                """, (datetime.now().strftime("%d/%m/%Y %H:%M"), matricula_id))
                
                # Atualizar número de matriculados na turma
                cursor.execute("UPDATE turmas SET n_matriculados = n_matriculados - 1 WHERE id = ?", (turma_id,))
                
                conn.commit()
                
                messagebox.showinfo("Sucesso", "✅ Matrícula cancelada com sucesso!")
                self.listar_matriculas()
                self.carregar_turmas()
                
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao cancelar matrícula: {str(e)}")

    def buscar_aluno_id(self, aluno_str):
        for aluno in self.alunos:
            if f"{aluno[1]} - {aluno[2]}" == aluno_str:
                return aluno[0]
        return None
        
    
    def criar_tabela(self, parent):
        frame_tabela = ctk.CTkFrame(self.main_frame)
        frame_tabela.pack(fill="both", expand=True, padx=20, pady=10)
        
        ctk.CTkLabel(
            frame_tabela,
            text="📋 LISTA DE MATRÍCULAS ATIVAS",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=10)
        
        tree_frame = ctk.CTkFrame(frame_tabela)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=('ID', 'Aluno', 'Disciplina', 'Curso', 'Professor', 'Data Matrícula', 'Valor', 'Bolsista', 'Status'),
            show='headings',
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set,
            height=8
        )
        
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)
        
        colunas = {
            'ID': 50,
            'Aluno': 200,
            'Disciplina': 180,
            'Curso': 150,
            'Professor': 180,
            'Data Matrícula': 120,
            'Valor': 100,
            'Bolsista': 80,
            'Status': 80,
        }
        
        for col, width in colunas.items():
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, minwidth=width)
        
        self.tree.tag_configure('odd', background='#f0f0f0')
        self.tree.tag_configure('even', background='#ffffff')
        self.tree.tag_configure('Cancelada', foreground='red')
        
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)

    def listar_matriculas(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT m.id, a.nome as aluno, d.nome as disciplina, c.nome as curso,
                       p.nome as professor, m.data_matricula, m.valor_mensalidade,
                       m.bolsista, m.status
                FROM matriculas m
                LEFT JOIN turmas t ON m.turma_id = t.id
                LEFT JOIN alunos a ON m.aluno_id = a.id
                LEFT JOIN disciplinas d ON t.disciplina_id = d.id
                LEFT JOIN cursos c ON t.curso_id = c.id
                LEFT JOIN professores p ON t.professor_id = p.id
                WHERE m.status = 'Ativa'
                ORDER BY m.data_matricula DESC
            """)
            matriculas = cursor.fetchall()
            
            for i, mat in enumerate(matriculas):
                tag = 'even' if i % 2 == 0 else 'odd'
                valores = list(mat)
                valores[6] = f"R$ {valores[6]:.2f}" if valores[6] else "R$ 0,00"
                self.tree.insert('', 'end', values=valores, tags=(tag,))
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao listar: {e}")

    def limpar_campos(self):
        self.id_label.configure(text="Novo")
        self.aluno_combobox.set("Selecione um aluno" if self.alunos else "Nenhum aluno cadastrado")
        self.turma_combobox.set("Selecione uma turma" if self.turmas else "Nenhuma turma disponível")
        self.valor_label.configure(text="R$ 0,00")
        self.bolsista_var.set("NÃO")
        self.perc_bolsa_entry.delete(0, 'end')
        self.bolsa_frame.pack_forget()
        if hasattr(self, 'turma_id'):
            delattr(self, 'turma_id')