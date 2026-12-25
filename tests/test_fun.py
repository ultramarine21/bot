"""Testa memes, piadas, curiosidades, dados, moedas."""
import sys, os, asyncio
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.fun import memes, jokes, random as rnd


async def testar():
    print("=" * 60)
    print("🧪 TESTE DE DIVERSÃO")
    print("=" * 60)

    p = jokes.piada()
    print(f"😂 Piada: {p[:80]}")
    assert "😂" in p, "❌ Piada falhou"

    c = jokes.curiosidade()
    print(f"💡 Curiosidade: {c[:80]}")
    assert "💡" in c, "❌ Curiosidade falhou"

    d = rnd.dado(20)
    print(f"🎲 Dado: {d}")
    assert "🎲" in d, "❌ Dado falhou"

    m = rnd.moeda()
    print(f"💰 Moeda: {m}")
    assert "Cara" in m or "Coroa" in m, "❌ Moeda falhou"

    e = rnd.escolher(["Pizza", "Sushi", "Hambúrguer"])
    print(f"🤔 Escolha: {e}")
    assert "🤔" in e, "❌ Escolha falhou"

    print("\n--- Meme (Reddit) ---")
    meme = await memes.buscar()
    if meme:
        print(f"✅ Meme: {meme['titulo'][:60]}")
        print(f"   URL: {meme['url'][:60]}...")
    else:
        print("⚠️ Não consegui buscar meme (bloqueio do Reddit)")

    print("\n✅ TODOS OS TESTES DE DIVERSÃO PASSARAM!")


if __name__ == "__main__":
    asyncio.run(testar())