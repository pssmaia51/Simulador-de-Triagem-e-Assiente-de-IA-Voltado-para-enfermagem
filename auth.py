import hashlib
from database import conectar

# =========================
# HASH DE SENHA
# =========================
def hash_senha(senha):
    return hashlib.sha256(senha.encode()).hexdigest()

# =========================
# CRIAR USUÁRIO
# =========================
def criar_usuario(username, senha, perfil):
    conn = conectar()
    cursor = conn.cursor()

    senha_hash = hash_senha(senha)

    try:
        cursor.execute("""
        INSERT INTO usuarios (username, senha, perfil)
        VALUES (?, ?, ?)
        """, (username, senha_hash, perfil))

        conn.commit()
        return True

    except Exception as e:
        return False

    finally:
        conn.close()

# =========================
# AUTENTICAR USUÁRIO
# =========================
def autenticar_usuario(username, senha):
    conn = conectar()
    cursor = conn.cursor()

    senha_hash = hash_senha(senha)

    cursor.execute("""
    SELECT * FROM usuarios
    WHERE username = ? AND senha = ?
    """, (username, senha_hash))

    user = cursor.fetchone()
    conn.close()

    return user

# =========================
# CRIAR ADMIN PADRÃO
# =========================
def criar_admin_padrao():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM usuarios WHERE username = 'admin'")
    admin = cursor.fetchone()

    if not admin:
        criar_usuario("admin", "admin123", "admin")

    conn.close()

# =========================
# PERMISSÕES
# =========================
def verificar_admin(user):
    return user and user[3] == "admin"

def verificar_enfermeiro(user):
    return user and user[3] == "enfermeiro"