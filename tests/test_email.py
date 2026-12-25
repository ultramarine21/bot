import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.email.connector import conectar, fechar
from services.email.parser import baixar_email, extrair_corpo
from services.email.extractor import ExtratorDeDados
from services.email.classifier import identificar
from config import EMAIL_USER


def testar():
    print("=" * 60)
    print(f"🧪 TESTE DE E-MAIL: {EMAIL_USER}")
    print("=" * 60)
    mail = None
    try:
        mail = conectar()
        status, ids = mail.search(None, 'ALL')
        ids = ids[0].split()[-3:] if ids[0] else []
        if not ids:
            return print("❌ Nenhum e-mail encontrado.")
        for i, num in enumerate(reversed(ids), 1):
            msg = baixar_email(mail, num)
            if not msg: continue
            assunto = msg.get('Subject', '-')
            corpo = extrair_corpo(msg)
            dados = ExtratorDeDados.extrair(corpo)
            tipo = identificar(assunto, corpo)
            print(f"\n--- E-MAIL {i} ---")
            print(f"📅 {msg.get('Date', '-')}")
            print(f"👤 {msg.get('From', '-')}")
            print(f"📌 {assunto}")
            print(f"🏷️ Tipo: {tipo}")
            print(f"🆔 Pedido: {dados['pedido']} | 💰 {dados['valor']}")
            print(f"📝 {dados['texto_limpo'][:200]}...")
    except Exception as e:
        print(f"❌ ERRO: {e}")
    finally:
        if mail: fechar(mail)


if __name__ == "__main__":
    testar()