import streamlit as st
import pandas as pd
from groq import Groq

from services.pacientes import (
    listar_pacientes_service,
    atualizar_paciente_service,
    deletar_paciente_service
)

from services.auditoria import registrar_log
from services.pdf_service import gerar_pdf_tabela


# 🔒 PROTEÇÃO LOGIN
if "usuario_logado" not in st.session_state:
    st.stop()

user = st.session_state.usuario_logado
api_key = st.session_state.get("api_key", "")

st.title("📋 Pacientes")

# =========================
# 🔎 FILTRO
# =========================
st.subheader("🔎 Buscar Pacientes")

def limpar_filtros():
    st.session_state["busca_nome"] = ""
    st.session_state["busca_data_inicio"] = None
    st.session_state["busca_data_fim"] = None

col1, col2, col3, col4 = st.columns(4)

with col1:
    busca_nome = st.text_input("Nome", key="busca_nome")

with col2:
    data_inicio = st.date_input("Data início", key="busca_data_inicio")

with col3:
    data_fim = st.date_input("Data fim", key="busca_data_fim")

with col4:
    st.button("🧹 Limpar", on_click=limpar_filtros)

# =========================
# 📊 LISTAGEM
# =========================
pacientes = listar_pacientes_service()

if pacientes:

    df = pd.DataFrame(pacientes, columns=[
        "ID", "Nome", "Idade", "Anamnese", "Sintoma",
        "PA Sistólica", "FC", "Temp", "SpO2", "Consciência",
        "Classificação", "Atendimento", "Evolução", "Data", 
        "diagnostico_medico", "prescricao", "medicacao",
        "procedimentos", "exames", "evolucao_medica"
    ])    
        

    df["Data"] = pd.to_datetime(df["Data"])

    # 🔎 FILTROS
    if busca_nome:
        df = df[df["Nome"].str.contains(busca_nome, case=False, na=False)]

    if data_inicio:
        df = df[df["Data"] >= pd.to_datetime(data_inicio)]

    if data_fim:
        df = df[df["Data"] <= pd.to_datetime(data_fim) + pd.Timedelta(days=1)]

    # =========================
    # RESULTADO
    # =========================
    if not df.empty:

        colunas_view = ["ID", "Nome", "Sintoma", "Classificação", "Data"]
        df_view = df[colunas_view].copy()

        # 📅 FORMATAR DATA
        df_view["Data"] = df_view["Data"].dt.strftime("%d/%m/%Y %H:%M")

        # 🚨 ALERTA VISUAL
        def destacar_risco(row):
            if "🔴" in row["Classificação"]:
                return ["background-color: #ff4d4d"] * len(row)
            elif "🟠" in row["Classificação"]:
                return ["background-color: #ffa64d"] * len(row)
            elif "🟡" in row["Classificação"]:
                return ["background-color: #ffff99"] * len(row)
            else:
                return [""] * len(row)

        st.dataframe(
            df_view.style.apply(destacar_risco, axis=1),
            use_container_width=True
        )

        # 🚨 ALERTA TEXTO
        if any(df["Classificação"].str.contains("🔴")):
            st.error("🚨 EXISTEM PACIENTES EM ESTADO CRÍTICO (VERMELHO)")

        # 📄 PDF
        if st.button("📄 Gerar PDF da lista"):

            caminho = gerar_pdf_tabela(
                df_view,
                "Lista de Pacientes",
                user[1]
            )

            with open(caminho, "rb") as f:
                st.download_button(
                    "📥 Baixar PDF",
                    f,
                    file_name="pacientes_filtrados.pdf"
                )

    else:
        st.info("Nenhum paciente encontrado.")

else:
    st.info("Nenhum paciente cadastrado.")


# =========================
# ✏️ EDITAR (COM PERMISSÃO)
# =========================
st.divider()
st.subheader("✏️ Editar Paciente")

id_update = st.number_input("ID do paciente", 0)

if id_update > 0:

    paciente = [p for p in pacientes if p[0] == id_update]

    if paciente:

        p = paciente[0]

        nome = st.text_input("Nome", value=p[1])
        idade = st.number_input("Idade", 0, 120, value=p[2])
        anamnese = st.text_area("Anamnese", value=p[3])
        sintoma = st.text_input("Sintoma", value=p[4])

        pa = st.text_input("PA", value=p[5])
        fc = st.number_input("FC", 0, 200, value=p[6])
        temp = st.number_input("Temp", 30.0, 45.0, value=p[7])
        spo2 = st.number_input("SpO2", 0, 100, value=p[8])

        consciencia = st.selectbox(
            "Consciência",
            ["normal", "confuso", "inconsciente"],
            index=["normal", "confuso", "inconsciente"].index(p[9])
        )

        classificacao = st.text_input("Classificação", value=p[10])

        # 🔒 REGRA DE PERMISSÃO
        if user[3] in ["admin", "medico"]:
            atendimento = st.text_area("Atendimento", value=p[11])
            evolucao = st.text_area("Evolução", value=p[12])
        else:
            st.warning("Você só pode visualizar evolução")
            atendimento = p[11]
            evolucao = p[12]
            st.text_area("Atendimento", value=atendimento, disabled=True)
            st.text_area("Evolução", value=evolucao, disabled=True)

        col1, col2 = st.columns(2)

        # 💾 SALVAR
        with col1:
            if st.button("💾 Salvar edição"):

                antes = {"nome": p[1]}

                atualizar_paciente_service((
                    nome, idade, anamnese, sintoma,
                    pa, fc, temp, spo2, consciencia,
                    classificacao, atendimento,
                    evolucao, id_update
                ))

                registrar_log(user[1], "UPDATE", id_update, antes, {"nome": nome})

                st.success("Paciente atualizado!")

        # 🤖 IA
        with col2:
            if st.button("🤖 Diagnóstico com IA"):

                if not api_key:
                    st.warning("Informe API Key")
                    st.stop()

                client = Groq(api_key=api_key)

                prompt = f"""
Paciente: {nome}
Idade: {idade}
Sintoma: {sintoma}
Classificação: {classificacao}

Faça diagnóstico NANDA + conduta.
"""

                resposta = client.chat.completions.create(
                    messages=[{"role": "user", "content": prompt}],
                    model="openai/gpt-oss-20b"
                )

                st.markdown(resposta.choices[0].message.content)


# =========================
# 🗑️ DELETE (SÓ ADMIN)
# =========================
st.divider()
st.subheader("🗑️ Excluir Paciente")

if user[3] == "admin":

    id_delete = st.number_input("ID para excluir", 0, key="delete_id")

    if id_delete > 0:
        if st.button("Excluir"):

            registrar_log(user[1], "DELETE", id_delete, {}, {})
            deletar_paciente_service(id_delete)

            st.success("Paciente excluído!")

else:
    st.warning("Apenas administradores podem excluir pacientes.")