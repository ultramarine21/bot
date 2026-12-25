import imaplib
from datetime import datetime
from config import EMAIL_USER, EMAIL_PASS, IMAP_SERVER, FILTER_DOMAIN


def conectar():
    print(f"[{datetime.now()}] 🔍 Conectando ao {IMAP_SERVER}...")
    mail = imaplib.IMAP4_SSL(IMAP_SERVER)
    mail.login(EMAIL_USER, EMAIL_PASS)
    mail.select('INBOX')
    return mail


def buscar_nao_lidos(mail):
    hoje = datetime.now().strftime("%d-%b-%Y")
    filtro = f'(UNSEEN FROM "{FILTER_DOMAIN}" SINCE "{hoje}")'
    status, ids = mail.search(None, filtro)
    if status != 'OK' or not ids[0]:
        return []
    return ids[0].split()


def fechar(mail):
    try:
        mail.close(); mail.logout()
        print(f"[{datetime.now()}] 🔌 Desconectado.")
    except Exception:
        pass