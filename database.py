import sqlite3
from datetime import datetime

class Database:
    def __init__(self):
        self.conn = sqlite3.connect('faculdade.db')
        self.criar_tabelas()
    
    def criar_tabelas(self):
        cursor = self.conn.cursor()
        
        # Tabela de alunos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alunos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                cpf TEXT UNIQUE,
                data_nascimento TEXT,
                idade INTEGER,
                sexo TEXT,
                matricula TEXT UNIQUE NOT NULL,
                curso_id INTEGER,
                email TEXT,
                telefone TEXT,
                data_cadastro TEXT,
                status TEXT DEFAULT 'Ativo',
                cep TEXT,
                endereco TEXT,
                numero TEXT,
                complemento TEXT,
                bairro TEXT,
                cidade TEXT,
                estado TEXT,
                FOREIGN KEY (curso_id) REFERENCES cursos(id)
            )
        ''')
        
        # Tabela de cursos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cursos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE,
                carga_horaria INTEGER NOT NULL,
                descricao TEXT,
                data_cadastro TEXT
            )
        ''')
        
        # Tabela de disciplinas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS disciplinas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE,
                curso_id INTEGER,
                professor_id INTEGER,
                carga_horaria INTEGER,
                semestre INTEGER,
                data_cadastro TEXT,
                FOREIGN KEY (curso_id) REFERENCES cursos(id),
                FOREIGN KEY (professor_id) REFERENCES professores(id)
            )
        ''')
        
        # Tabela de professores
        # No método criar_tabelas() do database.py, adicione os campos de endereço na tabela professores:

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS professores (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                cpf TEXT UNIQUE,
                data_nascimento TEXT,
                idade INTEGER,
                sexo TEXT,
                email TEXT,
                telefone TEXT,
                especialidade TEXT,
                data_contratacao TEXT,
                status TEXT DEFAULT 'Ativo',
                data_cadastro TEXT,
                cep TEXT,
                endereco TEXT,
                numero TEXT,
                complemento TEXT,
                bairro TEXT,
                cidade TEXT,
                estado TEXT
            )
        ''')

        #Tabela de Turmas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS turmas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                curso_id INTEGER NOT NULL,
                disciplina_id INTEGER NOT NULL,
                professor_id INTEGER NOT NULL,
                dia_semana TEXT NOT NULL,
                turno TEXT NOT NULL,
                n_vagas INTEGER DEFAULT 30,
                n_matriculados INTEGER DEFAULT 0,
                valor_mensalidade REAL NOT NULL,
                status TEXT DEFAULT 'Ativa',
                data_cadastro TEXT,
                FOREIGN KEY (curso_id) REFERENCES cursos(id),
                FOREIGN KEY (disciplina_id) REFERENCES disciplinas(id),
                FOREIGN KEY (professor_id) REFERENCES professores(id)
            )
        ''')           
        
        # Tabela de matrículas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS matriculas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                turma_id INTEGER NOT NULL,
                aluno_id INTEGER NOT NULL,
                data_matricula TEXT NOT NULL,
                valor_mensalidade REAL NOT NULL,
                bolsista TEXT DEFAULT 'NÃO',
                perc_bolsa REAL DEFAULT 0,
                data_cancelamento TEXT,
                status TEXT DEFAULT 'Ativa',
                FOREIGN KEY (turma_id) REFERENCES turmas(id),
                FOREIGN KEY (aluno_id) REFERENCES alunos(id)
            )
        ''')
        
        self.conn.commit()
    
    def get_conn(self):
        return self.conn
    
    def close(self):
        self.conn.close()