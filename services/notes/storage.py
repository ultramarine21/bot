from core.db_notes import nota_salvar, nota_listar, nota_apagar


class NotaStorage:
    @staticmethod
    def salvar(uid, texto): return nota_salvar(uid, texto)

    @staticmethod
    def listar(uid, limite=20): return nota_listar(uid, limite)

    @staticmethod
    def apagar(uid, nid): return nota_apagar(uid, nid)