import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
import sqlite3
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np

# Configurar matplotlib para usar backend TkAgg
plt.switch_backend('TkAgg')

class DashboardGraficos:
    def __init__(self, parent, db):
        self.parent = parent
        self.db = db
        self.root = parent

        # Botão voltar
        self.criar_botao_voltar()
        
        # Configurar estilo
        ctk.set_appearance_mode("dark")
        
        self.criar_interface()
        self.carregar_todos_graficos()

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
            text="📊 DASHBOARD DE GRÁFICOS - SISTEMA ACADÊMICO",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        titulo.pack(pady=20)
        
        # Frame principal com abas
        self.tabview = ctk.CTkTabview(self.root, width=1350, height=780)
        self.tabview.pack(padx=20, pady=10, fill="both", expand=True)

        # Adicionar abas
        self.tabview.add("📚 Alunos por Curso")
        self.tabview.add("📅 Alunos por Período")
        self.tabview.add("❌ Cancelados por Curso")
        self.tabview.add("📈 Estatísticas Gerais")
        
        # Criar frames para cada gráfico
        self.frame_curso = self.tabview.tab("📚 Alunos por Curso")
        self.frame_periodo = self.tabview.tab("📅 Alunos por Período")
        self.frame_cancelados = self.tabview.tab("❌ Cancelados por Curso")
        self.frame_estatisticas = self.tabview.tab("📈 Estatísticas Gerais")
        
        # Botão atualizar
        btn_frame = ctk.CTkFrame(self.root)
        btn_frame.pack(pady=10)
        
        ctk.CTkButton(
            btn_frame,
            text="🔄 ATUALIZAR GRÁFICOS",
            command=self.carregar_todos_graficos,
            height=40,
            width=200,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#2980b9"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="📊 EXPORTAR RELATÓRIO",
            command=self.exportar_relatorio,
            height=40,
            width=200,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#27ae60"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="❌ FECHAR",
            command=self.root.destroy,
            height=40,
            width=150,
            font=ctk.CTkFont(size=14),
            fg_color="#7f8c8d"
        ).pack(side="left", padx=5)
    
    def carregar_todos_graficos(self):
        """Carrega todos os gráficos"""
        self.carregar_grafico_alunos_por_curso()
        self.carregar_grafico_alunos_por_periodo()
        self.carregar_grafico_cancelados_por_curso()
        self.carregar_grafico_estatisticas_gerais()
    
    def carregar_grafico_alunos_por_curso(self):
        """4.1 Gráfico de Alunos Matriculados por Curso"""
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            
            # Query para buscar alunos por curso
            cursor.execute("""
                SELECT c.nome as curso, COUNT(a.id) as total
                FROM alunos a
                LEFT JOIN cursos c ON a.curso_id = c.id
                WHERE a.status = 'Ativo'
                GROUP BY c.nome
                ORDER BY total DESC
            """)
            dados = cursor.fetchall()
            
            if not dados:
                self.mostrar_mensagem_sem_dados(self.frame_curso)
                return
            
            cursos = [d[0] if d[0] else "Sem curso" for d in dados]
            quantidades = [d[1] for d in dados]
            
            # Limpar frame anterior
            for widget in self.frame_curso.winfo_children():
                widget.destroy()
            
            # Criar figura
            fig = Figure(figsize=(12, 6), facecolor='#2b2b2b')
            ax = fig.add_subplot(111)
            ax.set_facecolor('#3c3c3c')
            
            # Criar gráfico de barras
            cores = plt.cm.Set3(np.linspace(0, 1, len(cursos)))
            barras = ax.bar(cursos, quantidades, color=cores, edgecolor='white', linewidth=2)
            
            # Adicionar valores nas barras
            for barra, valor in zip(barras, quantidades):
                ax.text(barra.get_x() + barra.get_width()/2, barra.get_height() + 0.5,
                       str(valor), ha='center', va='bottom', fontsize=10, color='white', fontweight='bold')
            
            # Configurar gráfico
            ax.set_xlabel('Cursos', fontsize=12, color='white', fontweight='bold')
            ax.set_ylabel('Número de Alunos', fontsize=12, color='white', fontweight='bold')
            ax.set_title('Alunos Matriculados por Curso', fontsize=16, color='white', fontweight='bold', pad=20)
            ax.tick_params(axis='x', colors='white', rotation=45)
            ax.tick_params(axis='y', colors='white')
            
            # Adicionar grid
            ax.grid(axis='y', alpha=0.3, color='gray')
            ax.set_axisbelow(True)
            
            # Adicionar canvas
            canvas = FigureCanvasTkAgg(fig, master=self.frame_curso)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
            
            # Adicionar legenda com total
            total = sum(quantidades)
            legenda = ctk.CTkLabel(
                self.frame_curso,
                text=f"Total de Alunos Ativos: {total}",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#2ecc71"
            )
            legenda.pack(pady=5)
            
        except Exception as e:
            self.mostrar_erro(self.frame_curso, f"Erro ao carregar gráfico: {e}")
    
    def carregar_grafico_alunos_por_periodo(self):
        """4.2 Gráfico de Alunos Matriculados por Período (Turno)"""
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            
            # Query para buscar alunos por turno
            cursor.execute("""
                SELECT t.turno, COUNT(m.id) as total
                FROM matriculas m
                LEFT JOIN turmas t ON m.turma_id = t.id
                WHERE m.status = 'Ativa'
                GROUP BY t.turno
                ORDER BY total DESC
            """)
            dados = cursor.fetchall()
            
            if not dados:
                self.mostrar_mensagem_sem_dados(self.frame_periodo)
                return
            
            turnos = [d[0] if d[0] else "Não definido" for d in dados]
            quantidades = [d[1] for d in dados]
            
            # Limpar frame anterior
            for widget in self.frame_periodo.winfo_children():
                widget.destroy()
            
            # Criar figura
            fig = Figure(figsize=(12, 6), facecolor='#2b2b2b')
            ax = fig.add_subplot(111)
            ax.set_facecolor('#3c3c3c')
            
            # Cores específicas para turnos
            cores_turnos = {
                'Matutino': '#3498db',
                'Vespertino': '#2ecc71',
                'Noturno': '#e74c3c'
            }
            cores = [cores_turnos.get(turno, '#95a5a6') for turno in turnos]
            
            # Criar gráfico de pizza
            wedges, texts, autotexts = ax.pie(quantidades, labels=turnos, autopct='%1.1f%%',
                                                colors=cores, startangle=90,
                                                textprops={'fontsize': 11, 'color': 'white', 'fontweight': 'bold'})
            
            # Configurar autotextos
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
                autotext.set_fontsize(11)
            
            ax.set_title('Alunos Matriculados por Período (Turno)', fontsize=16, color='white', 
                        fontweight='bold', pad=20)
            
            # Adicionar canvas
            canvas = FigureCanvasTkAgg(fig, master=self.frame_periodo)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
            
            # Adicionar legenda com valores
            legenda_texto = "Detalhamento:\n"
            for turno, qtd in zip(turnos, quantidades):
                legenda_texto += f"• {turno}: {qtd} alunos\n"
            
            legenda = ctk.CTkLabel(
                self.frame_periodo,
                text=legenda_texto,
                font=ctk.CTkFont(size=12),
                justify="left"
            )
            legenda.pack(pady=5)
            
        except Exception as e:
            self.mostrar_erro(self.frame_periodo, f"Erro ao carregar gráfico: {e}")
    
    def carregar_grafico_cancelados_por_curso(self):
        """4.3 Gráfico de Alunos Cancelados por Curso"""
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            
            # Query para buscar alunos cancelados por curso
            cursor.execute("""
                SELECT c.nome as curso, COUNT(a.id) as total
                FROM alunos a
                LEFT JOIN cursos c ON a.curso_id = c.id
                WHERE a.status = 'Inativo'
                GROUP BY c.nome
                ORDER BY total DESC
            """)
            dados = cursor.fetchall()
            
            if not dados:
                self.mostrar_mensagem_sem_dados(self.frame_cancelados)
                return
            
            cursos = [d[0] if d[0] else "Sem curso" for d in dados]
            quantidades = [d[1] for d in dados]
            
            # Limpar frame anterior
            for widget in self.frame_cancelados.winfo_children():
                widget.destroy()
            
            # Criar figura
            fig = Figure(figsize=(12, 6), facecolor='#2b2b2b')
            ax = fig.add_subplot(111)
            ax.set_facecolor('#3c3c3c')
            
            # Criar gráfico de barras horizontais
            cores = plt.cm.RdYlGn_r(np.linspace(0, 1, len(cursos)))
            barras = ax.barh(cursos, quantidades, color=cores, edgecolor='white', linewidth=2)
            
            # Adicionar valores nas barras
            for barra, valor in zip(barras, quantidades):
                ax.text(barra.get_width() + 0.5, barra.get_y() + barra.get_height()/2,
                       str(valor), ha='left', va='center', fontsize=10, color='white', fontweight='bold')
            
            # Configurar gráfico
            ax.set_xlabel('Número de Alunos Cancelados', fontsize=12, color='white', fontweight='bold')
            ax.set_ylabel('Cursos', fontsize=12, color='white', fontweight='bold')
            ax.set_title('Alunos Cancelados por Curso', fontsize=16, color='white', fontweight='bold', pad=20)
            ax.tick_params(axis='x', colors='white')
            ax.tick_params(axis='y', colors='white')
            
            # Adicionar grid
            ax.grid(axis='x', alpha=0.3, color='gray')
            ax.set_axisbelow(True)
            
            # Adicionar canvas
            canvas = FigureCanvasTkAgg(fig, master=self.frame_cancelados)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
            
            # Adicionar legenda com total
            total = sum(quantidades)
            total_ativos = self.get_total_alunos_ativos()
            percentual = (total / total_ativos * 100) if total_ativos > 0 else 0
            
            legenda = ctk.CTkLabel(
                self.frame_cancelados,
                text=f"Total de Cancelados: {total} | Percentual: {percentual:.1f}%",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#e74c3c"
            )
            legenda.pack(pady=5)
            
        except Exception as e:
            self.mostrar_erro(self.frame_cancelados, f"Erro ao carregar gráfico: {e}")
    
    def carregar_grafico_estatisticas_gerais(self):
        """Gráfico com estatísticas gerais do sistema"""
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            
            # Buscar estatísticas
            cursor.execute("SELECT COUNT(*) FROM alunos WHERE status='Ativo'")
            total_alunos = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM alunos WHERE status='Inativo'")
            total_inativos = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM professores WHERE status='Ativo'")
            total_professores = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM cursos")
            total_cursos = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM disciplinas")
            total_disciplinas = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT COUNT(*) FROM matriculas 
                WHERE status='Ativa' AND strftime('%m', data_matricula) = strftime('%m', 'now')
            """)
            matriculas_mes = cursor.fetchone()[0]
            
            # Dados para o gráfico
            categorias = ['Alunos\nAtivos', 'Alunos\nInativos', 'Professores', 'Cursos', 'Disciplinas']
            valores = [total_alunos, total_inativos, total_professores, total_cursos, total_disciplinas]
            cores_grafico = ['#2ecc71', '#e74c3c', '#3498db', '#f39c12', '#9b59b6']
            
            # Limpar frame anterior
            for widget in self.frame_estatisticas.winfo_children():
                widget.destroy()
            
            # Criar figura com dois subplots
            fig = Figure(figsize=(13, 7), facecolor='#2b2b2b')
            
            # Gráfico 1: Barras
            ax1 = fig.add_subplot(121)
            ax1.set_facecolor('#3c3c3c')
            
            barras = ax1.bar(categorias, valores, color=cores_grafico, edgecolor='white', linewidth=2)
            
            # Adicionar valores
            for barra, valor in zip(barras, valores):
                ax1.text(barra.get_x() + barra.get_width()/2, barra.get_height() + 0.5,
                       str(valor), ha='center', va='bottom', fontsize=10, color='white', fontweight='bold')
            
            ax1.set_ylabel('Quantidade', fontsize=11, color='white', fontweight='bold')
            ax1.set_title('Resumo Geral do Sistema', fontsize=13, color='white', fontweight='bold', pad=15)
            ax1.tick_params(axis='x', colors='white', labelsize=9)
            ax1.tick_params(axis='y', colors='white')
            ax1.grid(axis='y', alpha=0.3, color='gray')
            ax1.set_axisbelow(True)
            
            # Gráfico 2: Pizza (Matrículas do Mês)
            ax2 = fig.add_subplot(122)
            ax2.set_facecolor('#2b2b2b')
            
            # Calcular percentual
            percentual_mes = (matriculas_mes / total_alunos * 100) if total_alunos > 0 else 0
            nao_matriculados = total_alunos - matriculas_mes
            
            labels = ['Matriculados no Mês', 'Demais Alunos']
            sizes = [matriculas_mes, nao_matriculados]
            colors_pie = ['#2ecc71', '#7f8c8d']
            
            wedges, texts, autotexts = ax2.pie(sizes, labels=labels, autopct='%1.1f%%',
                                                colors=colors_pie, startangle=90,
                                                textprops={'fontsize': 10, 'color': 'white', 'fontweight': 'bold'})
            
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
                autotext.set_fontsize(10)
            
            ax2.set_title(f'Matrículas Realizadas no Mês\nTotal: {matriculas_mes}', 
                         fontsize=12, color='white', fontweight='bold', pad=15)
            
            # Ajustar layout
            fig.tight_layout()
            
            # Adicionar canvas
            canvas = FigureCanvasTkAgg(fig, master=self.frame_estatisticas)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
            
            # Adicionar informações adicionais
            info_frame = ctk.CTkFrame(self.frame_estatisticas)
            info_frame.pack(fill="x", padx=20, pady=10)
            
            info_texto = f"""
            📊 RESUMO GERAL DO SISTEMA:
            
            🎓 ALUNOS:
            • Total de Alunos Ativos: {total_alunos}
            • Total de Alunos Inativos: {total_inativos}
            • Matrículas no Mês: {matriculas_mes}
            • Taxa de Ocupação: {(matriculas_mes/total_alunos*100) if total_alunos > 0 else 0:.1f}%
            
            👨‍🏫 PROFESSORES:
            • Professores Ativos: {total_professores}
            
            📚 CURSOS E DISCIPLINAS:
            • Cursos Disponíveis: {total_cursos}
            • Disciplinas Cadastradas: {total_disciplinas}
            """
            
            info_label = ctk.CTkLabel(
                info_frame,
                text=info_texto,
                font=ctk.CTkFont(size=12),
                justify="left"
            )
            info_label.pack(pady=10)
            
        except Exception as e:
            self.mostrar_erro(self.frame_estatisticas, f"Erro ao carregar estatísticas: {e}")
    
    def get_total_alunos_ativos(self):
        """Retorna o total de alunos ativos"""
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM alunos WHERE status='Ativo'")
            return cursor.fetchone()[0]
        except:
            return 0
    
    def mostrar_mensagem_sem_dados(self, frame):
        """Mostra mensagem quando não há dados"""
        for widget in frame.winfo_children():
            widget.destroy()
        
        mensagem = ctk.CTkLabel(
            frame,
            text="📊 Nenhum dado disponível para exibir no gráfico.\n\nCadastre informações para visualizar as estatísticas.",
            font=ctk.CTkFont(size=16),
            text_color="#f39c12"
        )
        mensagem.pack(expand=True)
    
    def mostrar_erro(self, frame, mensagem):
        """Mostra mensagem de erro"""
        for widget in frame.winfo_children():
            widget.destroy()
        
        erro_label = ctk.CTkLabel(
            frame,
            text=f"❌ {mensagem}",
            font=ctk.CTkFont(size=14),
            text_color="#e74c3c"
        )
        erro_label.pack(expand=True)
    
    def exportar_relatorio(self):
        """Exporta relatório com todos os dados"""
        try:
            conn = self.db.get_conn()
            cursor = conn.cursor()
            
            # Coletar todos os dados
            cursor.execute("SELECT COUNT(*) FROM alunos WHERE status='Ativo'")
            total_alunos = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM alunos WHERE status='Inativo'")
            total_inativos = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM professores WHERE status='Ativo'")
            total_professores = cursor.fetchone()[0]
            
            # Buscar dados por curso
            cursor.execute("""
                SELECT c.nome, COUNT(a.id) 
                FROM alunos a
                LEFT JOIN cursos c ON a.curso_id = c.id
                WHERE a.status = 'Ativo'
                GROUP BY c.nome
                ORDER BY COUNT(a.id) DESC
            """)
            alunos_por_curso = cursor.fetchall()
            
            # Buscar dados por turno
            cursor.execute("""
                SELECT t.turno, COUNT(m.id)
                FROM matriculas m
                LEFT JOIN turmas t ON m.turma_id = t.id
                WHERE m.status = 'Ativa'
                GROUP BY t.turno
            """)
            alunos_por_turno = cursor.fetchall()
            
            # Criar relatório em texto
            relatorio = f"""
            ========================================
            RELATÓRIO DE ESTATÍSTICAS ACADÊMICAS
            Data: {datetime.now().strftime("%d/%m/%Y %H:%M")}
            ========================================
            
            1. ALUNOS ATIVOS POR CURSO:
            """
            
            for curso, qtd in alunos_por_curso:
                relatorio += f"\n   • {curso if curso else 'Sem curso'}: {qtd} alunos"
            
            relatorio += f"\n\n   Total de Alunos Ativos: {total_alunos}"
            
            relatorio += f"\n\n2. DISTRIBUIÇÃO POR TURNO:"
            for turno, qtd in alunos_por_turno:
                relatorio += f"\n   • {turno if turno else 'Não definido'}: {qtd} alunos"
            
            relatorio += f"""
            
            3. ALUNOS CANCELADOS:
            • Total: {total_inativos}
            • Percentual: {(total_inativos/total_alunos*100) if total_alunos > 0 else 0:.1f}%
            
            4. PROFESSORES:
            • Professores Ativos: {total_professores}
            
            ========================================
            """
            
            # Salvar em arquivo
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                initialfile=f"relatorio_estatisticas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            )
            
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(relatorio)
                messagebox.showinfo("Sucesso", f"Relatório exportado com sucesso!\nSalvo em: {filename}")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao exportar relatório: {e}")