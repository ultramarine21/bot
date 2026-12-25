"""Diagnóstico: mostra os últimos e-mails não lidos."""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.email.connector import conectar, fechar
from services.email.parser import baixar_email


def diagnosticar():
    print("=" * 60)
    print("🔍 DIAGNÓSTICO DE E-MAILS")
    print("=" * 60)

    mail = None
    try:
        mail = conectar()

        # Todos os não lidos
        s, i = mail.search(None, 'UNSEEN')
        ids = i[0].split() if i[0] else []
        print(f"\n📬 Total de NÃO LIDOS: {len(ids)}")

        # Mostra até 10
        for num in ids[:10]:
            msg = baixar_email(mail, num)
            if not msg: continue
            remetente = msg.get('From', '?')
            assunto = msg.get('Subject', '?')
            data = msg.get('Date', '?')
            print(f"\n  📧 De: {remetente}")
            print(f"     Assunto: {assunto}")
            print(f"     Data: {data}")

        # Total na caixa
        s, i = mail.search(None, 'ALL')
        total = len(i[0].split()) if i[0] else 0
        print(f"\n📦 Total na caixa de entrada: {total}")

        # Não lidos da DFG
        s, i = mail.search(None, 'UNSEEN FROM "dfg.com.br"')
        dfg = len(i[0].split()) if i[0] else 0
        print(f"🎯 Não lidos da DFG (dfg.com.br): {dfg}")

    except Exception as e:
        print(f"\n❌ ERRO: {e}")
    finally:
        if mail: fechar(mail)


if __name__ == "__main__":
    diagnosticar()