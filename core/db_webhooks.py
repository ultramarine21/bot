"""Persistência de endpoints de webhook de entrada."""
import secrets
import hashlib
from datetime import datetime

from .database import conectar

TABELAS = [
    """CREATE TABLE IF NOT EXISTS inbound_webhooks (
        id TEXT PRIMARY KEY,
        token_hash TEXT NOT NULL,
        criado_por TEXT NOT NULL,
        ativo INTEGER NOT NULL DEFAULT 1,
        criado_em TEXT NOT NULL
    )"""
]


def migrar():
    """Compatibilidade com a primeira versão, que armazenava um canal."""
    with conectar() as conn:
        cols = {row["name"] for row in conn.execute("PRAGMA table_info(inbound_webhooks)")}
        if "channel_id" in cols:
            conn.execute("ALTER TABLE inbound_webhooks RENAME TO inbound_webhooks_legacy")
            conn.execute(TABELAS[0])
            conn.execute(
                """INSERT INTO inbound_webhooks (id, token_hash, criado_por, ativo, criado_em)
                   SELECT id, token_hash, criado_por, ativo, criado_em FROM inbound_webhooks_legacy"""
            )
            conn.execute("DROP TABLE inbound_webhooks_legacy")


def criar(user_id: int) -> tuple[str, str]:
    identificador = secrets.token_urlsafe(9)
    token = secrets.token_urlsafe(32)
    with conectar() as conn:
        conn.execute(
            "INSERT INTO inbound_webhooks (id, token_hash, criado_por, criado_em) VALUES (?, ?, ?, ?)",
            (identificador, hashlib.sha256(token.encode()).hexdigest(), str(user_id), datetime.now().isoformat()),
        )
    return identificador, token


def listar():
    with conectar() as conn:
        return [dict(row) for row in conn.execute(
            "SELECT id, ativo, criado_em FROM inbound_webhooks ORDER BY criado_em DESC"
        ).fetchall()]


def buscar(identificador: str):
    with conectar() as conn:
        row = conn.execute("SELECT * FROM inbound_webhooks WHERE id = ? AND ativo = 1", (identificador,)).fetchone()
        return dict(row) if row else None


def token_valido(registro: dict, token: str) -> bool:
    import hashlib
    import hmac
    return hmac.compare_digest(registro["token_hash"], hashlib.sha256(token.encode()).hexdigest())


def revogar(identificador: str) -> bool:
    with conectar() as conn:
        cursor = conn.execute("UPDATE inbound_webhooks SET ativo = 0 WHERE id = ? AND ativo = 1", (identificador,))
        return cursor.rowcount > 0
