from core.db_notes import (lembrete_criar, lembrete_listar,
                            lembrete_pendentes, lembrete_marcar_enviado,
                            lembrete_apagar)


class ReminderStorage:
    @staticmethod
    def criar(uid, texto, quando): return lembrete_criar(uid, texto, quando)

    @staticmethod
    def listar(uid): return lembrete_listar(uid)

    @staticmethod
    def pendentes(): return lembrete_pendentes()

    @staticmethod
    def marcar_enviado(lid): lembrete_marcar_enviado(lid)

    @staticmethod
    def apagar(uid, lid): return lembrete_apagar(uid, lid)