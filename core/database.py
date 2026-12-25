import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "bot_data.db"


def conectar():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def inicializar():
    with conectar() as conn:
        from .db_email import TABELAS as E
        from .db_cron import TABELAS as C
        from .db_notes import TABELAS as N
        from .db_anime import TABELAS as A
        from services.fun.motivacional_scheduler import TABELAS as M
        from .db_webhooks import TABELAS as W
        from .db_productivity import TABELAS as P
        for sql in E + C + N + A + M + W + P:
            conn.execute(sql)
        conn.commit()
    from . import db_webhooks
    db_webhooks.migrar()
    from . import db_notes
    db_notes.migrar()
