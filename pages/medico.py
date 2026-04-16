import streamlit as st
from datetime import datetime
from groq import Groq

from services.pacientes import (
    listar_pacientes_service,
    atualizar_paciente_service
)

from services.auditoria import registrar_log
from services.pdf_service import gerar_pdf_paciente


# =========================
# 🔒 SEGURANÇA
# =========================
if "usuario_logado" not in st.session_state:
    st.stop()

user = st.session_state.usuario_logado
api_key = st.session_state.get("api_key", "")

# 🚨 SOMENTE MÉDICO OU ADMIN
if user[3] not in ["medico", "admin"]:
    st.error("Acesso restrito a médicos.")
    st.stop()

st.title("🧑‍⚕️ Atendimento Médico")

# =========================
# 🔎 LISTAR PACIENTES TRIADOS
# =========================
pacientes = listar_pacientes_service()

# 👉 SOMENTE TRIADOS
pacientes_medico = [p for p in pacientes if p[10] not in [None, ""]]

st.subheader("📋 Pacientes aguardando médico")

if pacientes_medico:
    for p in pacientes_medico:
        col1, col2 = st.columns([4, 1])

        with col1:
            st.write(f"👤 {p[1]} | {p[4]} | {p[10]}")

        with col2:
            if st.button("▶️ Atender", key=f"med_{p[0]}"):
                st.session_state.paciente_medico_id = p[0]
                st.rerun()
else:
    st.success("✅ Nenhum paciente aguardando atendimento médico")

# =========================
# BLOQUEIO
# =========================
if "paciente_medico_id" not in st.session_state:
    st.info("Selecione um paciente para atendimento.")
    st.stop()

# =========================
# BUSCAR PACIENTE
# =========================
paciente = next(
    (p for p in pacientes if p[0] == st.session_state.paciente_medico_id),
    None
)

if not paciente:
    st.error("Paciente não encontrado.")
    st.stop()

st.divider()

# =========================
# DADOS DO PACIENTE
# =========================
st.subheader(f"👤 {paciente[1]} | Idade: {paciente[2]}")

st.markdown(f"**Sintoma:** {paciente[4]}")
st.markdown(f"**Classificação:** {paciente[10]}")

# 🚨 ALERTA CRÍTICO
if "🔴" in str(paciente[10]):
    st.error("🚨 PACIENTE EM ESTADO CRÍTICO")

# =========================
# CAMPOS MÉDICOS
# =========================
st.subheader("Conduta Médica")

diagnostico = st.text_area("Diagnóstico Médico")
prescricao = st.text_area("Prescrição")
medicacao = st.text_area("Medicações")
procedimentos = st.text_area("Procedimentos")
exames = st.text_area("Exames solicitados")
evolucao_medica = st.text_area("Evolução Médica")

col1, col2 = st.columns(2)

# =========================
# 💾 SALVAR ATENDIMENTO MÉDICO
# =========================
with col1:
    if st.button("💾 Finalizar Atendimento", use_container_width=True):

        atualizar_paciente_service((
            paciente[1],  # nome
            paciente[2],  # idade
            paciente[3],  # anamnese
            paciente[4],  # sintoma
            paciente[5],  # pa
            paciente[6],  # fc
            paciente[7],  # temp
            paciente[8],  # spo2
            paciente[9],  # consciencia
            paciente[10], # classificacao

            paciente[11], # atendimento enfermagem (mantém)
            paciente[12], # evolução enfermagem (mantém)

            diagnostico,      
            prescricao,
            medicacao,
            procedimentos,
            exames,
            evolucao_medica,

            paciente[0]  
        ))

        st.success("✅ Atendimento médico finalizado!")

        from datetime import datetime
from services.pdf_service import gerar_pdf_medico

# 📄 PDF MÉDICO
if st.button("📄 Gerar Prontuário Médico", use_container_width=True):

    paciente_pdf = [
        paciente[0],  # id
        paciente[1],  # nome
        paciente[2],  # idade

        None, None, None, None, None, None, None, None, None, None,  # 👈 placeholders

        diagnostico,     # [13]
        prescricao,      # [14]
        medicacao,       # [15]
        procedimentos,   # [16]
        exames,          # [17]
        evolucao_medica  # [18]
    ]

    try:
        caminho = gerar_pdf_medico(paciente_pdf, usuario=user[1])

        with open(caminho, "rb") as f:
            st.download_button(
                "📥 Baixar PDF Médico",
                f,
                file_name=f"prontuario_medico_{paciente[0]}.pdf",
                use_container_width=True
            )

    except Exception as e:
        st.error(f"Erro ao gerar PDF: {e}")

# =========================
# 🤖 IA MÉDICA
# =========================
with col2:
    if st.button("🤖 IA Clínica", use_container_width=True):

        if not api_key:
            st.warning("Informe API Key")
            st.stop()

        client = Groq(api_key=api_key)

        prompt = f"""
Paciente: {paciente[1]}
Idade: {paciente[2]}
Sintoma: {paciente[4]}
Classificação: {paciente[10]}

Sinais vitais:
PA: {paciente[5]}
FC: {paciente[6]}
Temp: {paciente[7]}
SpO2: {paciente[8]}

Responda estruturado:
1. CID-10 (código + descrição)
2. Diagnóstico diferencial
3. Conduta médica
4. Medicação sugerida
5. Exames necessários
6. Risco clínico
"""

        resposta = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "Médico especialista"},
                {"role": "user", "content": prompt}
            ],
            model="openai/gpt-oss-20b"
        )

        st.markdown(resposta.choices[0].message.content)