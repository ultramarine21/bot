"""Testa busca e filtros de concursos."""
import sys, os, asyncio
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.concursos.scraper import buscar_concursos, buscar_todas_fontes
from services.concursos.filtros import aplicar_filtros


async def testar():
    print("=" * 60)
    print("🧪 TESTE DE CONCURSOS")
    print("=" * 60)

    print("\n--- BUSCANDO (fonte única) ---")
    cs = await buscar_concursos("concursosnobrasil")
    print(f"✅ Encontrados: {len(cs)} concurso(s)")

    print("\n--- BUSCANDO (todas as fontes) ---")
    todos = await buscar_todas_fontes()
    print(f"✅ Total: {len(todos)} concurso(s)")

    print("\n--- TESTANDO FILTROS ---")
    filtros_testes = [
        {"palavra_chave": "analista"},
        {"uf": "SP"},
        {"salario_minimo": 3000},
        {"vagas_minimas": 5},
        {"palavra_chave": "professor", "uf": "SP", "salario_minimo": 2000},
    ]

    for f in filtros_testes:
        res = aplicar_filtros(todos, f)
        print(f"🔍 Filtro {f}: {len(res)} resultado(s)")

    res = aplicar_filtros(todos, {})
    print(f"\n🔍 Sem filtros: {len(res)} resultado(s)")
    assert len(res) == len(todos), "❌ Filtro vazio deveria retornar tudo"

    print("\n✅ TODOS OS TESTES DE CONCURSOS PASSARAM!")


if __name__ == "__main__":
    asyncio.run(testar())