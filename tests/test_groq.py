"""Testa modelos Groq com o novo formato (com prefixo)."""
import sys, os, asyncio, aiohttp
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import GROQ_API_KEY


MODELOS_NOVOS = [
    "meta-llama/llama-4-scout-17b-16e-instruct",
    "meta-llama/llama-4-maverick-17b-128e-instruct",
    "meta-llama/llama-3.3-70b-versatile",
    "meta-llama/llama-3.1-8b-instant",
    "qwen/qwen3-32b",
    "moonshotai/kimi-k2-instruct",
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "deepseek-r1-distill-llama-70b",
    "gemma2-9b-it",
]


async def testar():
    print("=" * 60)
    print("🧪 TESTANDO MODELOS GROQ (NOVO FORMATO)")
    print("=" * 60)

    if not GROQ_API_KEY:
        return print("❌ Chave vazia!")

    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}

    funcionaram = []
    for modelo in MODELOS_NOVOS:
        payload = {"model": modelo, "messages": [{"role": "user", "content": "Diga OK"}],
                   "max_tokens": 20}
        try:
            async with aiohttp.ClientSession() as s:
                async with s.post(url, headers=headers, json=payload, timeout=20) as r:
                    if r.status == 200:
                        d = await r.json()
                        resposta = d["choices"][0]["message"]["content"]
                        print(f"  ✅ {modelo}")
                        print(f"     → {resposta}")
                        funcionaram.append(modelo)
                    else:
                        texto = await r.text()
                        erro = texto[:120].replace("\n", " ")
                        print(f"  ❌ {modelo} ({r.status}): {erro}")
        except Exception as e:
            print(f"  ❌ {modelo}: {e}")

    print("\n" + "=" * 60)
    if funcionaram:
        print(f"🎉 {len(funcionaram)} MODELO(S) FUNCIONARAM:")
        for m in funcionaram:
            print(f"   • {m}")
    else:
        print("❌ Nenhum modelo funcionou. Verifique a chave.")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(testar())