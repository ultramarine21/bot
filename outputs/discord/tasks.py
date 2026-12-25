import asyncio
import discord
from datetime import datetime
from config import USER_ID, INTERVALO_MINUTOS
from services.email.processor import buscar_novos_payloads
from services.fun import anime
from services.fun.anime_scheduler import deve_enviar_agora
from services.fun.motivacional_scheduler import deve_enviar_agora as deve_enviar_motivacional
from services.fun.jokes import frase_motivacional
from core import db_notes
from services.concursos.scraper import buscar_consulta
from services.concursos.filtros import remover_duplicatas
from core import db_productivity
from services.productivity.health import checar as health_checar
from .adapter import payload_para_embed


async def iniciar_loop_automatico(bot):
    ult_email = 0
    ultimo_dia_concursos = None
    ultimo_health_check = 0
    while True:
        await asyncio.sleep(30)
        agora = datetime.now().timestamp()

        # --- Health checks, no máximo uma rodada a cada 5 minutos ---
        if agora - ultimo_health_check >= 300:
            ultimo_health_check = agora
            for monitor in db_productivity.health_listar():
                try:
                    status, ok = await health_checar(monitor["url"])
                    anterior = monitor["ultimo_ok"]
                    db_productivity.health_status(monitor["id"], status, ok)
                    if (anterior is None and not ok) or (anterior is not None and bool(anterior) != ok):
                        user = bot.get_user(monitor["user_id"]) or await bot.fetch_user(monitor["user_id"])
                        estado = "✅ voltou a responder" if ok else "🚨 está indisponível"
                        await user.send(f"**Health check: {monitor['nome']}** {estado}. HTTP {status or 'sem resposta'}\n{monitor['url']}")
                except Exception as e:
                    print(f"Health check #{monitor['id']} falhou: {e}")
                # Espalha as requisições para não gerar rajada contra serviços monitorados.
                await asyncio.sleep(1)

        # --- Lembretes ---
        for l in db_notes.lembrete_pendentes():
            try:
                u = bot.get_user(l["user_id"]) or await bot.fetch_user(l["user_id"])
                await u.send(f"⏰ **LEMBRETE #{l['id']}**\n{l['texto']}")
                db_notes.lembrete_marcar_enviado(l["id"])
                print(f"[{datetime.now()}] ⏰ Lembrete #{l['id']} enviado por DM.")
            except Exception as e:
                # Mantém pendente para nova tentativa no próximo ciclo.
                print(f"[{datetime.now()}] ❌ Lembrete #{l['id']}: falha no envio por DM: {e}")

        # --- Monitorias diárias de concursos (uma rodada a partir das 08h) ---
        agora_local = datetime.now()
        if agora_local.hour >= 8 and ultimo_dia_concursos != agora_local.date():
            monitorias = db_notes.concurso_monitorias_ativas()
            rodou_com_sucesso = True
            for monitoria in monitorias:
                try:
                    resultados = remover_duplicatas(await buscar_consulta(monitoria["consulta"]))
                    novos = db_notes.concurso_monitoria_novos(monitoria["id"], resultados)
                    if novos:
                        usuario = bot.get_user(monitoria["user_id"]) or await bot.fetch_user(monitoria["user_id"])
                        embed = discord.Embed(
                            title=f"🏛️ Novidades de concursos: {monitoria['consulta']}",
                            description=f"Encontrei **{len(novos)}** resultado(s) novo(s).",
                            color=discord.Color.gold(),
                        )
                        enviados = novos[:8]
                        for item in enviados:
                            titulo = item.get("titulo", "Concurso público")[:250]
                            link = item.get("link", "")
                            embed.add_field(name=titulo, value=f"[Abrir notícia]({link}) • {item.get('fonte', 'Google Notícias')}", inline=False)
                        await usuario.send(embed=embed, allowed_mentions=discord.AllowedMentions.none())
                        db_notes.concurso_monitoria_marcar(monitoria["id"], enviados)
                    else:
                        db_notes.concurso_monitoria_marcar(monitoria["id"], resultados)
                except Exception as e:
                    rodou_com_sucesso = False
                    print(f"[{datetime.now()}] ❌ Monitoria de concursos #{monitoria['id']}: {e}")
            if rodou_com_sucesso:
                ultimo_dia_concursos = agora_local.date()

        # --- Desafio matinal e lembrete de stand-up noturno (persistem entre reinícios) ---
        dia = agora_local.date().isoformat()
        if USER_ID and db_productivity.preference_habilitada(USER_ID, "desafio") and agora_local.hour >= 9 and not db_productivity.daily_task_ja_rodou("desafio", dia):
            try:
                user = bot.get_user(USER_ID) or await bot.fetch_user(USER_ID)
                await user.send("🧠 **Desafio diário**\nDada uma lista de inteiros e um alvo, encontre os índices de dois números que somam o alvo. Ex.: `[2,7,11,15]`, alvo `9` → `[0,1]`. Peça `/desafio solução` quando terminar.")
                db_productivity.daily_task_marcar("desafio", dia)
            except Exception as e:
                print(f"Falha ao enviar desafio diário: {e}")
        if USER_ID and db_productivity.preference_habilitada(USER_ID, "standup") and agora_local.hour >= 20 and not db_productivity.daily_task_ja_rodou("standup", dia):
            try:
                user = bot.get_user(USER_ID) or await bot.fetch_user(USER_ID)
                await user.send("📝 Como foi seu dia de trabalho? Registre no Discord com `/standup Registrar hoje`.")
                db_productivity.daily_task_marcar("standup", dia)
            except Exception as e:
                print(f"Falha ao enviar lembrete de stand-up: {e}")
        if USER_ID and db_productivity.preference_habilitada(USER_ID, "desafio") and agora_local.hour >= 21 and not db_productivity.daily_task_ja_rodou("desafio_solucao", dia):
            try:
                user = bot.get_user(USER_ID) or await bot.fetch_user(USER_ID)
                await user.send("🌙 **Solução do desafio de hoje**\n```python\ndef two_sum(nums, target):\n    vistos = {}\n    for i, numero in enumerate(nums):\n        complemento = target - numero\n        if complemento in vistos:\n            return [vistos[complemento], i]\n        vistos[numero] = i\n```\nBusca O(n) em tempo e O(n) em espaço.")
                db_productivity.daily_task_marcar("desafio_solucao", dia)
            except Exception as e:
                print(f"Falha ao enviar solução do desafio: {e}")
        if USER_ID and db_productivity.preference_habilitada(USER_ID, "technews") and agora_local.hour >= 8 and not db_productivity.daily_task_ja_rodou("technews", dia):
            try:
                from services.info import news
                from services.productivity.github import trending
                items = await asyncio.to_thread(news.buscar, "tecnologia", 5)
                repos = await trending("tecnologia")
                user = bot.get_user(USER_ID) or await bot.fetch_user(USER_ID)
                embed = discord.Embed(title="💻 Resumo tech diário", color=discord.Color.blurple())
                for item in items[:5]:
                    embed.add_field(name=item.get("titulo", "Notícia")[:250],
                                    value=f"[Ler]({item.get('link', '')}) • {item.get('fonte', 'RSS')}", inline=False)
                if repos:
                    embed.add_field(name="GitHub em alta (7 dias)",
                                    value="\n".join(f"[{r['name']}]({r['url']}) ⭐ {r['stars']}" for r in repos), inline=False)
                if items or repos:
                    await user.send(embed=embed)
                db_productivity.daily_task_marcar("technews", dia)
            except Exception as e:
                print(f"Falha no resumo tech diário: {e}")

        # --- Anime aleatório ---
        try:
            if deve_enviar_agora():
                u = await bot.fetch_user(USER_ID)
                if u:
                    embed = await anime.criar_embed_aleatorio()
                    if embed:
                        await u.send(embed=embed)
                        print(f"[{datetime.now()}] 🎌 Anime enviado!")
        except Exception as e:
            print(f"[{datetime.now()}] ❌ Anime: {e}")

        # --- Mensagem motivacional automática ---
        try:
            if deve_enviar_motivacional():
                u = await bot.fetch_user(USER_ID)
                if u:
                    texto_motivacional = frase_motivacional()
                    embed = discord.Embed(
                        title="💪 Mensagem motivacional", description=texto_motivacional,
                        color=discord.Color.purple(),
                    )
                    gif = await anime.imagem()
                    if gif and gif.get("url"):
                        embed.set_image(url=gif["url"])
                        embed.set_footer(text=f"🎌 Momento anime: {gif.get('anime', '?')} • {gif.get('acao', 'anime').capitalize()}")
                    else:
                        embed.set_footer(text="Que seu dia tenha boas energias! 💜")
                    await u.send(embed=embed)
                    print(f"[{datetime.now()}] 💪 Mensagem motivacional enviada!")
        except Exception as e:
            print(f"[{datetime.now()}] ❌ Motivacional: {e}")

        # --- E-mails ---
        if agora - ult_email >= INTERVALO_MINUTOS * 60:
            ult_email = agora
            u = await bot.fetch_user(USER_ID)
            if not u: continue
            _, para_proc = await buscar_novos_payloads()
            for num, p in para_proc:
                try:
                    await u.send(embed=payload_para_embed(p))
                    from services.email.connector import conectar, fechar
                    mail = conectar(); mail.store(num, '+FLAGS', '\\Seen'); fechar(mail)
                    await asyncio.sleep(1)
                except Exception as e:
                    print(f"[{datetime.now()}] ❌ Envio: {e}")
