import discord
from discord import app_commands
from config import USER_ID
from services.ai.client import perguntar
from services.ai.tools import resumir, traduzir, explicar
from core.embed_style import criar, erro


def _auth(i): return i.user.id == USER_ID


TITULOS = {
    "perguntar": "Resposta",
    "resumir": "Resumo",
    "traduzir": "Tradução",
    "explicar": "Explicação",
}


@app_commands.command(name="ia", description="Inteligência Artificial")
@app_commands.describe(acao="O que você quer", texto="Texto/pergunta", idioma="Idioma alvo")
@app_commands.choices(acao=[
    app_commands.Choice(name="Perguntar", value="perguntar"),
    app_commands.Choice(name="Resumir", value="resumir"),
    app_commands.Choice(name="Traduzir", value="traduzir"),
    app_commands.Choice(name="Explicar", value="explicar"),
])
async def cmd_ia(interaction: discord.Interaction,
                 acao: app_commands.Choice[str],
                 texto: str,
                 idioma: str = "inglês"):
    if not _auth(interaction):
        return await interaction.response.send_message(embed=erro("Sem permissão"), ephemeral=True)

    await interaction.response.defer(ephemeral=True)
    val = acao.value

    if val == "perguntar":
        r = await perguntar(texto)
    elif val == "resumir":
        r = await resumir(texto)
    elif val == "traduzir":
        r = await traduzir(texto, idioma)
    else:
        r = await explicar(texto)

    embed = criar(
        titulo=TITULOS[val],  # ← CORRETO
        descricao=r[:3900],  # ← CORRETO
        cor="ia",
        rodape="Gerado por IA"
    )
    await interaction.followup.send(embed=embed, ephemeral=True)