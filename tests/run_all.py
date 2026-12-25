"""Executa todos os testes em sequência."""
import sys, os, asyncio
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from test_database import testar as t_db
from test_notes import testar as t_notes
from test_polls import testar as t_polls
from test_email import testar as t_email
from test_fun import testar as t_fun
from test_info import testar as t_info
from test_ai import testar as t_ai
from test_concursos import testar as t_concursos


def separador(nome):
    print("\n" + "=" * 60)
    print(f"🚀 EXECUTANDO: {nome}")
    print("=" * 60)


async def main():
    testes_sync = [
        ("BANCO DE DADOS", t_db),
        ("NOTAS E LEMBRETES", t_notes),
        ("ENQUETES", t_polls),
        ("E-MAIL", t_email),
    ]
    testes_async = [
        ("DIVERSÃO", t_fun),
        ("INFORMAÇÕES", t_info),
        ("IA (Groq + Gemini)", t_ai),
        ("CONCURSOS", t_concursos),
    ]

    resultados = {}

    for nome, fn in testes_sync:
        separador(nome)
        try:
            fn()
            resultados[nome] = "✅ PASSOU"
        except Exception as e:
            resultados[nome] = f"❌ FALHOU: {e}"

    for nome, fn in testes_async:
        separador(nome)
        try:
            await fn()
            resultados[nome] = "✅ PASSOU"
        except Exception as e:
            resultados[nome] = f"❌ FALHOU: {e}"

    print("\n" + "=" * 60)
    print("📊 RESUMO DOS TESTES")
    print("=" * 60)
    for nome, r in resultados.items():
        print(f"{r:30} | {nome}")


if __name__ == "__main__":
    asyncio.run(main())