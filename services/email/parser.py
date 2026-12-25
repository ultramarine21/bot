import email
from email.policy import default
from email.utils import parsedate_to_datetime
from datetime import timezone, timedelta

# Fuso do Brasil (UTC-3)
BRT = timezone(timedelta(hours=-3))


def baixar_email(mail, num):
    status, dados = mail.fetch(num, '(RFC822)')
    if status != 'OK':
        return None
    return email.message_from_bytes(dados[0][1], policy=default)


def extrair_corpo(msg):
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == 'text/plain':
                return part.get_payload(decode=True).decode('utf-8', errors='ignore')
    else:
        return msg.get_payload(decode=True).decode('utf-8', errors='ignore')
    return "Sem conteúdo textual."


def extrair_data_brasil(msg) -> str:
    """Extrai a data do e-mail e converte para horário do Brasil."""
    data_original = msg.get('Date', '')
    if not data_original:
        return "Data não informada"
    try:
        dt = parsedate_to_datetime(data_original)
        # Converte para o fuso do Brasil
        dt_brasil = dt.astimezone(BRT)
        return dt_brasil.strftime("%d/%m/%Y %H:%M")
    except Exception:
        return data_original