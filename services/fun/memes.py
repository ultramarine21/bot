import aiohttp

API = "https://meme-api.com/gimme"


async def buscar(subreddit: str = None) -> dict:
    url = f"{API}/{subreddit}" if subreddit else API
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get(url, timeout=15) as r:
                if r.status != 200:
                    return None
                d = await r.json()
                return {
                    "titulo": d.get("title", "Meme"),
                    "url": d.get("url"),
                    "upvotes": d.get("ups", 0),
                    "subreddit": d.get("subreddit", "?"),
                    "post": d.get("postLink", "")
                }
    except Exception as e:
        print(f"❌ Meme erro: {e}")
        return None