import streamlit as st
from services.pacientes import salvar_paciente_service

if "usuario_logado" not in st.session_state:
    st.stop()

st.title("🧾 Abertura de Atendimento")

st.subheader("Dados iniciais")

nome = st.text_input("Nome do paciente")
idade = st.number_input("Idade", 0, 120)

if st.button("📌 Abrir Atendimento"):

    dados = {
        "nome": nome,
        "idade": idade,
        "anamnese": "",
        "sintoma": "",
        "pa_sistolica": 120,
        "fc": 80,
        "temp": 36.5,
        "spo2": 98,
        "consciencia": "normal",
        "atendimento": "",
        "evolucao": ""
    }

    sucesso, retorno = salvar_paciente_service(dados)

    if sucesso:
        st.session_state.atendimento_aberto = True
        st.session_state.nome_paciente = nome

        st.success("Atendimento aberto com sucesso!")

        # 👉 REDIRECIONA PRA TRIAGEM
        st.switch_page("pages/Triagem.py")

    else:
        for erro in retorno:
            st.error(erro)