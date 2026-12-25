import discord
from discord import app_commands
from datetime import datetime
from config import USER_ID
from services.info import weather, news
from services.concursos.scraper import buscar_todas_fontes
from services.concursos.filtros import aplicar_filtros, remover_duplicatas


def _auth(i): return i.user.id == USER_ID


@app_commands.command(name="info", description="🌍 Clima, notícias e concursos")
@app_commands.describe(
    acao="O que você quer",
    valor="Cidade, tema ou palavra-chave",
    uf="Para concursos: UF (ex: SP, RJ)"
)
@app_commands.choices(acao=[
    app_commands.Choice(name="🌤️ Clima", value="clima"),
    app_commands.Choice(name="📰 Notícias", value="noticia"),
    app_commands.Choice(name="🏛️ Concursos", value="concursos"),
])
async def cmd_info(interaction: discord.Interaction,
                   acao: app_commands.Choice[str],
                   valor: str = None,
                   uf: str = None):
    if not _auth(interaction):
        return await interaction.response.send_message("❌ Sem permissão.", ephemeral=True)

    val = acao.value

    if val == "clima":
        if not valor:
            return await interaction.response.send_message("❌ Informe a cidade.", ephemeral=True)
        await interaction.response.defer(ephemeral=True)
        d = await weather.buscar(valor)
        if not d:
            return await interaction.followup.send(f"❌ Cidade `{valor}` não encontrada.", ephemeral=True)
        e = discord.Embed(title=f"🌤️ Clima em {d['cidade']}", color=discord.Color.blue())
        e.add_field(name="Temperatura", value=f"{d['temp']}°C", inline=True)
        e.add_field(name="Condição", value=d['clima'], inline=True)
        e.add_field(name="Umidade", value=f"{d['umidade']}%", inline=True)
        e.add_field(name="Vento", value=f"{d['vento']} km/h", inline=True)
        return await interaction.followup.send(embed=e, ephemeral=True)

    if val == "noticia":
        tema = valor or "geral"
        await interaction.response.defer(ephemeral=True)
        ns = news.buscar(tema, 8)
        if not ns:
            return await interaction.followup.send(f"📭 Nada para `{tema}`.", ephemeral=True)
        is_cat = tema.lower() in news.temas_disponiveis()
        titulo = f"📰 {tema.upper()}" if is_cat else f"🔍 Busca: {tema}"
        e = discord.Embed(title=titulo, description=f"**{len(ns)}** notícia(s)",
                          color=discord.Color.orange(), timestamp=datetime.now())
        for i, n in enumerate(ns, 1):
            e.add_field(name=f"{i}. {n['titulo'][:100]}",
                        value=f"[Ler]({n['link']}) • *{n.get('fonte', '?')}*", inline=False)
        return await interaction.followup.send(embed=e, ephemeral=True)

    if val == "concursos":
        await interaction.response.defer(ephemeral=True)
        filtros = {}
        if valor: filtros["palavra_chave"] = valor
        if uf: filtros["uf"] = uf
        todos = await buscar_todas_fontes(uf=uf, palavra_chave=valor)
        unicos = remover_duplicatas(todos)
        res = aplicar_filtros(unicos, filtros)[:8]
        if not res:
            return await interaction.followup.send("📭 Nenhum concurso encontrado.", ephemeral=True)
        e = discord.Embed(title="🏛️ Concursos", description=f"**{len(res)}** resultado(s)",
                          color=discord.Color.gold(), timestamp=datetime.now())
        for c in res:
            e.add_field(name=f"📰 {c['titulo'][:90]}",
                        value=f"[Ler]({c['link']}) • *{c.get('fonte', '?')}*", inline=False)
        return await interaction.followup.send(embed=e, ephemeral=True)