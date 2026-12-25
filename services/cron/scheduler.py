import asyncio
from datetime import datetime
import json
from config import CRON_JOBS
from core.db_cron import get, criar, atualizar, foi_removido
from .executor import executar_job


def horario_fixo_devido(horarios, agora, ultimo_horario):
    """Um horário fixo deve poder disparar uma vez por dia/minuto configurado."""
    hhmm = agora.strftime("%H:%M")
    slot = agora.strftime("%Y-%m-%d %H:%M")
    return hhmm in horarios and ultimo_horario != slot, slot


class CronScheduler:
    def __init__(self, bot):
        self.bot = bot
        self.url_map = {}
        for job in CRON_JOBS:
            if foi_removido(job["nome"]):
                continue
            self.url_map[job["nome"]] = job
            if not get(job["nome"]):
                criar(job["nome"], job.get("intervalo_minutos"), job.get("horarios_fixos"))
        self._rodando = False
        self._task = None

    def start(self):
        if self._rodando:
            return
        self._rodando = True
        self._task = self.bot.loop.create_task(self._loop())
        print(f"⏰ {len(self.url_map)} cron job(s).")

    async def _loop(self):
        while self._rodando:
            await asyncio.sleep(60)
            agora = datetime.now().replace(second=0, microsecond=0)
            hhmm = agora.strftime("%H:%M")
            iso = agora.isoformat()
            for nome, config in self.url_map.items():
                estado = get(nome)
                if not estado or not estado["ativo"]: continue
                rodar = False
                if estado["horarios_fixos"]:
                    rodar, slot = horario_fixo_devido(
                        json.loads(estado["horarios_fixos"]), agora, estado["ultimo_horario"]
                    )
                    if rodar:
                        atualizar(nome, ultimo_horario=slot)
                elif estado["intervalo_minutos"]:
                    if not estado["ultima_exec"]:
                        rodar = True
                    else:
                        diff = (agora - datetime.fromisoformat(estado["ultima_exec"])).total_seconds()
                        if diff >= estado["intervalo_minutos"] * 60:
                            rodar = True
                    if rodar: atualizar(nome, ultima_exec=iso)
                if rodar:
                    await executar_job(self.bot, config)
