"""Dados de produtividade: snippets, health checks e stand-ups."""
import json
from datetime import datetime, timedelta

from .database import conectar

HEALTH_MAX_POR_USUARIO = 10


class LimiteHealthAtingido(ValueError):
    pass

TABELAS = [
    """CREATE TABLE IF NOT EXISTS snippets (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        nome TEXT NOT NULL, codigo TEXT NOT NULL, tags TEXT NOT NULL DEFAULT '[]',
        criado_em TEXT NOT NULL DEFAULT (datetime('now')),
        UNIQUE(user_id, nome)
    )""",
    """CREATE TABLE IF NOT EXISTS health_checks (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        nome TEXT NOT NULL, url TEXT NOT NULL, ativo INTEGER NOT NULL DEFAULT 1,
        ultimo_status INTEGER, ultimo_ok INTEGER, ultimo_check TEXT,
        UNIQUE(user_id, nome)
    )""",
    """CREATE TABLE IF NOT EXISTS standups (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
        texto TEXT NOT NULL, criado_em TEXT NOT NULL DEFAULT (datetime('now'))
    )""",
    """CREATE TABLE IF NOT EXISTS daily_task_runs (
        task TEXT NOT NULL, run_date TEXT NOT NULL, PRIMARY KEY(task, run_date)
    )""",
    """CREATE TABLE IF NOT EXISTS user_preferences (
        user_id INTEGER NOT NULL, preference TEXT NOT NULL, enabled INTEGER NOT NULL DEFAULT 1,
        PRIMARY KEY(user_id, preference)
    )""",
]


def snippet_salvar(uid, nome, codigo, tags):
    with conectar() as conn:
        cur = conn.execute(
            "INSERT INTO snippets (user_id,nome,codigo,tags) VALUES (?,?,?,?) "
            "ON CONFLICT(user_id,nome) DO UPDATE SET codigo=excluded.codigo,tags=excluded.tags",
            (uid, nome, codigo, json.dumps(tags, ensure_ascii=False)),
        )
        conn.commit()
        row = conn.execute("SELECT id FROM snippets WHERE user_id=? AND nome=?", (uid, nome)).fetchone()
        return row["id"]


def snippet_listar(uid, busca=""):
    termo = f"%{busca.casefold()}%"
    with conectar() as conn:
        rows = conn.execute(
            "SELECT * FROM snippets WHERE user_id=? AND (lower(nome) LIKE ? OR lower(tags) LIKE ?) ORDER BY nome LIMIT 50",
            (uid, termo, termo),
        ).fetchall()
        return [{**dict(r), "tags": json.loads(r["tags"])} for r in rows]


def snippet_apagar(uid, sid):
    with conectar() as conn:
        cur = conn.execute("DELETE FROM snippets WHERE id=? AND user_id=?", (sid, uid))
        conn.commit()
        return cur.rowcount > 0


def health_criar(uid, nome, url):
    with conectar() as conn:
        total = conn.execute(
            "SELECT COUNT(*) FROM health_checks WHERE user_id=? AND ativo=1", (uid,)
        ).fetchone()[0]
        if total >= HEALTH_MAX_POR_USUARIO:
            raise LimiteHealthAtingido(
                f"Limite de {HEALTH_MAX_POR_USUARIO} serviços monitorados por usuário atingido."
            )
        cur = conn.execute("INSERT INTO health_checks (user_id,nome,url) VALUES (?,?,?)", (uid, nome, url))
        conn.commit()
        return cur.lastrowid


def health_listar(uid=None):
    with conectar() as conn:
        if uid is None:
            rows = conn.execute("SELECT * FROM health_checks WHERE ativo=1 ORDER BY id").fetchall()
        else:
            rows = conn.execute("SELECT * FROM health_checks WHERE user_id=? ORDER BY id", (uid,)).fetchall()
        return [dict(r) for r in rows]


def health_apagar(uid, hid):
    with conectar() as conn:
        cur = conn.execute("DELETE FROM health_checks WHERE id=? AND user_id=?", (hid, uid))
        conn.commit()
        return cur.rowcount > 0


def health_status(hid, status, ok):
    with conectar() as conn:
        conn.execute("UPDATE health_checks SET ultimo_status=?,ultimo_ok=?,ultimo_check=? WHERE id=?",
                     (status, int(ok), datetime.now().isoformat(), hid))
        conn.commit()


def standup_salvar(uid, texto):
    with conectar() as conn:
        cur = conn.execute("INSERT INTO standups (user_id,texto) VALUES (?,?)", (uid, texto))
        conn.commit()
        return cur.lastrowid


def standup_listar(uid, dias=7):
    desde = (datetime.now() - timedelta(days=dias)).isoformat()
    with conectar() as conn:
        return [dict(r) for r in conn.execute(
            "SELECT id,texto,criado_em FROM standups WHERE user_id=? AND criado_em>=? ORDER BY criado_em DESC LIMIT 30",
            (uid, desde),
        ).fetchall()]


def daily_task_ja_rodou(task, run_date):
    with conectar() as conn:
        return conn.execute("SELECT 1 FROM daily_task_runs WHERE task=? AND run_date=?", (task, run_date)).fetchone() is not None


def daily_task_marcar(task, run_date):
    with conectar() as conn:
        conn.execute("INSERT OR IGNORE INTO daily_task_runs (task,run_date) VALUES (?,?)", (task, run_date))
        conn.commit()


def preference_habilitada(uid, preference):
    with conectar() as conn:
        row = conn.execute("SELECT enabled FROM user_preferences WHERE user_id=? AND preference=?",
                           (uid, preference)).fetchone()
        return bool(row["enabled"]) if row else True


def preference_definir(uid, preference, enabled):
    with conectar() as conn:
        conn.execute(
            "INSERT INTO user_preferences (user_id,preference,enabled) VALUES (?,?,?) "
            "ON CONFLICT(user_id,preference) DO UPDATE SET enabled=excluded.enabled",
            (uid, preference, int(enabled)),
        )
        conn.commit()
