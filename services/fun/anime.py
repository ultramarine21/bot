import aiohttp
import random
import discord

ACOES = ["hug", "pat", "kiss", "cuddle", "wink", "wave", "highfive", "happy"]

FRASES = [
    "O importante não é o que você perdeu, mas o que você faz com o que sobrou. – Naruto",
    "Se você não arriscar, não pode criar um futuro. – Luffy (One Piece)",
    "Não é o rosto que faz um herói, são as ações. – All Might (MHA)",
    "Desistir é o que torna um sonho impossível. – Naruto Uzumaki",
    "Não importa o quão difícil seja, levante-se e continue. – Tanjiro",
    "Se você vai fazer algo, faça direito. – Levi Ackerman",
    "Um herói é aquele que persevera. – Midoriya",
    "Mesmo que o mundo esteja contra você, nunca desista. – Edward Elric",
]


async def imagem(acao: str = None) -> dict:
    if acao not in ACOES:
        acao = random.choice(ACOES)
    url = f"https://nekos.best/api/v2/{acao}"
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get(url, timeout=15) as r:
                if r.status != 200:
                    return None
                data = await r.json()
                item = data["results"][0]
                return {
                    "url": item["url"],
                    "artista": item.get("artist_name", "Desconhecido"),
                    "anime": item.get("anime_name", "?"),
                    "acao": acao,
                }
    except Exception as e:
        print(f"❌ Anime erro: {e}")
        return None


def frase() -> str:
    return random.choice(FRASES)


async def criar_embed_aleatorio() -> discord.Embed:
    """Cria um Embed pronto para envio automático."""
    img = await imagem()
    if not img:
        return None
    e = discord.Embed(
        title=f"🎌 Momento Anime - {img['acao'].capitalize()}!",
        description=f"*\"{frase()}\"*",
        color=discord.Color.purple()
    )
    e.set_image(url=img["url"])
    e.set_footer(text=f"Anime: {img['anime']} • Artista: {img['artista']}")
    return e