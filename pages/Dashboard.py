import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from services.pacientes import listar_pacientes_service

# 🔒 LOGIN
if "usuario_logado" not in st.session_state:
    st.stop()

st.title("📊 Dashboard Clínico")

pacientes = listar_pacientes_service()

if not pacientes:
    st.warning("Sem dados ainda.")
    st.stop()

df = pd.DataFrame(pacientes, columns=[
    "ID", "Nome", "Idade", "Anamnese", "Sintoma",
    "PA Sistólica", "FC", "Temp", "SpO2", "Consciência",
    "Classificação", "Atendimento", "Evolução", "Data", 
    "diagnostico_medico", "prescricao", "medicacao",
    "procedimentos", "exames", "evolucao_medica"
])

df["Data"] = pd.to_datetime(df["Data"])

# =========================
# 📊 MÉTRICAS
# =========================
st.subheader("📌 Indicadores")

total = len(df)
criticos = df[df["Classificação"].isin(["🔴 Vermelho", "🟠 Laranja"])].shape[0]
media_idade = int(df["Idade"].mean())

col1, col2, col3 = st.columns(3)

col1.metric("Total de Atendimentos", total)
col2.metric("Casos Críticos", criticos)
col3.metric("Média de Idade", media_idade)

# =========================
# 📈 CLASSIFICAÇÃO
# =========================
st.subheader("🚦 Distribuição por Risco")

class_count = df["Classificação"].value_counts()

# Cores personalizadas por risco
cores = {
    "🔴 Vermelho": "red",
    "🟠 Laranja": "orange",
    "🟡 Amarelo": "yellow",
    "🟢 Verde": "green",
    "🔵 Azul": "blue"
}

colors = [cores.get(c, "gray") for c in class_count.index]

# Percentuais
percentuais = (class_count / class_count.sum()) * 100

# Criar gráfico customizado
fig, ax = plt.subplots()
bars = ax.bar(class_count.index, percentuais, color=colors)

# Adicionar rótulos acima das barras
for bar, pct in zip(bars, percentuais):
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height(),
        f"{pct:.1f}%",
        ha="center",
        va="bottom",
        fontsize=10,
        fontweight="bold"
    )

ax.set_ylabel("Percentual (%)")
ax.set_title("Distribuição por Risco")
st.pyplot(fig)

# =========================
# 📅 ATENDIMENTOS POR DIA
# =========================
st.subheader("📅 Atendimentos por Data")

df_data = df.groupby(df["Data"].dt.date).size()
st.line_chart(df_data)

# =========================
# 📊 FILTRO AVANÇADO
# =========================
st.subheader("🔎 Filtro Clínico")

col1, col2 = st.columns(2)

with col1:
    filtro_risco = st.multiselect(
        "Classificação",
        df["Classificação"].unique()
    )

with col2:
    idade_min = st.slider("Idade mínima", 0, 100, 0)

df_filtro = df.copy()

if filtro_risco:
    df_filtro = df_filtro[df_filtro["Classificação"].isin(filtro_risco)]

df_filtro = df_filtro[df_filtro["Idade"] >= idade_min]

st.dataframe(df_filtro[[
    "Nome", "Idade", "Sintoma", "Classificação", "Data"
]], use_container_width=True)
