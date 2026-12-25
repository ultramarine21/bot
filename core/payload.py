class NotificacaoPayload:
    def __init__(self, titulo, descricao, campos, rodape, cor="verde"):
        self.titulo = titulo
        self.descricao = descricao
        self.campos = campos
        self.rodape = rodape
        self.cor = cor