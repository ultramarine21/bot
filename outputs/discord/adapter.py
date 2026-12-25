"""Converte o Payload neutro em Embed do Discord."""
import discord
from core.embed_style import CORES, RODAPE


def payload_para_embed(payload):
    """
    Recebe um NotificacaoPayload e retorna um discord.Embed.
    Usa a paleta de cores centralizada do embed_style.
    """
    embed = discord.Embed(
        title=payload.titulo,
        description=payload.descricao,
        color=CORES.get(payload.cor, discord.Color.blue())
    )
    for campo in payload.campos:
        embed.add_field(
            name=campo["nome"],
            value=campo["valor"],
            inline=campo.get("inline", False)
        )
    embed.set_footer(text=payload.rodape or RODAPE)
    return embed