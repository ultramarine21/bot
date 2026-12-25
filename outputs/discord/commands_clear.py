from datetime import datetime, timedelta, timezone
import asyncio

import discord
from discord import app_commands

from config import USER_ID


@app_commands.command(name="limpar", description="Apaga mensagens do canal atual")
@app_commands.guild_only()
@app_commands.describe(
    periodo="Escolha o intervalo de mensagens a apagar",
    confirmar="Marque Sim para confirmar a exclusão irreversível",
)
@app_commands.choices(periodo=[
    app_commands.Choice(name="Últimas 2 horas", value="2h"),
    app_commands.Choice(name="Últimas 24 horas", value="24h"),
    app_commands.Choice(name="Últimos 7 dias", value="7d"),
    app_commands.Choice(name="Todo o histórico do canal", value="tudo"),
])
async def cmd_limpar(interaction: discord.Interaction,
                     periodo: app_commands.Choice[str], confirmar: bool = False):
    if interaction.user.id != USER_ID:
        return await interaction.response.send_message("❌ Sem permissão.", ephemeral=True)
    if not interaction.guild or not isinstance(interaction.channel, (discord.TextChannel, discord.Thread)):
        return await interaction.response.send_message(
            "Use este comando em um canal de texto de um servidor.", ephemeral=True)
    if not confirmar:
        escopo = "todo o histórico do canal" if periodo.value == "tudo" else f"as mensagens das últimas {periodo.name.lower().replace('últimas ', '').replace('últimos ', '')}"
        return await interaction.response.send_message(
            f"⚠️ Isso apagará **{escopo}** para todos no canal atual. A ação não pode ser desfeita. "
            "Execute `/limpar` novamente e marque **confirmar: Sim** para prosseguir.",
            ephemeral=True,
        )

    me = interaction.guild.me
    permissions = interaction.channel.permissions_for(me) if me else None
    if not permissions or not permissions.manage_messages:
        return await interaction.response.send_message(
            "❌ Preciso da permissão **Gerenciar mensagens** neste canal.", ephemeral=True)

    after = None
    if periodo.value != "tudo":
        horas = {"2h": 2, "24h": 24, "7d": 24 * 7}[periodo.value]
        after = datetime.now(timezone.utc) - timedelta(hours=horas)

    await interaction.response.defer(ephemeral=True, thinking=True)
    try:
        apagadas = await interaction.channel.purge(
            limit=None,
            after=after,
            bulk=True,
            reason=f"Limpeza solicitada pelo usuário {interaction.user.id}",
        )
    except discord.Forbidden:
        return await interaction.followup.send(
            "❌ O Discord negou a exclusão. Confira a permissão **Gerenciar mensagens**.", ephemeral=True)
    except discord.HTTPException as exc:
        return await interaction.followup.send(
            f"❌ O Discord não conseguiu concluir a limpeza (HTTP {exc.status}). Tente um intervalo menor.",
            ephemeral=True)

    await interaction.followup.send(
        f"🧹 Apaguei **{len(apagadas)} mensagem(ns)** neste canal.", ephemeral=True)


@app_commands.command(name="limpar_dm", description="Apaga mensagens antigas enviadas pelo bot nesta DM")
@app_commands.describe(periodo="Intervalo das mensagens do bot", confirmar="Confirma apagar mensagens do bot")
@app_commands.choices(periodo=[
    app_commands.Choice(name="Últimas 2 horas", value="2h"),
    app_commands.Choice(name="Últimas 24 horas", value="24h"),
    app_commands.Choice(name="Últimos 7 dias", value="7d"),
    app_commands.Choice(name="Todas as mensagens do bot nesta DM", value="tudo"),
])
async def cmd_limpar_dm(interaction: discord.Interaction,
                        periodo: app_commands.Choice[str], confirmar: bool = False):
    if interaction.user.id != USER_ID:
        return await interaction.response.send_message("❌ Sem permissão.", ephemeral=True)
    if not isinstance(interaction.channel, discord.DMChannel):
        return await interaction.response.send_message("Abra a conversa direta com o bot e execute o comando ali.", ephemeral=True)
    if not confirmar:
        return await interaction.response.send_message(
            "⚠️ Posso apagar **somente as mensagens enviadas pelo bot** nesta DM; suas mensagens não serão apagadas. "
            "Marque `confirmar: Sim` para prosseguir. Apago até 250 mensagens por execução; se houver mais, rode novamente.",
            ephemeral=True,
        )

    after = None
    if periodo.value != "tudo":
        horas = {"2h": 2, "24h": 24, "7d": 168}[periodo.value]
        after = datetime.now(timezone.utc) - timedelta(hours=horas)
    await interaction.response.defer(ephemeral=True, thinking=True)
    apagadas = 0
    falhas = 0
    try:
        async for message in interaction.channel.history(limit=250, after=after, oldest_first=False):
            if message.author.id != interaction.client.user.id:
                continue
            try:
                await message.delete()
                apagadas += 1
            except discord.NotFound:
                continue
            except discord.HTTPException:
                falhas += 1
    except discord.Forbidden:
        return await interaction.followup.send("❌ O Discord não permitiu ler/apagar mensagens nesta DM.", ephemeral=True)
    except discord.HTTPException as exc:
        return await interaction.followup.send(f"❌ Falha do Discord (HTTP {exc.status}).", ephemeral=True)

    sufixo = " Rode novamente se ainda houver mensagens antigas." if apagadas >= 250 else ""
    if falhas:
        sufixo += f" {falhas} mensagem(ns) não puderam ser apagadas."
    await interaction.followup.send(f"🧹 Apaguei **{apagadas} mensagem(ns) do bot** nesta DM.{sufixo}", ephemeral=True)
