import discord
from discord import app_commands
from config import USER_ID, ANIME_CONFIG
from services.fun import anime
from core.db_anime import get_hoje
import json


def _auth(i): return i.user.id == USER_ID


@app_commands.command(name="anime", description="🎌 Animes, horários e status")
@app_commands.describe(
    acao="O que você quer",
    tipo="Para 'agora': tipo de ação (hug, pat, kiss...)"
)
@app_commands.choices(
    acao=[
        app_commands.Choice(name="🎌 Ver anime agora", value="agora"),
        app_commands.Choice(name="⏰ Ver horários do dia", value="horarios"),
        app_commands.Choice(name="ℹ️ Status da configuração", value="status"),
    ],
    tipo=[app_commands.Choice(name=a, value=a) for a in anime.ACOES],
)
async def cmd_anime(interaction: discord.Interaction,
                    acao: app_commands.Choice[str],
                    tipo: app_commands.Choice[str] = None):
    if not _auth(interaction):
        return await interaction.response.send_message("❌ Sem permissão.", ephemeral=True)

    val = acao.value

    if val == "agora":
        await interaction.response.defer()
        img = await anime.imagem(tipo.value if tipo else None)
        if not img:
            return await interaction.followup.send("❌ Não consegui buscar anime.")
        e = discord.Embed(
            title=f"🎌 {img['acao'].capitalize()}!",
            description=f"*\"{anime.frase()}\"*",
            color=discord.Color.purple()
        )
        e.set_image(url=img["url"])
        e.set_footer(text=f"Anime: {img['anime']} • Artista: {img['artista']}")
        return await interaction.followup.send(embed=e)

    elif val == "horarios":
        hoje = get_hoje()
        if not hoje:
            return await interaction.response.send_message(
                "📅 Nenhum horário sorteado ainda hoje. Será criado no próximo ciclo do bot.",
                ephemeral=True)
        horarios = json.loads(hoje["horarios"])
        enviados = json.loads(hoje["enviados"])
        linhas = [f"{'✅' if h in enviados else '⏳'} `{h}`" for h in horarios]
        await interaction.response.send_message(
            "🎌 **Animes de hoje:**\n" + "\n".join(linhas), ephemeral=True)

    elif val == "status":
        c = ANIME_CONFIG
        txt = (
            f"🎌 **Anime Aleatório**\n"
            f"Status: {'🟢 Ativo' if c['ativo'] else '🔴 Inativo'}\n"
            f"Vezes por dia: **{c['vezes_por_dia']}**\n"
            f"Janela: **{c['horario_inicio']}h às {c['horario_fim']}h**"
        )
        await interaction.response.send_message(txt, ephemeral=True)