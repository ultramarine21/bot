from core.db_email import registrar


class FinanceTracker:
    @staticmethod
    def registrar(dados: dict, tipo: str):
        valor = 0.0
        if dados.get('valor'):
            try:
                valor = float(dados['valor'].replace('R$', '').replace(',', '.').strip())
            except (ValueError, AttributeError):
                valor = 0.0
        registrar({"assunto": dados.get('assunto'), "remetente": dados.get('remetente'),
                   "data": dados.get('data'), "tipo": tipo, "pedido": dados.get('pedido'),
                   "valor": valor, "codigo": dados.get('codigo')})