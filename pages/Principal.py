import streamlit as st
from groq import Groq

if "usuario_logado" not in st.session_state:
    st.stop()

st.title("🏠 Assistente de Enfermagem")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "prompt_extra" not in st.session_state:
    st.session_state.prompt_extra = ""

api_key = st.session_state.get("api_key", "")
# api_key = st.text_input("API Key", type="password")

col1, col2, col3, col4 = st.columns(4)

if col1.button("📘 Explicar"):
    st.session_state.prompt_extra = "Explique: "

if col2.button("📝 Relatório"):
    st.session_state.prompt_extra = "Crie relatório: "

if col3.button("🧪 Caso clínico"):
    st.session_state.prompt_extra = "Crie caso clínico: "

if col4.button("📊 Atendimento"):
    st.session_state.prompt_extra = "Simule atendimento: "

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

entrada = st.chat_input("Pergunte...")

if entrada:

    client = Groq(api_key=api_key)

    prompt = st.session_state.prompt_extra + entrada
    st.session_state.prompt_extra = ""

    resposta = client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model="openai/gpt-oss-20b"
    )

    texto = resposta.choices[0].message.content

    st.chat_message("assistant").markdown(texto)

    st.session_state.messages.append({"role": "assistant", "content": texto})