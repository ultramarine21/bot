import discord
from discord import app_commands
from config import USER_ID
from services.fun import memes, jokes, random as rnd, anime
from core.embed_style import criar, erro, aviso


def _auth(i): return i.user.id == USER_ID


@app_commands.command(name="fun", description="Diversão")
@app_commands.describe(acao="O que você quer", opcoes="Para escolher",
                       lados="Lados do dado", tipo_anime="Tipo de anime")
@app_commands.choices(
    acao=[
        app_commands.Choice(name="Meme", value="meme"),
        app_commands.Choice(name="Anime", value="anime"),
        app_commands.Choice(name="Piada", value="piada"),
        app_commands.Choice(name="Curiosidade", value="curiosidade"),
        app_commands.Choice(name="Dado", value="dado"),
        app_commands.Choice(name="Moeda", value="moeda"),
        app_commands.Choice(name="Escolher", value="escolher"),
    ],
    tipo_anime=[app_commands.Choice(name=a.capitalize(), value=a) for a in anime.ACOES],
)
async def cmd_fun(interaction: discord.Interaction,
                  acao: app_commands.Choice[str],
                  opcoes: str = None, lados: int = 6,
                  tipo_anime: app_commands.Choice[str] = None):
    if not _auth(interaction):
        return await interaction.response.send_message(embed=erro("Sem permissão"), ephemeral=True)

    val = acao.value

    if val == "meme":
        await interaction.response.defer(ephemeral=True)
        m = await memes.buscar()
        if not m:
            return await interaction.followup.send(embed=erro("Não consegui buscar meme"), ephemeral=True)
        e = criar(
            title=m['titulo'][:250],
            cor="fun",
            url=m.get("post"),
            imagem=m["url"],
            rodape=f"r/{m['subreddit']} • {m['upvotes']} upvotes"
        )
        return await interaction.followup.send(embed=e, ephemeral=True)

    if val == "anime":
        await interaction.response.defer(ephemeral=True)
        img = await anime.imagem(tipo_anime.value if tipo_anime else None)
        if not img:
            return await interaction.followup.send(embed=erro("Não consegui buscar anime"), ephemeral=True)
        e = criar(
            title=img['acao'].capitalize(),
            description=f"*\"{anime.frase()}\"*",
            cor="anime",
            imagem=img["url"],
            rodape=f"{img['anime']} • {img['artista']}"
        )
        return await interaction.followup.send(embed=e, ephemeral=True)

    if val == "piada":
        return await interaction.response.send_message(
            embed=criar("Piada", jokes.piada().replace("😂 ", ""), cor="fun"),
            ephemeral=True)

    if val == "curiosidade":
        return await interaction.response.send_message(
            embed=criar("Curiosidade", jokes.curiosidade().replace("💡 ", ""), cor="info"),
            ephemeral=True)

    if val == "dado":
        if lados < 2 or lados > 1000:
            return await interaction.response.send_message(
                embed=aviso("Valor inválido", "Entre 2 e 1000."), ephemeral=True)
        resultado = rnd.dado(lados).replace("🎲 ", "")
        return await interaction.response.send_message(
            embed=criar("Rolagem de dado", resultado, cor="fun",
                        campos=[{"nome": "Lados", "valor": str(lados), "inline": True}]),
            ephemeral=True)

    if val == "moeda":
        resultado = rnd.moeda().replace("💰 ", "")
        return await interaction.response.send_message(
            embed=criar("Cara ou coroa", resultado, cor="fun"),
            ephemeral=True)

    if val == "escolher":
        if not opcoes:
            return await interaction.response.send_message(
                embed=aviso("Falta as opções", "Use: `Pizza, Sushi, Hambúrguer`"),
                ephemeral=True)
        lista = [o.strip() for o in opcoes.split(",") if o.strip()]
        resultado = rnd.escolher(lista)
        return await interaction.response.send_message(
            embed=criar("Escolha aleatória", resultado, cor="fun",
                        campos=[{"nome": "Opções", "valor": " • ".join(lista), "inline": False}]),
            ephemeral=True)