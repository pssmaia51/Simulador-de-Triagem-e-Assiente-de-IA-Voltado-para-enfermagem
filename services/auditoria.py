from database import conectar
import json

def registrar_log(usuario, acao, paciente_id, antes, depois):

    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO auditoria (
        usuario,
        acao,
        paciente_id,
        dados_antes,
        dados_depois
    )
    VALUES (?, ?, ?, ?, ?)
    """, (
        usuario,
        acao,
        paciente_id,
        json.dumps(antes),
        json.dumps(depois)
    ))

    conn.commit()
    conn.close()


def listar_logs():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM auditoria ORDER BY data DESC")
    logs = cursor.fetchall()

    conn.close()
    return logs

def buscar_logs(usuario=None, data_inicio=None, data_fim=None):

    conn = conectar()
    cursor = conn.cursor()

    query = "SELECT * FROM auditoria WHERE 1=1"
    params = []

    if usuario:
        query += " AND usuario LIKE ?"
        params.append(f"%{usuario}%")

    if data_inicio:
        query += " AND date(data) >= date(?)"
        params.append(data_inicio)

    if data_fim:
        query += " AND date(data) <= date(?)"
        params.append(data_fim)

    query += " ORDER BY data DESC"

    cursor.execute(query, params)
    logs = cursor.fetchall()

    conn.close()
    return logs