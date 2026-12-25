import discord
from discord import app_commands
from config import USER_ID
from services.email.processor import buscar_novos_payloads, ultimo_payload, obter_ultimo_email_bruto
from services.finance.reporter import FinanceReporter
from core.embed_style import criar, sucesso, erro, info, aviso
from .adapter import payload_para_embed


def _auth(i): return i.user.id == USER_ID


@app_commands.command(name="email", description="E-mails e finanças")
@app_commands.describe(acao="Ação")
@app_commands.choices(acao=[
    app_commands.Choice(name="Verificar agora", value="check"),
    app_commands.Choice(name="Reenviar última venda", value="ultimo"),
    app_commands.Choice(name="Debug (3 últimos)", value="debug"),
    app_commands.Choice(name="Resumo financeiro", value="financas"),
    app_commands.Choice(name="Últimos 10 e-mails", value="ultimos"),
])
async def cmd_email(interaction: discord.Interaction, acao: app_commands.Choice[str]):
    if not _auth(interaction):
        return await interaction.response.send_message(embed=erro("Sem permissão"), ephemeral=True)

    val = acao.value

    if val == "check":
        await interaction.response.defer(ephemeral=True)
        payloads, para_proc = await buscar_novos_payloads()
        if not payloads:
            return await interaction.followup.send(
                embed=sucesso("Nenhum e-mail novo", "Tudo tranquilo por aqui."),
                ephemeral=True)
        await interaction.followup.send(
            embed=info(f"{len(payloads)} e-mail(s) encontrado(s)"), ephemeral=True)
        for num, p in para_proc:
            try:
                await interaction.followup.send(embed=payload_para_embed(p), ephemeral=True)
                from services.email.connector import conectar, fechar
                mail = conectar(); mail.store(num, '+FLAGS', '\\Seen'); fechar(mail)
            except Exception as e:
                await interaction.followup.send(embed=erro("Falha ao enviar", str(e)), ephemeral=True)

    elif val == "ultimo":
        if not ultimo_payload:
            return await interaction.response.send_message(
                embed=info("Nenhuma venda ainda", "Aguardando primeira notificação."),
                ephemeral=True)
        await interaction.response.send_message(embed=payload_para_embed(ultimo_payload), ephemeral=True)

    elif val == "debug":
        await interaction.response.defer(ephemeral=True)
        payloads, _ = await buscar_novos_payloads(debug=True)
        if not payloads:
            return await interaction.followup.send(
                embed=aviso("Nenhum e-mail encontrado"), ephemeral=True)
        b = obter_ultimo_email_bruto()
        if b:
            e = criar(
                title="Debug — Último e-mail",
                cor="info",
                campos=[
                    {"nome": "De", "valor": b['remetente'][:100], "inline": False},
                    {"nome": "Assunto", "valor": b['assunto'][:200], "inline": False},
                    {"nome": "Corpo (início)", "valor": f"```{b['corpo'][:400]}```", "inline": False},
                ]
            )
            await interaction.followup.send(embed=e, ephemeral=True)

    elif val == "financas":
        await interaction.response.send_message(
            embed=criar("Resumo financeiro", FinanceReporter.resumo(), cor="sucesso"),
            ephemeral=True)

    elif val == "ultimos":
        await interaction.response.send_message(
            embed=criar("Últimos e-mails", FinanceReporter.ultimos(10), cor="info"),
            ephemeral=True)


@app_commands.command(name="ping", description="Testa a latência do bot")
async def cmd_ping(interaction: discord.Interaction):
    if not _auth(interaction):
        return await interaction.response.send_message(embed=erro("Sem permissão"), ephemeral=True)
    lat = round(interaction.client.latency * 1000)
    cor = "sucesso" if lat < 200 else "aviso" if lat < 500 else "erro"
    await interaction.response.send_message(
        embed=criar("Pong", f"Latência: **{lat}ms**", cor=cor),
        ephemeral=True)