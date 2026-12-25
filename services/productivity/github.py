"""Busca repositórios em alta pela API pública de busca do GitHub."""
import aiohttp
from datetime import date, timedelta


async def trending(tema=""):
    since = date.today() - timedelta(days=7)
    query = f"created:>{since.isoformat()} stars:>20"
    if tema and tema.casefold() not in {"tecnologia", "geral", "github"}:
        query += f" language:{tema}"
    params = {"q": query, "sort": "stars", "order": "desc", "per_page": 5}
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "BotTudoEmUm"}
    timeout = aiohttp.ClientTimeout(total=10)
    try:
        async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
            async with session.get("https://api.github.com/search/repositories", params=params) as response:
                if response.status != 200:
                    return []
                data = await response.json()
                return [{"name": item["full_name"], "url": item["html_url"],
                         "stars": item["stargazers_count"], "description": item.get("description") or "Sem descrição"}
                        for item in data.get("items", [])]
    except (aiohttp.ClientError, TimeoutError):
        return []
