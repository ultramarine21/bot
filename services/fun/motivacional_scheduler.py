"""Sorteia e controla os horários diários de mensagens motivacionais."""
import json
import random
from datetime import date, datetime

from config import MOTIVACIONAL_CONFIG
from core.database import conectar


TABELAS = [
    """CREATE TABLE IF NOT EXISTS motivacional_schedule (
        data TEXT PRIMARY KEY,
        horarios TEXT NOT NULL,
        enviados TEXT NOT NULL DEFAULT '[]'
    )"""
    ,"""CREATE TABLE IF NOT EXISTS mensagens_motivacionais_enviadas (
        frase_id INTEGER PRIMARY KEY,
        enviado_em TEXT NOT NULL
    )"""
]


def sistema_ativo() -> bool:
    with conectar() as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS motivacional_config (chave TEXT PRIMARY KEY, valor TEXT NOT NULL)")
        row = conn.execute("SELECT valor FROM motivacional_config WHERE chave='ativo'").fetchone()
        if row is not None:
            return row["valor"] == "1"
        ativo = bool(MOTIVACIONAL_CONFIG.get("ativo", False))
        conn.execute("INSERT OR IGNORE INTO motivacional_config (chave,valor) VALUES ('ativo',?)", ("1" if ativo else "0",))
        return ativo


def definir_sistema_ativo(ativo: bool) -> None:
    with conectar() as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS motivacional_config (chave TEXT PRIMARY KEY, valor TEXT NOT NULL)")
        conn.execute("INSERT INTO motivacional_config (chave,valor) VALUES ('ativo',?) ON CONFLICT(chave) DO UPDATE SET valor=excluded.valor", ("1" if ativo else "0",))


def escolher_frase() -> str:
    """Escolhe sem repetição até percorrer todo o corpus; o estado sobrevive a reinícios."""
    from services.fun.jokes import FRASES_MOTIVACIONAIS

    with conectar() as conn:
        conn.execute("BEGIN IMMEDIATE")
        usados = {row[0] for row in conn.execute("SELECT frase_id FROM mensagens_motivacionais_enviadas")}
        disponiveis = [idx for idx in range(len(FRASES_MOTIVACIONAIS)) if idx not in usados]
        if not disponiveis:
            conn.execute("DELETE FROM mensagens_motivacionais_enviadas")
            disponiveis = list(range(len(FRASES_MOTIVACIONAIS)))
        indice = random.choice(disponiveis)
        conn.execute(
            "INSERT INTO mensagens_motivacionais_enviadas (frase_id,enviado_em) VALUES (?,?)",
            (indice, datetime.now().isoformat()),
        )
        return FRASES_MOTIVACIONAIS[indice]


def _sortear_horarios() -> list[str]:
    inicio = max(0, min(23, int(MOTIVACIONAL_CONFIG.get("horario_inicio", 8))))
    fim = max(0, min(24, int(MOTIVACIONAL_CONFIG.get("horario_fim", 23))))
    quantidade = max(0, int(MOTIVACIONAL_CONFIG.get("vezes_por_dia", 1)))
    horas = list(range(inicio, fim))
    if not horas or quantidade == 0:
        return []
    return sorted(
        f"{minuto // 60:02d}:{minuto % 60:02d}"
        for minuto in random.sample(range(inicio * 60, fim * 60), min(quantidade, (fim - inicio) * 60))
    )


def _obter_hoje():
    hoje = date.today().isoformat()
    with conectar() as conn:
        row = conn.execute(
            "SELECT horarios, enviados FROM motivacional_schedule WHERE data = ?", (hoje,)
        ).fetchone()
        if row:
            return json.loads(row["horarios"]), json.loads(row["enviados"])
        horarios = _sortear_horarios()
        conn.execute(
            "INSERT INTO motivacional_schedule (data, horarios) VALUES (?, ?)",
            (hoje, json.dumps(horarios)),
        )
        conn.execute("DELETE FROM motivacional_schedule WHERE data < ?", (hoje,))
        return horarios, []


def deve_enviar_agora() -> bool:
    if not sistema_ativo():
        return False
    agora = datetime.now()
    horarios, enviados = _obter_hoje()
    horario_atual = agora.strftime("%H:%M")
    if horario_atual not in horarios or horario_atual in enviados:
        return False
    enviados.append(horario_atual)
    with conectar() as conn:
        conn.execute(
            "UPDATE motivacional_schedule SET enviados = ? WHERE data = ?",
            (json.dumps(enviados), date.today().isoformat()),
        )
    return True
