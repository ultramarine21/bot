"""Testa clima e notícias."""
import sys, os, asyncio
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.info import weather, news


async def testar():
    print("=" * 60)
    print("🧪 TESTE DE INFORMAÇÕES")
    print("=" * 60)

    print("\n--- CLIMA ---")
    for cidade in ["São Paulo", "Rio de Janeiro", "Lisboa"]:
        d = await weather.buscar(cidade)
        if d:
            print(f"✅ {d['cidade']}: {d['temp']}°C | {d['clima']} | "
                  f"Umidade {d['umidade']}% | Vento {d['vento']} km/h")
        else:
            print(f"❌ {cidade}: não encontrada")

    print("\n--- NOTÍCIAS ---")
    for tema in ["g1", "tecnologia", "economia"]:
        ns = news.buscar(tema, 3)
        print(f"📰 {tema.upper()}: {len(ns)} notícia(s)")
        for n in ns[:2]:
            print(f"   • {n['titulo'][:70]}")

    print(f"\n📋 Temas disponíveis: {news.temas_disponiveis()}")
    print("\n✅ TESTES DE INFO CONCLUÍDOS!")


if __name__ == "__main__":
    asyncio.run(testar())