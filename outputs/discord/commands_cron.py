import json
import discord
from discord import app_commands
from config import USER_ID
from core.db_cron import get, listar, atualizar, ultimos_logs, remover
from services.cron.executor import executar_job
from core.embed_style import criar, sucesso, erro, info, aviso


def _auth(i): return i.user.id == USER_ID


def _parse_timer(v):
    v = v.strip().lower()
    if ":" in v:
        horarios = [h.strip() for h in v.split(",")]
        if not horarios or len(horarios) > 20:
            return None, None
        if any(not __import__("re").fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", h) for h in horarios):
            return None, None
        return None, sorted(set(horarios))
    u = {"m": 1, "h": 60, "d": 1440}
    if not v or v[-1] not in u: return None, None
    try:
        total = int(v[:-1]) * u[v[-1]]
        return (total, None) if 1 <= total <= 525600 else (None, None)
    except (ValueError, TypeError):
        return None, None


@app_commands.command(name="cron", description="Gerencia cron jobs")
@app_commands.describe(acao="Ação", nome="Nome do job", valor="Timer: 2h, 30m, 08:00")
@app_commands.choices(acao=[
    app_commands.Choice(name="Listar", value="listar"),
    app_commands.Choice(name="Ativar", value="ativar"),
    app_commands.Choice(name="Desativar", value="desativar"),
    app_commands.Choice(name="Timer", value="timer"),
    app_commands.Choice(name="Info", value="info"),
    app_commands.Choice(name="Logs recentes", value="logs"),
    app_commands.Choice(name="Executar agora", value="executar"),
    app_commands.Choice(name="Remover job e histórico", value="remover"),
])
@app_commands.describe(confirmar="Confirme a remoção permanente do job e dos logs")
async def cmd_cron(interaction: discord.Interaction,
                   acao: app_commands.Choice[str],
                   nome: str = None, valor: str = None, confirmar: bool = False):
    if not _auth(interaction):
        return await interaction.response.send_message(embed=erro("Sem permissão"), ephemeral=True)

    val = acao.value
    svc = interaction.client.cron_scheduler

    if val == "listar":
        jobs = listar()
        if not jobs:
            return await interaction.response.send_message(
                embed=info("Nenhum cron job"), ephemeral=True)
        linhas = []
        for j in jobs:
            status = "Ativo" if j["ativo"] else "Inativo"
            if j["intervalo_minutos"]: t = f"{j['intervalo_minutos']} min"
            elif j["horarios_fixos"]: t = f"em {', '.join(json.loads(j['horarios_fixos']))}"
            else: t = "sem timer"
            linhas.append(f"• **{j['nome']}** — {status} — {t}")
        paginas = [linhas[i:i + 15] for i in range(0, len(linhas), 15)]
        await interaction.response.send_message(
            embed=criar(f"Cron jobs ({len(jobs)})", "\n".join(paginas[0]), cor="cron"),
            ephemeral=True)
        for numero, pagina in enumerate(paginas[1:], start=2):
            await interaction.followup.send(
                embed=criar(f"Cron jobs — página {numero}", "\n".join(pagina), cor="cron"),
                ephemeral=True)
        return

    if not nome:
        return await interaction.response.send_message(
            embed=aviso("Falta o nome"), ephemeral=True)

    if val == "ativar":
        if not get(nome):
            return await interaction.response.send_message(embed=erro("Job não encontrado"), ephemeral=True)
        atualizar(nome, ativo=1)
        return await interaction.response.send_message(
            embed=sucesso(f"{nome} ativado"), ephemeral=True)

    if val == "desativar":
        if not get(nome):
            return await interaction.response.send_message(embed=erro("Job não encontrado"), ephemeral=True)
        atualizar(nome, ativo=0)
        return await interaction.response.send_message(
            embed=info(f"{nome} desativado"), ephemeral=True)

    if val == "remover":
        if not get(nome):
            return await interaction.response.send_message(embed=erro("Job não encontrado"), ephemeral=True)
        if not confirmar:
            return await interaction.response.send_message(
                embed=aviso("Confirmação necessária", f"Isso remove permanentemente **{nome}** e seus logs. Marque `confirmar: Sim` para prosseguir."),
                ephemeral=True,
            )
        if not remover(nome):
            return await interaction.response.send_message(embed=erro("Não foi possível remover o job"), ephemeral=True)
        if svc:
            svc.url_map.pop(nome, None)
        return await interaction.response.send_message(
            embed=sucesso(f"{nome} removido", "O job e o histórico foram apagados; ele não será recriado após reiniciar."),
            ephemeral=True,
        )

    if val == "timer":
        if not get(nome):
            return await interaction.response.send_message(embed=erro("Job não encontrado"), ephemeral=True)
        if not valor:
            return await interaction.response.send_message(
                embed=aviso("Falta o valor"), ephemeral=True)
        intervalo, horarios = _parse_timer(valor)
        if horarios:
            atualizar(nome, intervalo_minutos=None, horarios_fixos=horarios)
            return await interaction.response.send_message(
                embed=sucesso(f"Timer de {nome}", f"Horários: **{', '.join(horarios)}**"),
                ephemeral=True)
        elif intervalo:
            atualizar(nome, intervalo_minutos=intervalo, horarios_fixos=None)
            return await interaction.response.send_message(
                embed=sucesso(f"Timer de {nome}", f"A cada **{valor}** ({intervalo} min)"),
                ephemeral=True)
        else:
            return await interaction.response.send_message(
                embed=erro("Formato inválido", "Use: `30m`, `2h`, `1d`, `08:00,18:00`"),
                ephemeral=True)

    if val == "info":
        j = get(nome)
        if not j:
            return await interaction.response.send_message(embed=erro("Job não encontrado"), ephemeral=True)
        status = "Ativo" if j["ativo"] else "Inativo"
        h = ", ".join(json.loads(j["horarios_fixos"])) if j["horarios_fixos"] else "—"
        await interaction.response.send_message(
            embed=criar(
                title=j['nome'],
                cor="cron",
                campos=[
                    {"nome": "Status", "valor": status, "inline": True},
                    {"nome": "Intervalo", "valor": f"{j['intervalo_minutos'] or '—'} min", "inline": True},
                    {"nome": "Horários fixos", "valor": h, "inline": True},
                    {"nome": "Última execução", "valor": j['ultima_exec'] or "—", "inline": False},
                ]
            ), ephemeral=True)

    if val == "logs":
        if not get(nome):
            return await interaction.response.send_message(embed=erro("Job não encontrado"), ephemeral=True)
        registros = ultimos_logs(nome)
        if not registros:
            return await interaction.response.send_message(embed=info("Sem execuções registradas"), ephemeral=True)
        campos = []
        for item in registros:
            status = "✅ OK" if item["sucesso"] else "❌ Falha"
            msg = (item["mensagem"] or "").replace("```", "'''")[:300]
            campos.append({"nome": f"{status} • HTTP {item['status_code']} • {item['executado_em'][:16]}",
                           "valor": msg or "Sem resposta registrada", "inline": False})
        return await interaction.response.send_message(
            embed=criar(f"Últimas execuções: {nome}", cor="cron", campos=campos), ephemeral=True)

    if val == "executar":
        cfg = svc.url_map.get(nome) if svc else None
        if not cfg:
            return await interaction.response.send_message(embed=erro("Config não encontrada"), ephemeral=True)
        await interaction.response.defer(ephemeral=True)
        resultado = await executar_job(interaction.client, cfg)
        if not resultado:
            return await interaction.followup.send(embed=erro("A execução não retornou resultado."), ephemeral=True)
        status = resultado.get("status", 0)
        ok = resultado.get("ok", False)
        mensagem = (resultado.get("message") or "Sem resposta do endpoint.").replace("```", "'''")[:1200]
        e = criar(
            title="Cron executado" if ok else "Cron falhou ou foi ignorado",
            description=f"**{nome}** — HTTP `{status}`\n```\n{mensagem}\n```",
            cor="sucesso" if ok else "erro",
        )
        await interaction.followup.send(embed=e, ephemeral=True)
