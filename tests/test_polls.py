"""Testa criação e votação de enquetes."""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.polls import manager as polls
from services.polls.manager import EMOJIS


def testar():
    print("=" * 60)
    print("🧪 TESTE DE ENQUETES")
    print("=" * 60)

    pid, poll = polls.criar("Qual sua linguagem favorita?",
                            ["Python", "JavaScript", "Rust"])
    print(f"✅ Enquete criada: {pid}")
    print(f"   Pergunta: {poll['pergunta']}")
    print(f"   Opções: {poll['opcoes']}")

    assert len(poll["opcoes"]) == 3, "❌ Deveria ter 3 opções"

    print("\n--- VOTANDO ---")
    polls.votar(pid, 0, 111)
    polls.votar(pid, 0, 222)
    polls.votar(pid, 1, 333)
    print("✅ 3 votos registrados")

    polls.votar(pid, 2, 111)
    print("✅ 111 trocou voto para Rust")

    print("\n--- RESULTADO ---")
    res = polls.resultados(pid)
    print(res)

    assert res is not None, "❌ Resultado nulo"
    assert "Rust" in res, "❌ Deveria mencionar Rust"

    r = polls.resultados("naoexiste")
    print(f"\n🔍 Enquete inexistente: {r}")
    assert r is None, "❌ Deveria retornar None"

    ok = polls.votar("naoexiste", 0, 444)
    print(f"🔍 Voto em enquete inexistente: {ok}")
    assert ok is False, "❌ Deveria retornar False"

    print(f"\n📌 Emojis disponíveis: {' '.join(EMOJIS[:5])}")
    print("\n✅ TODOS OS TESTES DE ENQUETES PASSARAM!")


if __name__ == "__main__":
    testar()