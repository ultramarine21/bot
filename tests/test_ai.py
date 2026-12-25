"""Testa Groq e Gemini (com fallback)."""
import sys, os, asyncio
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import GROQ_API_KEY, GEMINI_API_KEY, IA_PADRAO
from services.ai.client import perguntar, _groq, _gemini


async def testar():
    print("=" * 60)
    print("🧪 TESTE DE IA (Groq + Gemini)")
    print("=" * 60)
    print(f"IA padrão: {IA_PADRAO}")
    print(f"Groq configurado: {'✅' if GROQ_API_KEY else '❌'}")
    print(f"Gemini configurado: {'✅' if GEMINI_API_KEY else '❌'}")

    if not GROQ_API_KEY and not GEMINI_API_KEY:
        return print("\n⚠️ Nenhuma chave configurada. Adicione no .env")

    if GROQ_API_KEY:
        print("\n--- GROQ ---")
        r = await _groq("Diga apenas: OK", "Responda em 1 palavra.")
        print(f"Resposta: {r[:80] if r else '❌ Falhou'}")

    if GEMINI_API_KEY:
        print("\n--- GEMINI ---")
        r = await _gemini("Diga apenas: OK", "Responda em 1 palavra.")
        print(f"Resposta: {r[:80] if r else '❌ Falhou'}")

    print("\n--- FALLBACK (perguntar) ---")
    r = await perguntar("Qual é 2+2? Responda em 1 linha.")
    print(f"Resposta: {r[:200]}")
    print("\n✅ TESTE DE IA CONCLUÍDO!")


if __name__ == "__main__":
    asyncio.run(testar())