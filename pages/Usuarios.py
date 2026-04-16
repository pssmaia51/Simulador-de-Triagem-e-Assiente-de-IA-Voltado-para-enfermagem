import streamlit as st
from auth import verificar_admin, criar_usuario

if "usuario_logado" not in st.session_state:
    st.stop()

user = st.session_state.usuario_logado

if not verificar_admin(user):
    st.stop()

st.title("👤 Usuários")

username = st.text_input("Novo usuário")
senha = st.text_input("Senha", type="password")
perfil = st.selectbox("Perfil", ["enfermeiro", "admin", "medico"])

if st.button("Criar"):
    criar_usuario(username, senha, perfil)
    st.success("Usuario Criado com sucesso")