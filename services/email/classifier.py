"""Classifica e-mails em categorias conforme os filtros."""
from config import FILTROS


def identificar(assunto: str, corpo: str, remetente: str = "") -> dict:
    """
    Retorna o filtro que bateu ou None.
    Ex: {"nome": "DFG Games", "emoji": "🛒", "cor": "verde", "tipo": "venda"}
    """
    texto = (assunto + " " + corpo + " " + remetente).lower()

    for filtro in FILTROS:
        # 1. Verifica se o domínio está no remetente
        if filtro["dominio"].lower() not in remetente.lower():
            continue

        # 2. Verifica se alguma palavra-chave está no texto
        for palavra in filtro.get("palavras_chave", []):
            if palavra.lower() in texto:
                return {
                    "nome": filtro["nome"],
                    "emoji": filtro.get("emoji", "📧"),
                    "cor": filtro.get("cor", "azul"),
                    "tipo": "venda",
                }

        # Se bateu o domínio mas não a palavra-chave, classifica como aviso
        return {
            "nome": filtro["nome"],
            "emoji": filtro.get("emoji", "📧"),
            "cor": filtro.get("cor", "azul"),
            "tipo": "aviso",
        }

    return None  # Não bateu em nenhum filtro


def deve_processar(assunto: str, corpo: str, remetente: str) -> bool:
    """Retorna True se o e-mail bate em algum filtro."""
    return identificar(assunto, corpo, remetente) is not None