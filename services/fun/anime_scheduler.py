"""Sorteia horários aleatórios para envio de anime ao longo do dia."""
import random
from datetime import datetime
from core.db_anime import get_hoje, criar_hoje, ja_enviado, marcar_enviado, limpar_antigos
from config import ANIME_CONFIG


def _sortear_horarios() -> list:
    """Sorteia N horários únicos entre horario_inicio e horario_fim."""
    inicio = ANIME_CONFIG.get("horario_inicio", 8)
    fim = ANIME_CONFIG.get("horario_fim", 23)
    qtd = ANIME_CONFIG.get("vezes_por_dia", 3)

    horarios = set()
    tentativas = 0
    while len(horarios) < qtd and tentativas < 100:
        h = random.randint(inicio, fim - 1)
        m = random.randint(0, 59)
        horarios.add(f"{h:02d}:{m:02d}")
        tentativas += 1

    return sorted(list(horarios))


def deve_enviar_agora() -> bool:
    """Verifica se é hora de enviar um anime agora."""
    if not ANIME_CONFIG.get("ativo", False):
        return False

    agora = datetime.now()
    hhmm = agora.strftime("%H:%M")

    # Garante que os horários do dia foram sorteados
    if not get_hoje():
        limpar_antigos()
        horarios = _sortear_horarios()
        criar_hoje(horarios)
        print(f"🎌 Anime: horários sorteados para hoje → {horarios}")

    # Verifica se algum horário bate com agora (tolerância de 1 minuto)
    hoje = get_hoje()
    if not hoje:
        return False

    import json
    horarios = json.loads(hoje["horarios"])

    for h in horarios:
        hh, mm = map(int, h.split(":"))
        # Se estamos no mesmo minuto e ainda não foi enviado
        if hh == agora.hour and mm == agora.minute and not ja_enviado(h):
            marcar_enviado(h)
            print(f"🎌 Anime: enviando no horário {h}")
            return True

    return False