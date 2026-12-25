import discord
from discord import app_commands

from config import USER_ID
from services.info.dictionary import buscar


@app_commands.command(name="dicionario", description="📖 Procura significado de uma palavra em português")
@app_commands.describe(palavra="Palavra que deseja consultar")
async def cmd_dicionario(interaction: discord.Interaction, palavra: str):
    if interaction.user.id != USER_ID:
        return await interaction.response.send_message("❌ Sem permissão.", ephemeral=True)
    await interaction.response.defer(ephemeral=True, thinking=True)
    try:
        resultado = await buscar(palavra)
    except Exception as exc:
        return await interaction.followup.send(
            f"Não consegui consultar o Wikcionário agora: `{str(exc)[:250]}`", ephemeral=True)
    if not resultado:
        return await interaction.followup.send(
            f"Não encontrei uma definição para **{discord.utils.escape_markdown(palavra)}**.", ephemeral=True)

    embed = discord.Embed(
        title=f"📖 {resultado['palavra']}",
        description=resultado["texto"][:4000],
        url=resultado["url"],
        color=discord.Color.blurple(),
    )
    embed.set_footer(text="Fonte: Dicionário Aberto • confira a página para definições completas")
    await interaction.followup.send(embed=embed, ephemeral=True)
