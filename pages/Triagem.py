import streamlit as st
from datetime import datetime
from groq import Groq

from services.pacientes import (
    listar_pacientes_service,
    atualizar_paciente_service,
    classificar_risco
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

st.title("🏥 Triagem Clínica")

# =========================
# 🔎 LISTA
# =========================
pacientes = listar_pacientes_service()

# 🚨 FILA = NÃO TRIADOS
fila = [p for p in pacientes if p[10] in [None, ""]]

st.subheader("📋 Fila de Triagem")

if fila:
    for p in fila:
        col1, col2 = st.columns([4, 1])

        with col1:
            st.write(f"👤 {p[1]} | {p[4] or 'Sem sintoma'}")

        with col2:
            if st.button("▶️ Triar", key=f"triar_{p[0]}"):
                st.session_state.paciente_id_aberto = p[0]
                st.rerun()
else:
    st.success("✅ Nenhum paciente aguardando triagem")

# =========================
# BLOQUEIO
# =========================
if "paciente_id_aberto" not in st.session_state:
    st.info("Selecione um paciente para iniciar triagem.")
    st.stop()

# =========================
# PACIENTE
# =========================
paciente = next(
    (p for p in pacientes if p[0] == st.session_state.paciente_id_aberto),
    None
)

if not paciente:
    st.error("Paciente não encontrado.")
    st.stop()

st.divider()

st.subheader(f"👤 {paciente[1]} | Idade: {paciente[2]}")

# =========================
# CAMPOS
# =========================
anamnese = st.text_area("Anamnese", value=paciente[3] or "")
sintoma = st.text_input("Sintoma", value=paciente[4] or "")

pa_sistolica = st.number_input("PA Sistólica", 50, 250, value=int(paciente[5] or 120))
fc = st.number_input("FC", 0, 200, value=int(paciente[6] or 80))
temp = st.number_input("Temp", 30.0, 45.0, value=float(paciente[7] or 36.5))
spo2 = st.number_input("SpO2", 0, 100, value=int(paciente[8] or 98))

consciencia = st.selectbox(
    "Consciência",
    ["normal", "confuso", "inconsciente"],
    index=["normal", "confuso", "inconsciente"].index(paciente[9] or "normal")
)

atendimento = st.text_area("Atendimento", value=paciente[11] or "")
evolucao = st.text_area("Evolução", value=paciente[12] or "")

diagnostico_medico = st.text_area("Diagnóstico Médico", value=paciente[13] or "")
prescricao = st.text_area("Prescrição", value=paciente[14] or "")
medicacao = st.text_area("Medicações", value=paciente[15] or "")
procedimentos = st.text_area("Procedimentos", value=paciente[16] or "")
exames = st.text_area("Exames Solicitados", value=paciente[17] or "")
evolucao_medica = st.text_area("Evolução Médica", value=paciente[18] or "")


# =========================
# CLASSIFICAR
# =========================
if st.button("📊 Classificar"):
    st.session_state.classificacao = classificar_risco(
        temp, fc, spo2, pa_sistolica, consciencia
    )

# =========================
# RESULTADO
# =========================
if "classificacao" in st.session_state:

    classificacao = st.session_state.classificacao
    st.success(f"{classificacao}")

    col1, col2 = st.columns(2)

    # 💾 FINALIZAR
    with col1:
        if st.button("💾 Finalizar Triagem"):

            atualizar_paciente_service((
                paciente[1],
                paciente[2],
                anamnese,
                sintoma,
                pa_sistolica,
                fc,
                temp,
                spo2,
                consciencia,
                classificacao,
                atendimento,
                evolucao,
                diagnostico_medico,
                prescricao,
                medicacao,
                procedimentos,
                exames,
                evolucao_medica,
                paciente[0]
            ))

            registrar_log(user[1], "UPDATE", paciente[0], {}, {})

            st.success("Triagem finalizada!")

            # PDF
            paciente_pdf = [
                paciente[0],
                paciente[1],
                paciente[2],
                anamnese,
                sintoma,
                pa_sistolica,
                fc,
                temp,
                spo2,
                consciencia,
                classificacao,
                atendimento,
                evolucao,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ]

            caminho = gerar_pdf_paciente(paciente_pdf, usuario=user[1])

            with open(caminho, "rb") as f:
                st.download_button("📄 Baixar PDF", f)

            # REMOVE DA FILA
            del st.session_state["paciente_id_aberto"]
            st.rerun()

    # 🤖 IA
    with col2:
        if st.button("🤖 IA"):
            if not api_key:
                st.warning("Informe API Key")
                st.stop()

            client = Groq(api_key=api_key)

            resp = client.chat.completions.create(
                messages=[{"role": "user", "content": f"{sintoma}"}],
                model="openai/gpt-oss-20b"
            )

            st.markdown(resp.choices[0].message.content)