from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime

from streamlit import user


# =========================
# 📄 PDF INDIVIDUAL (PACIENTE - ENFERMAGEM )
# =========================
def gerar_pdf_paciente(paciente, usuario, caminho="paciente.pdf"):

    doc = SimpleDocTemplate(caminho)
    styles = getSampleStyleSheet()

    elementos = []

    # 🏥 CABEÇALHO
    elementos.append(Paragraph("UNIDADE DE PRONTO ATENDIMENTO FICTICIA", styles["Title"]))
    elementos.append(Paragraph("Simulador de Sistema de Prontuário Eletrônico", styles["Normal"]))
    elementos.append(Spacer(1, 12))

    # 👤 IDENTIFICAÇÃO
    elementos.append(Paragraph(f"<b>Paciente:</b> {paciente[1]}", styles["Normal"]))
    elementos.append(Paragraph(f"<b>Idade:</b> {paciente[2]}", styles["Normal"]))
    elementos.append(Paragraph(f"<b>Data:</b> {paciente[13]}", styles["Normal"]))
    elementos.append(Spacer(1, 10))

    # 🗣️ ANAMNESE
    elementos.append(Paragraph("<b>Anamnese</b>", styles["Heading2"]))
    elementos.append(Paragraph(paciente[3], styles["Normal"]))
    elementos.append(Spacer(1, 10))

    # ⚠️ SINTOMA
    elementos.append(Paragraph("<b>Sintoma Principal</b>", styles["Heading2"]))
    elementos.append(Paragraph(paciente[4], styles["Normal"]))
    elementos.append(Spacer(1, 10))

    # ❤️ SINAIS VITAIS
    elementos.append(Paragraph("<b>Sinais Vitais</b>", styles["Heading2"]))

    tabela_dados = [
        ["PA Sistólica", "FC", "Temp", "SpO2", "Consciência"],
        [paciente[5], paciente[6], paciente[7], paciente[8], paciente[9]]
    ]

    tabela = Table(tabela_dados)
    tabela.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("GRID", (0, 0), (-1, -1), 1, colors.black)
    ]))

    elementos.append(tabela)
    elementos.append(Spacer(1, 10))

    # 🚨 CLASSIFICAÇÃO
    elementos.append(Paragraph("<b>Classificação de Risco</b>", styles["Heading2"]))
    elementos.append(Paragraph(paciente[10], styles["Normal"]))
    elementos.append(Spacer(1, 10))

    # 🏥 ATENDIMENTO
    elementos.append(Paragraph("<b>Atendimento</b>", styles["Heading2"]))
    elementos.append(Paragraph(paciente[11], styles["Normal"]))
    elementos.append(Spacer(1, 10))

    # 📈 EVOLUÇÃO
    elementos.append(Paragraph("<b>Evolução</b>", styles["Heading2"]))
    elementos.append(Paragraph(paciente[12], styles["Normal"]))
    elementos.append(Spacer(1, 20))

    # ✍️ ASSINATURA
    elementos.append(Spacer(1, 30))
    elementos.append(Paragraph("__________________________________", styles["Normal"]))
    elementos.append(Paragraph(f"Responsável: {usuario}", styles["Normal"]))

    doc.build(elementos)

    return caminho

# =========================
# 📄 PDF INDIVIDUAL (PACIENTE - MEDICO )
# =========================

def gerar_pdf_medico(paciente, usuario, caminho="paciente_medico.pdf"):
    doc = SimpleDocTemplate(caminho)
    styles = getSampleStyleSheet()

    elementos = []

    # 🏥 Cabeçalho
    elementos.append(Paragraph("UNIDADE DE PRONTO ATENDIMENTO FICTÍCIA", styles["Title"]))
    elementos.append(Paragraph("Simulador de Sistema de Prontuário Eletrônico", styles["Normal"]))
    elementos.append(Spacer(1, 12))

    # 👤 Identificação
    elementos.append(Paragraph(f"<b>Paciente:</b> {paciente[1]}", styles["Normal"]))
    elementos.append(Paragraph(f"<b>Idade:</b> {paciente[2]}", styles["Normal"]))
    elementos.append(Spacer(1, 10))

    # 📌 Diagnóstico
    elementos.append(Paragraph("<b>Diagnóstico Médico</b>", styles["Heading2"]))
    elementos.append(Paragraph(paciente[13], styles["Normal"]))
    elementos.append(Spacer(1, 10))

    # 💊 Prescrição
    elementos.append(Paragraph("<b>Prescrição</b>", styles["Heading2"]))
    elementos.append(Paragraph(paciente[14], styles["Normal"]))
    elementos.append(Spacer(1, 10))

    # 💉 Medicações
    elementos.append(Paragraph("<b>Medicações</b>", styles["Heading2"]))
    elementos.append(Paragraph(paciente[15], styles["Normal"]))
    elementos.append(Spacer(1, 10))

    # 🛠️ Procedimentos
    elementos.append(Paragraph("<b>Procedimentos</b>", styles["Heading2"]))
    elementos.append(Paragraph(paciente[16], styles["Normal"]))
    elementos.append(Spacer(1, 10))

    # 🧪 Exames
    elementos.append(Paragraph("<b>Exames Solicitados</b>", styles["Heading2"]))
    elementos.append(Paragraph(paciente[17], styles["Normal"]))
    elementos.append(Spacer(1, 10))

    # 📈 Evolução Médica
    elementos.append(Paragraph("<b>Evolução Médica</b>", styles["Heading2"]))
    elementos.append(Paragraph(paciente[18], styles["Normal"]))
    elementos.append(Spacer(1, 20))

    # ✍️ Assinatura
    elementos.append(Spacer(1, 30))
    elementos.append(Paragraph("__________________________________", styles["Normal"]))
    elementos.append(Paragraph(f"Profissional: {usuario}", styles["Normal"]))

    doc.build(elementos)

    return caminho



# =========================
# 📊 PDF LISTAGEM (GENÉRICO)
# =========================
def gerar_pdf_tabela(df, titulo, usuario, caminho="relatorio.pdf"):

    doc = SimpleDocTemplate(caminho)
    styles = getSampleStyleSheet()

    elementos = []

    # 📌 TÍTULO
    elementos.append(Paragraph(f"<b>{titulo}</b>", styles["Title"]))
    elementos.append(Spacer(1, 10))

    # 📅 DATA
    data_geracao = datetime.now().strftime("%d/%m/%Y %H:%M")
    elementos.append(Paragraph(f"Gerado em: {data_geracao}", styles["Normal"]))
    elementos.append(Spacer(1, 10))

    # 📊 TABELA
    dados = [df.columns.tolist()] + df.values.tolist()

    tabela = Table(dados)
    tabela.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ("ALIGN", (0, 0), (-1, -1), "CENTER")
    ]))

    elementos.append(tabela)
    elementos.append(Spacer(1, 20))

    # ✍️ ASSINATURA
    elementos.append(Paragraph("______________________________", styles["Normal"]))
    elementos.append(Paragraph(f"Gerado por: {usuario}", styles["Normal"]))

    doc.build(elementos)

    return caminho