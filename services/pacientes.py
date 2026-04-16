from database import (
    salvar_paciente,
    listar_pacientes,
    buscar_paciente,
    atualizar_paciente_completo,
    deletar_paciente
)

# =========================
# VALIDAÇÕES
# =========================
def validar_dados(nome, idade, fc, temp, spo2, pa_sistolica, consciencia):

    erros = []

    if not nome:
        erros.append("Nome é obrigatório")

    if idade <= 0:
        erros.append("Idade inválida")

    if fc <= 0:
        erros.append("Frequência cardíaca inválida")

    if temp < 30 or temp > 45:
        erros.append("Temperatura fora do padrão")

    if spo2 < 0 or spo2 > 100:
        erros.append("SpO2 inválido")

    if pa_sistolica < 50 or pa_sistolica > 250:
        erros.append("PA sistólica fora do padrão")

    if consciencia not in ["normal", "confuso", "inconsciente"]:
        erros.append("Nível de consciência inválido")

    return erros


# =========================
# CLASSIFICAÇÃO (SÓ TRIAGEM)
# =========================
def classificar_risco(temp, fc, spo2, pa_sistolica, consciencia):

    if spo2 < 90 or pa_sistolica < 80 or consciencia == "inconsciente":
        return "🔴 Vermelho"

    elif spo2 < 93 or (80 <= pa_sistolica < 90) or consciencia == "confuso":
        return "🟠 Laranja"

    elif temp >= 38 or fc >= 100 or (90 <= pa_sistolica <= 100):
        return "🟡 Amarelo"

    elif 37 <= temp < 38 or 90 <= fc <= 100 or 95 <= spo2 < 97:
        return "🟢 Verde"

    else:
        return "🔵 Azul"


# =========================
# SALVAR PACIENTE (SEM CLASSIFICAR)
# =========================
def salvar_paciente_service(dados):
    erros = validar_dados(
        dados["nome"],
        dados["idade"],
        dados["fc"],
        dados["temp"],
        dados["spo2"],
        dados["pa_sistolica"],
        dados["consciencia"]
    )

    if erros:
        return False, erros

    salvar_paciente((
        dados["nome"],
        dados["idade"],
        dados["anamnese"],
        dados["sintoma"],
        dados["pa_sistolica"],
        dados["fc"],
        dados["temp"],
        dados["spo2"],
        dados["consciencia"],
        None,     
        dados.get("atendimento"),
        dados.get("evolucao"),
        dados.get("diagnostico_medico"),
        dados.get("prescricao"),
        dados.get("medicacao"),
        dados.get("procedimentos"),
        dados.get("exames"),
        dados.get("evolucao_medica")
    ))

    return True, None



# =========================
# LISTAR
# =========================
def listar_pacientes_service():
    return listar_pacientes()


# =========================
# ATUALIZAR (USADO NA TRIAGEM)
# =========================
def atualizar_paciente_service(dados):
    atualizar_paciente_completo(dados)
    return True


# =========================
# DELETAR
# =========================
def deletar_paciente_service(id):
    deletar_paciente(id)
    return True