import streamlit as st
from database import criar_tabela, criar_tabela_usuarios, criar_tabela_auditoria
from auth import autenticar_usuario, criar_usuario, criar_admin_padrao, verificar_admin

# =========================
# CONFIG
# =========================
st.set_page_config(page_title="Sistema Enfermagem", layout="wide")

criar_tabela()
criar_tabela_usuarios()
criar_tabela_auditoria()
criar_admin_padrao()

# =========================
# API KEY GLOBAL
# =========================
def carregar_api_key():
    try:
        with open("chave.txt", "r", encoding="utf-8") as f:
            return f.read().strip()
    except:
        return ""

if "api_key" not in st.session_state:
    st.session_state.api_key = carregar_api_key()

# =========================
# LOGIN
# =========================
if "usuario_logado" not in st.session_state:
    st.session_state.usuario_logado = None

if not st.session_state.usuario_logado:

    st.title("🔐 Login")

    user = st.text_input("Usuário")
    senha = st.text_input("Senha", type="password")

    if st.button("Entrar"):
        u = autenticar_usuario(user, senha)
        if u:
            st.session_state.usuario_logado = u
            st.rerun()
        else:
            st.error("Login inválido")

    st.stop()

# =========================
# SIDEBAR
# =========================
user = st.session_state.usuario_logado

st.sidebar.success(f"👤 {user[1]} ({user[3]})")

if st.sidebar.button("Sair"):
    st.session_state.usuario_logado = None
    st.rerun()

# API KEY
st.sidebar.markdown("### 🔑 API")

st.session_state.api_key = st.sidebar.text_input(
    "API Key",
    value=st.session_state.api_key,
    type="password"
)

# ADMIN
if verificar_admin(user):
    st.sidebar.markdown("### 👤 Criar usuário")

    new_user = st.sidebar.text_input("Novo usuário")
    new_pass = st.sidebar.text_input("Senha", type="password")
    perfil = st.sidebar.selectbox("Perfil", ["admin", "enfermeiro"])

    if st.sidebar.button("Criar"):
        criar_usuario(new_user, new_pass, perfil)

# =========================
# HOME
# =========================
st.title("Simulador de Triagem e Atendimentos")
st.title("de Urgencia e Emergencia")

st.markdown("""
### Bem-vindo ao sistema

- Atendimento clínico
- Gestão de pacientes
- Auditoria
- IA integrada
""")