from core.payload import NotificacaoPayload


def montar(assunto, remetente, data, dados, tipo, info_filtro=None):
    """Monta o payload com base no filtro que bateu."""
    if info_filtro:
        nome_filtro = info_filtro["nome"]
        emoji = info_filtro["emoji"]
        cor = info_filtro["cor"]
    else:
        nome_filtro = "E-mail"
        emoji = "📧"
        cor = "azul"

    # 🔥 Título simples: só emoji + nome do filtro
    titulo = f"{emoji} {nome_filtro}"

    campos = [
        {"nome": "Data/Hora", "valor": data, "inline": False},
        {"nome": "Assunto", "valor": assunto, "inline": False},
        {"nome": "Pedido", "valor": dados['pedido'], "inline": True},
        {"nome": "Valor", "valor": dados['valor'], "inline": True},
        {"nome": "Código", "valor": f"`{dados['codigo']}`", "inline": True},
        {"nome": "Mensagem", "valor": f"```{dados['texto_limpo'][:1500]}```", "inline": False},
    ]
    campos = [c for c in campos if not str(c['valor']).startswith('Não')]

    return NotificacaoPayload(
        titulo=titulo,
        descricao=f"De: {remetente}",
        campos=campos,
        rodape=f"Filtro: {nome_filtro}",
        cor=cor
    )