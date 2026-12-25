import json
from datetime import datetime
from .database import conectar

TABELAS = [
    """CREATE TABLE IF NOT EXISTS cron_jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT UNIQUE,
        ativo INTEGER DEFAULT 1, intervalo_minutos INTEGER,
        horarios_fixos TEXT, ultima_exec TEXT, ultimo_horario TEXT
    )""",
    """CREATE TABLE IF NOT EXISTS cron_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT, job_nome TEXT,
        status_code INTEGER, sucesso INTEGER, mensagem TEXT, executado_em TEXT
    )""",
    """CREATE TABLE IF NOT EXISTS cron_jobs_removidos (
        nome TEXT PRIMARY KEY, removido_em TEXT NOT NULL
    )"""
]


def get(nome):
    with conectar() as conn:
        row = conn.execute("SELECT * FROM cron_jobs WHERE nome = ?", (nome,)).fetchone()
        return dict(row) if row else None


def listar():
    with conectar() as conn:
        rows = conn.execute("SELECT * FROM cron_jobs ORDER BY nome").fetchall()
        return [dict(r) for r in rows]


def criar(nome, intervalo=None, horarios=None):
    hj = json.dumps(horarios) if horarios else None
    with conectar() as conn:
        conn.execute("""INSERT OR IGNORE INTO cron_jobs
            (nome, ativo, intervalo_minutos, horarios_fixos) VALUES (?,1,?,?)""",
            (nome, intervalo, hj))
        conn.commit()


def atualizar(nome, **campos):
    if not campos: return
    sets = ", ".join(f"{k} = ?" for k in campos)
    vals = [json.dumps(v) if isinstance(v, list) else v for v in campos.values()]
    with conectar() as conn:
        conn.execute(f"UPDATE cron_jobs SET {sets} WHERE nome = ?", (*vals, nome))
        conn.commit()


def registrar_log(nome, status, ok, msg):
    with conectar() as conn:
        conn.execute("""INSERT INTO cron_logs (job_nome, status_code, sucesso,
            mensagem, executado_em) VALUES (?,?,?,?,?)""",
            (nome, status, 1 if ok else 0, msg, datetime.now().isoformat()))
        conn.commit()


def foi_removido(nome):
    with conectar() as conn:
        return conn.execute("SELECT 1 FROM cron_jobs_removidos WHERE nome=?", (nome,)).fetchone() is not None


def remover(nome):
    """Remove job e logs; tombstone impede que config.json o recrie no restart."""
    with conectar() as conn:
        existe = conn.execute("SELECT 1 FROM cron_jobs WHERE nome=?", (nome,)).fetchone()
        if not existe:
            return False
        conn.execute("INSERT OR REPLACE INTO cron_jobs_removidos (nome,removido_em) VALUES (?,?)",
                     (nome, datetime.now().isoformat()))
        conn.execute("DELETE FROM cron_logs WHERE job_nome=?", (nome,))
        conn.execute("DELETE FROM cron_jobs WHERE nome=?", (nome,))
        return True


def ultimos_logs(nome, limite=10):
    with conectar() as conn:
        rows = conn.execute(
            "SELECT status_code,sucesso,mensagem,executado_em FROM cron_logs WHERE job_nome=? ORDER BY id DESC LIMIT ?",
            (nome, limite),
        ).fetchall()
        return [dict(r) for r in rows]
