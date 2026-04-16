import streamlit as st
import pandas as pd

from services.auditoria import buscar_logs
from services.pdf_service import gerar_pdf_tabela

# 🔒 PROTEÇÃO LOGIN
if "usuario_logado" not in st.session_state:
    st.stop()

user = st.session_state.usuario_logado

# 🔒 BLOQUEIO PARA NÃO-ADMIN
if user[3] != "admin":
    st.error("Acesso restrito a administradores.")
    st.stop()

st.title("📜 Auditoria do Sistema")

# =========================
# 🔎 FILTRO
# =========================
st.subheader("🔎 Buscar Logs")

# ✅ FUNÇÃO LIMPAR (PADRÃO CORRETO)
def limpar_filtros_auditoria():
    st.session_state["a_user"] = ""
    st.session_state["a_ini"] = None
    st.session_state["a_fim"] = None

col1, col2, col3, col4 = st.columns(4)

with col1:
    usuario = st.text_input("Usuário", key="a_user")

with col2:
    data_inicio = st.date_input("Data início", key="a_ini")

with col3:
    data_fim = st.date_input("Data fim", key="a_fim")

with col4:
    st.button("🧹 Limpar filtros", on_click=limpar_filtros_auditoria)

# =========================
# ⚠️ VALIDAÇÃO DATA
# =========================
erro_data = False

if data_inicio and data_fim:
    if data_inicio > data_fim:
        st.error("Data inicial não pode ser maior que a final.")
        erro_data = True

# =========================
# 📊 BUSCA
# =========================
if not erro_data:

    logs = buscar_logs(
        usuario=usuario or None,
        data_inicio=str(data_inicio) if data_inicio else None,
        data_fim=str(data_fim) if data_fim else None
    )

    if logs:

        df = pd.DataFrame(logs, columns=[
            "ID",
            "Usuário",
            "Ação",
            "Paciente ID",
            "Antes",
            "Depois",
            "Data"
        ])

        # 🔥 CONVERSÃO DATA
        df["Data"] = pd.to_datetime(df["Data"])

        # 📅 FILTRO DATA (GARANTIA)
        if data_inicio:
            df = df[df["Data"] >= pd.to_datetime(data_inicio)]

        if data_fim:
            df = df[df["Data"] <= pd.to_datetime(data_fim) + pd.Timedelta(days=1)]

        if not df.empty:
            st.dataframe(df, use_container_width=True)

            if st.button("📄 Gerar PDF da auditoria"):
                caminho = gerar_pdf_tabela(
                    df,
                    "Relatório de Auditoria",
                    usuario=user[1]
                )

                with open(caminho, "rb") as f:
                    st.download_button(
                        "📥 Baixar PDF",
                        f,
                        file_name="auditoria.pdf"
                    )
        else:
            st.info("Nenhum log encontrado.")
    else:
        st.info("Nenhum log encontrado.")
