"""Notícias com cache para performance."""
import feedparser
import random
import time
from urllib.parse import quote

CACHE_TTL = 1800  # 30 minutos
_cache = {}

CATEGORIAS = {
    "geral": [
        ("G1", "https://g1.globo.com/rss/g1/"),
        ("UOL", "https://rss.uol.com.br/feed/noticias.xml"),
        ("BBC Brasil", "https://www.bbc.com/portuguese/index.xml"),
    ],
    "tecnologia": [
        ("TecMundo", "https://www.tecmundo.com.br/rss"),
        ("Canaltech", "https://canaltech.com.br/rss/"),
        ("Olhar Digital", "https://olhardigital.com.br/feed/"),
    ],
    "games": [
        ("IGN Brasil", "https://br.ign.com/feed.xml"),
        ("Voxel", "https://www.voxel.com.br/rss"),
    ],
    "economia": [
        ("InfoMoney", "https://www.infomoney.com.br/feed/"),
        ("Exame", "https://exame.com/feed/"),
    ],
    "mundo": [
        ("G1 Mundo", "https://g1.globo.com/rss/g1/mundo/"),
        ("BBC Mundo", "https://www.bbc.com/mundo/index.xml"),
    ],
    "ciencia": [
        ("G1 Ciência", "https://g1.globo.com/rss/g1/ciencia-e-saude/"),
        ("Superinteressante", "https://super.abril.com.br/feed/"),
    ],
    "esportes": [
        ("GE", "https://ge.globo.com/rss/ge/"),
    ],
    "politica": [
        ("G1 Política", "https://g1.globo.com/rss/g1/politica/"),
    ],
}

GOOGLE_NEWS = "https://news.google.com/rss/search?q={}&hl=pt-BR&gl=BR&ceid=BR:pt-419"


def _parse_feed(url, fonte, limite=5):
    try:
        feed = feedparser.parse(url)
        return [{
            "titulo": e.title, "link": e.link, "fonte": fonte,
            "data": e.get("published", "")
        } for e in feed.entries[:limite]]
    except Exception:
        return []


def buscar(tema: str = "geral", limite: int = 8) -> list:
    chave = f"{tema}|{limite}"
    if chave in _cache:
        ts, dados = _cache[chave]
        if time.time() - ts < CACHE_TTL:
            return dados

    tema = tema.strip().lower()
    if tema in CATEGORIAS:
        todas = []
        for fonte, url in CATEGORIAS[tema]:
            todas.extend(_parse_feed(url, fonte, limite=3))
        random.shuffle(todas)
        resultado = todas[:limite]
    else:
        url = GOOGLE_NEWS.format(quote(tema))
        try:
            feed = feedparser.parse(url)
            resultado = [{
                "titulo": e.title, "link": e.link,
                "fonte": e.get("source", {}).get("title", "Google News"),
                "data": e.get("published", "")
            } for e in feed.entries[:limite]]
        except Exception:
            resultado = []

    _cache[chave] = (time.time(), resultado)
    return resultado


def temas_disponiveis() -> list:
    return list(CATEGORIAS.keys())