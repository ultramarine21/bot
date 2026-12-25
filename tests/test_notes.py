"""Testa notas e lembretes (CRUD completo)."""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timedelta
from core.database import inicializar
from core import db_notes

USER_ID_TESTE = 88888


def testar():
    print("=" * 60)
    print("🧪 TESTE DE NOTAS E LEMBRETES")
    print("=" * 60)
    inicializar()

    for n in db_notes.nota_listar(USER_ID_TESTE):
        db_notes.nota_apagar(USER_ID_TESTE, n['id'])

    print("\n--- NOTAS ---")
    id1 = db_notes.nota_salvar(USER_ID_TESTE, "Comprar leite")
    id2 = db_notes.nota_salvar(USER_ID_TESTE, "Pagar boleto")
    print(f"✅ Notas criadas: #{id1}, #{id2}")

    notas = db_notes.nota_listar(USER_ID_TESTE)
    print(f"📋 Total de notas: {len(notas)}")
    assert len(notas) == 2, "❌ Deveria ter 2 notas"

    ok = db_notes.nota_apagar(USER_ID_TESTE, id1)
    print(f"🗑️ Apagar nota #{id1}: {'✅' if ok else '❌'}")
    assert ok, "❌ Falha ao apagar nota"

    notas = db_notes.nota_listar(USER_ID_TESTE)
    assert len(notas) == 1, "❌ Deveria ter 1 nota"

    print("\n--- LEMBRETES ---")
    agora = datetime.now()
    l1 = db_notes.lembrete_criar(USER_ID_TESTE, "Tomar remédio", agora + timedelta(minutes=10))
    l2 = db_notes.lembrete_criar(USER_ID_TESTE, "Reunião", agora + timedelta(hours=2))
    print(f"✅ Lembretes criados: #{l1}, #{l2}")

    ls = db_notes.lembrete_listar(USER_ID_TESTE)
    print(f"📋 Lembretes pendentes: {len(ls)}")
    assert len(ls) == 2, "❌ Deveria ter 2 lembretes"

    db_notes.lembrete_marcar_enviado(l1)
    ls = db_notes.lembrete_listar(USER_ID_TESTE)
    print(f"✅ Após marcar #l1 como enviado: {len(ls)} pendente(s)")
    assert len(ls) == 1, "❌ Deveria ter 1 pendente"

    db_notes.lembrete_apagar(USER_ID_TESTE, l2)
    print(f"🗑️ Apagar lembrete #{l2}")

    print("\n--- PENDENTES (vencidos) ---")
    db_notes.lembrete_criar(USER_ID_TESTE, "VENCIDO", agora - timedelta(minutes=5))
    pend = db_notes.lembrete_pendentes()
    print(f"⏰ Lembretes vencidos: {len(pend)}")
    assert len(pend) >= 1, "❌ Deveria ter 1+ vencido"

    for l in db_notes.lembrete_listar(USER_ID_TESTE):
        db_notes.lembrete_apagar(USER_ID_TESTE, l['id'])
    for n in db_notes.nota_listar(USER_ID_TESTE):
        db_notes.nota_apagar(USER_ID_TESTE, n['id'])

    print("\n✅ TODOS OS TESTES DE NOTAS PASSARAM!")


if __name__ == "__main__":
    testar()