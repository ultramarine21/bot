import aiohttp
from config import GROQ_API_KEY, GEMINI_API_KEY, IA_PADRAO

# Lista de modelos para tentar (do mais novo ao mais antigo)
#

GROQ_MODELOS = ["openai/gpt-oss-120b","openai/gpt-oss-20b",]
GEMINI_MODELOS = ["gemini-3.6-flash", "gemini-2.5-flash", "gemini-2.0-flash"]


async def _groq(prompt: str, sistema: str):
    if not GROQ_API_KEY: return None
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    for modelo in GROQ_MODELOS:
        payload = {"model": modelo, "messages": [
            {"role": "system", "content": sistema},
            {"role": "user", "content": prompt}
        ], "max_tokens": 800}
        try:
            async with aiohttp.ClientSession() as s:
                async with s.post(url, headers=headers, json=payload, timeout=30) as r:
                    if r.status == 200:
                        return (await r.json())["choices"][0]["message"]["content"]
                    print(f"⚠️ Groq {modelo}: HTTP {r.status}")
        except Exception as e:
            print(f"⚠️ Groq {modelo}: {e}")
    return None


async def _gemini(prompt: str, sistema: str):
    if not GEMINI_API_KEY: return None
    headers = {"Content-Type": "application/json", "x-goog-api-key": GEMINI_API_KEY}
    payload = {"system_instruction": {"parts": [{"text": sistema}]},
               "contents": [{"parts": [{"text": prompt}]}]}
    for modelo in GEMINI_MODELOS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
        try:
            async with aiohttp.ClientSession() as s:
                async with s.post(url, headers=headers, json=payload, timeout=30) as r:
                    if r.status == 200:
                        data = await r.json()
                        return data["candidates"][0]["content"]["parts"][0]["text"]
                    print(f"⚠️ Gemini {modelo}: HTTP {r.status}")
        except Exception as e:
            print(f"⚠️ Gemini {modelo}: {e}")
    return None


async def perguntar(prompt: str, sistema: str = "Você é um assistente útil que responde em português.") -> str:
    provedores = {"groq": _groq, "gemini": _gemini}
    ordem = [IA_PADRAO] + [p for p in provedores if p != IA_PADRAO]
    for nome in ordem:
        fn = provedores.get(nome)
        if not fn: continue
        try:
            r = await fn(prompt, sistema)
            if r: return r
        except Exception:
            continue
    return "❌ Todas as IAs falharam. Tente novamente em alguns minutos."