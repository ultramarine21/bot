import re


class ExtratorDeDados:
    @staticmethod
    def extrair(texto):
        pedido = "Não identificado"
        match = re.search(r'pedido\s*#?(\d+)', texto, re.I)
        if match: pedido = f"#{match.group(1)}"

        valor = "Não informado"
        match = re.search(r'(?:Valor a debitar|Total do pedido):\s*R?\$?\s*([\d.,]+)', texto, re.I)
        if match: valor = f"R$ {match.group(1).replace(',', '.')}"

        codigo = "Não informado"
        match = re.search(r'\b(\d{6,})\b', texto)
        if match: codigo = match.group(1)

        limpo = re.sub(r'Olá\s+[A-Za-zÀ-ÿ]+\s+[A-Za-zÀ-ÿ]+(?:\s+[A-Za-zÀ-ÿ]+)*,',
                       'Olá [Nome removido],', texto)
        limpo = re.sub(r'https?://[^\s]+', '[link removido]', limpo)
        limpo = re.sub(r'token=[a-zA-Z0-9_-]+', '[token removido]', limpo)
        limpo = re.sub(r'challengeID=[a-zA-Z0-9]+', '[id removido]', limpo)
        limpo = re.sub(r'[a-zA-Z0-9_-]{20,}', '[token removido]', limpo)
        limpo = re.sub(r'.*Confirmar pagamento com saldo.*', '', limpo)
        limpo = re.sub(r'\n{3,}', '\n\n', limpo)

        return {'pedido': pedido, 'valor': valor, 'codigo': codigo, 'texto_limpo': limpo.strip()}