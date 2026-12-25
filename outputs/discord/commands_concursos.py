import discord
from discord import app_commands
from datetime import datetime
from config import USER_ID
from services.concursos.scraper import buscar_todas_fontes
from services.concursos.filtros import aplicar_filtros, remover_duplicatas


def _autorizado(i): return i.user.id == USER_ID


@app_commands.command(name="concursos", description="Lista concursos públicos abertos")
@app_commands.describe(palavra_chave="Filtrar por palavra (ex: analista, professor)",
                       uf="Filtrar por estado (ex: SP, RJ)",
                       tema="abertos, vagas, salario, edital")
@app_commands.choices(tema=[
    app_commands.Choice(name="Abertos", value="abertos"),
    app_commands.Choice(name="Vagas", value="vagas"),
    app_commands.Choice(name="Salários", value="salario"),
    app_commands.Choice(name="Editais", value="edital"),
])
async def cmd_concursos(interaction: discord.Interaction,
                        palavra_chave: str = None,
                        uf: str = None,
                        tema: app_commands.Choice[str] = None):
    if not _autorizado(interaction):
        return await interaction.response.send_message("❌ Sem permissão.", ephemeral=True)

    await interaction.response.defer()
    tema_valor = tema.value if tema else "abertos"

    filtros = {}
    if palavra_chave: filtros["palavra_chave"] = palavra_chave
    if uf: filtros["uf"] = uf

    todos = await buscar_todas_fontes(uf=uf, palavra_chave=palavra_chave)
    unicos = remover_duplicatas(todos)
    res = aplicar_filtros(unicos, filtros)[:8]

    if not res:
        return await interaction.followup.send("📭 Nenhum concurso encontrado.")

    embed = discord.Embed(
        title=f"🏛️ Concursos - {tema_valor.upper()}",
        description=f"**{len(res)}** resultado(s) encontrado(s)",
        color=discord.Color.gold(),
        timestamp=datetime.now()
    )
    for c in res:
        embed.add_field(
            name=f"📰 {c['titulo'][:90]}",
            value=f"[Ler notícia]({c['link']}) • *{c.get('fonte', '?')}*",
            inline=False
        )
    filtros_txt = ", ".join(f"{k}={v}" for k, v in filtros.items()) or "nenhum"
    embed.set_footer(text=f"Filtros: {filtros_txt}")
    await interaction.followup.send(embed=embed)