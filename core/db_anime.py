"""Guarda os horários sorteados para envio de anime."""
import json
from datetime import datetime, date
from .database import conectar


TABELAS = [
    """CREATE TABLE IF NOT EXISTS anime_schedule (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        data TEXT UNIQUE,
        horarios TEXT,
        enviados TEXT DEFAULT '[]'
    )"""
]


def get_hoje():
    """Retorna os horários sorteados para hoje (ou cria se não existir)."""
    hoje = date.today().isoformat()
    with conectar() as conn:
        row = conn.execute("SELECT * FROM anime_schedule WHERE data = ?", (hoje,)).fetchone()
        if row:
            return dict(row)
    return None


def criar_hoje(horarios: list):
    """Cria os horários sorteados para hoje."""
    hoje = date.today().isoformat()
    with conectar() as conn:
        conn.execute("""INSERT OR REPLACE INTO anime_schedule
            (data, horarios, enviados) VALUES (?, ?, '[]')""",
            (hoje, json.dumps(horarios)))
        conn.commit()


def marcar_enviado(horario: str):
    """Marca um horário como já enviado."""
    hoje = date.today().isoformat()
    with conectar() as conn:
        row = conn.execute("SELECT enviados FROM anime_schedule WHERE data = ?", (hoje,)).fetchone()
        if not row:
            return
        enviados = json.loads(row["enviados"])
        if horario not in enviados:
            enviados.append(horario)
        conn.execute("UPDATE anime_schedule SET enviados = ? WHERE data = ?",
                     (json.dumps(enviados), hoje))
        conn.commit()


def ja_enviado(horario: str) -> bool:
    """Verifica se já enviou neste horário hoje."""
    hoje = date.today().isoformat()
    with conectar() as conn:
        row = conn.execute("SELECT enviados FROM anime_schedule WHERE data = ?", (hoje,)).fetchone()
        if not row:
            return False
        return horario in json.loads(row["enviados"])


def limpar_antigos():
    """Remove registros de dias anteriores (economia de espaço)."""
    hoje = date.today().isoformat()
    with conectar() as conn:
        conn.execute("DELETE FROM anime_schedule WHERE data < ?", (hoje,))
        conn.commit()