"""Padrão visual profissional para todos os embeds."""
import discord

CORES = {
    "sucesso": discord.Color.green(),
    "erro": discord.Color.red(),
    "info": discord.Color.blue(),
    "aviso": discord.Color.orange(),
    "ia": discord.Color.purple(),
    "fun": discord.Color.gold(),
    "cron": discord.Color.from_rgb(255, 140, 0),
    "nota": discord.Color.from_rgb(88, 101, 242),
    "email": discord.Color.from_rgb(87, 242, 135),
    "anime": discord.Color.purple(),
}

RODAPE = "Bot DFG"


def criar(titulo, descricao=None, cor="info", campos=None,
          rodape=None, imagem=None, autor=None, url=None):
    e = discord.Embed(
        title=titulo,
        description=descricao,
        color=CORES.get(cor, discord.Color.blue()),
        url=url
    )
    if autor:
        e.set_author(name=autor)
    if campos:
        for c in campos:
            e.add_field(
                name=c.get("nome", "—"),
                value=str(c.get("valor", "—")),
                inline=c.get("inline", False)
            )
    if imagem:
        e.set_image(url=imagem)
    e.set_footer(text=rodape or RODAPE)
    return e


def sucesso(titulo, descricao=None, **kwargs):
    return criar(titulo, descricao, cor="sucesso", **kwargs)


def erro(titulo, descricao=None, **kwargs):
    return criar(titulo, descricao, cor="erro", **kwargs)


def info(titulo, descricao=None, **kwargs):
    return criar(titulo, descricao, cor="info", **kwargs)


def aviso(titulo, descricao=None, **kwargs):
    return criar(titulo, descricao, cor="aviso", **kwargs)