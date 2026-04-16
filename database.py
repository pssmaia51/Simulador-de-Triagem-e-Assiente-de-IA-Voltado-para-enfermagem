import sqlite3

# =========================
# CONEXÃO
# =========================
def conectar():
    return sqlite3.connect("pacientes.db", check_same_thread=False)

# =========================
# TABELA PACIENTES
# =========================
def criar_tabela():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS pacientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        idade INTEGER,
        anamnese TEXT,
        sintoma TEXT,
        pa_sistolica INTEGER,
        fc INTEGER,
        temp REAL,
        spo2 INTEGER,
        consciencia TEXT,
        classificacao TEXT,
        atendimento TEXT,
        evolucao TEXT,
        data TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        diagnostico_medico TEXT,
        prescricao TEXT,
        medicacao TEXT,
        procedimentos TEXT,
        exames TEXT,
        evolucao_medica TEXT
    )
    """)

    conn.commit()
    conn.close()

# =========================
# TABELA USUÁRIOS
# =========================
def criar_tabela_usuarios():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        senha TEXT,
        perfil TEXT
    )
    """)

    conn.commit()
    conn.close()

# =========================
# TABELA AUDITORIA
# =========================
def criar_tabela_auditoria():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS auditoria (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario TEXT,
        acao TEXT,
        paciente_id INTEGER,
        dados_antes TEXT,
        dados_depois TEXT,
        data TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()

# =========================
# CRUD PACIENTES
# =========================
def salvar_paciente(dados):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO pacientes (
        nome, idade, anamnese, sintoma,
        pa_sistolica, fc, temp, spo2,
        consciencia, classificacao,
        atendimento, evolucao,
        diagnostico_medico, prescricao, medicacao,
        procedimentos, exames, evolucao_medica
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, dados)

    conn.commit()
    conn.close()

def listar_pacientes():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM pacientes ORDER BY data DESC")
    dados = cursor.fetchall()

    conn.close()
    return dados

def buscar_paciente(nome):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM pacientes WHERE nome LIKE ?", (f"%{nome}%",))
    dados = cursor.fetchall()

    conn.close()
    return dados

def atualizar_paciente_completo(dados):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE pacientes SET
        nome = ?,
        idade = ?,
        anamnese = ?,
        sintoma = ?,
        pa_sistolica = ?,
        fc = ?,
        temp = ?,
        spo2 = ?,
        consciencia = ?,
        classificacao = ?,
        atendimento = ?,
        evolucao = ?,
        diagnostico_medico = ?,
        prescricao = ?,
        medicacao = ?,
        procedimentos = ?,
        exames = ?,
        evolucao_medica = ?
    WHERE id = ?
    """, dados)

    conn.commit()
    conn.close()

def deletar_paciente(id):
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM pacientes WHERE id = ?", (id,))

    conn.commit()
    conn.close()
