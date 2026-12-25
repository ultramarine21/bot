from datetime import datetime
from core.db_email import registrar
from config import FILTER_DOMAIN
from .connector import conectar, buscar_nao_lidos, fechar
from .parser import baixar_email, extrair_corpo, extrair_data_brasil
from .extractor import ExtratorDeDados
from .classifier import identificar
from .payload_builder import montar

ultimo_payload = None
ultimo_email_bruto = None


async def buscar_novos_payloads(debug=False):
    global ultimo_payload, ultimo_email_bruto
    payloads, para_proc, mail = [], [], None
    try:
        mail = conectar()
        if debug:
            status, ids = mail.search(None, 'ALL')
            ids = ids[0].split()[-5:] if ids[0] else []
        else:
            ids = buscar_nao_lidos(mail)
        if not ids:
            return [], []

        for num in ids:
            msg = baixar_email(mail, num)
            if not msg:
                continue
            remetente = msg.get('From', '')
            assunto = msg.get('Subject', 'Sem Assunto')
            data = extrair_data_brasil(msg)          # ← CONVERTIDO
            corpo = extrair_corpo(msg)

            info_filtro = identificar(assunto, corpo, remetente)
            if not info_filtro and not debug:
                continue

            dados = ExtratorDeDados.extrair(corpo)
            ultimo_email_bruto = {"assunto": assunto, "remetente": remetente,
                                  "data": data, "corpo": corpo[:500]}

            tipo = info_filtro["tipo"] if info_filtro else "aviso"
            registrar({"assunto": assunto, "remetente": remetente, "data": data,
                       "tipo": tipo, "pedido": dados['pedido'],
                       "valor": dados['valor'], "codigo": dados['codigo']})

            payload = montar(assunto, remetente, data, dados, tipo,
                             info_filtro=info_filtro)
            ultimo_payload = payload
            payloads.append(payload)
            para_proc.append((num, payload))

        return payloads, para_proc
    except Exception as e:
        print(f"[{datetime.now()}] ❌ Erro: {e}")
        return [], []
    finally:
        if mail:
            fechar(mail)


def obter_ultimo_email_bruto():
    return ultimo_email_bruto