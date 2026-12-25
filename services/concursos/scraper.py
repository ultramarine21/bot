"""Concursos com cache para performance."""
import asyncio
import feedparser
import time
from urllib.parse import quote
from datetime import datetime

BASE = "https://news.google.com/rss/search?q={}&hl=pt-BR&gl=BR&ceid=BR:pt-419"
CACHE_TTL = 1800  # 30 minutos
_cache = {}

TEMAS = {
    "abertos": "concurso público inscrições abertas",
    "vagas": "concurso público vagas abertas 2026",
    "edital": "concurso público edital publicado",
}


async def _buscar_tema(tema, uf, palavra_chave):
    query = TEMAS.get(tema, TEMAS["abertos"])
    if uf: query += f" {uf}"
    if palavra_chave: query += f" {palavra_chave}"
    url = BASE.format(quote(query))
    try:
        feed = await asyncio.to_thread(feedparser.parse, url)
        return [{
            "titulo": e.title, "link": e.link,
            "data": e.get("published", datetime.now().isoformat()),
            "fonte": e.get("source", {}).get("title", "Google News"),
        } for e in feed.entries[:10]]
    except Exception as e:
        print(f"❌ Erro: {e}")
        return []


async def buscar_todas_fontes(uf=None, palavra_chave=None):
    chave = f"{uf}|{palavra_chave}"
    if chave in _cache:
        ts, dados = _cache[chave]
        if time.time() - ts < CACHE_TTL:
            return dados

    tarefas = [_buscar_tema(t, uf, palavra_chave) for t in TEMAS.keys()]
    resultados = await asyncio.gather(*tarefas)
    todos = []
    for r in resultados:
        todos.extend(r)

    _cache[chave] = (time.time(), todos)
    return todos


async def buscar_consulta(consulta):
    """Busca consulta em RSS de notícias gerais e editorias de educação/economia."""
    query = f'concurso público {consulta}'
    feeds = [
        ("Google Notícias", BASE.format(quote(query))),
        ("G1 Educação", "https://g1.globo.com/rss/g1/educacao/"),
        ("G1 Economia", "https://g1.globo.com/rss/g1/economia/"),
        ("Agência Brasil Educação", "https://agenciabrasil.ebc.com.br/rss/educacao/feed.xml"),
        ("Agência Brasil Economia", "https://agenciabrasil.ebc.com.br/rss/economia/feed.xml"),
    ]
    termos = [t.casefold() for t in consulta.split() if len(t) > 2]

    async def ler(nome, url):
        feed = await asyncio.to_thread(feedparser.parse, url)
        saida = []
        for entry in feed.entries[:30]:
            title = entry.get("title", "")
            summary = entry.get("summary", "")
            # O Google já filtra a consulta na origem; editorias amplas precisam de filtro local.
            if nome != "Google Notícias" and termos and not any(
                termo in f"{title} {summary}".casefold() for termo in termos
            ):
                continue
            source = entry.get("source", {})
            origem = source.get("title") if hasattr(source, "get") else None
            saida.append({
                "titulo": title or "Oportunidade/Notícia",
                "link": entry.get("link", ""),
                "data": entry.get("published", entry.get("updated", "")),
                "fonte": origem or nome,
            })
        return saida

    try:
        respostas = await asyncio.gather(*(ler(nome, url) for nome, url in feeds), return_exceptions=True)
        resultados = []
        erros = []
        for (nome, _), resposta in zip(feeds, respostas):
            if isinstance(resposta, Exception):
                erros.append(f"{nome}: {resposta}")
            else:
                resultados.extend(resposta)
        if not any(not isinstance(resposta, Exception) for resposta in respostas):
            raise RuntimeError("Todas as fontes RSS falharam: " + "; ".join(erros))
        if erros:
            print("Fontes RSS indisponíveis: " + "; ".join(erros))
        vistos = set()
        unicos = []
        for item in resultados:
            if item["link"] and item["link"] not in vistos:
                vistos.add(item["link"])
                unicos.append(item)
        return unicos
    except Exception as exc:
        print(f"Erro ao buscar monitoria '{consulta}': {exc}")
        raise
