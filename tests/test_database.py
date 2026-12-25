"""Testa todas as funções do SQLite."""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timedelta
from core.database import inicializar
from core import db_email, db_notes, db_cron


def testar():
    print("=" * 60)
    print("🧪 TESTE DE BANCO DE DADOS")
    print("=" * 60)
    inicializar()

    db_email.registrar({"assunto": "Teste", "remetente": "a@b.com",
                        "data": datetime.now().isoformat(), "tipo": "venda",
                        "pedido": "#123", "valor": 99.9, "codigo": "ABC"})
    stats = db_email.estatisticas()
    print(f"✅ E-mails: {stats['total_emails']} | Vendas: {stats['total_vendas']} | R$ {stats['total_valor']}")
    assert stats['total_emails'] > 0, "❌ Nenhum e-mail registrado"

    nid = db_notes.nota_salvar(999, "nota de teste")
    notas = db_notes.nota_listar(999)
    print(f"✅ Notas: {len(notas)} | Última: {notas[0]['texto']}")
    assert len(notas) > 0, "❌ Nota não salva"
    db_notes.nota_apagar(999, nid)

    quando = datetime.now() + timedelta(minutes=5)
    lid = db_notes.lembrete_criar(999, "lembrete teste", quando)
    ls = db_notes.lembrete_listar(999)
    print(f"✅ Lembretes: {len(ls)}")
    assert len(ls) > 0, "❌ Lembrete não salvo"
    db_notes.lembrete_apagar(999, lid)

    db_cron.criar("Teste Cron", intervalo=60)
    job = db_cron.get("Teste Cron")
    print(f"✅ Cron: {job['nome']} | Ativo: {job['ativo']} | {job['intervalo_minutos']} min")
    assert job is not None, "❌ Job não criado"

    print("\n✅ TODOS OS TESTES DE BANCO PASSARAM!")


if __name__ == "__main__":
    testar()