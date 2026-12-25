from datetime import datetime, timedelta
from .database import conectar

TABELAS = [
    """CREATE TABLE IF NOT EXISTS notas (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
        texto TEXT, criado_em TEXT
    )""",
    """CREATE TABLE IF NOT EXISTS lembretes (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER,
        texto TEXT, quando TEXT, enviado INTEGER DEFAULT 0, criado_em TEXT,
        intervalo_segundos INTEGER
    )"""
    ,"""CREATE TABLE IF NOT EXISTS concurso_monitorias (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        consulta TEXT NOT NULL,
        ativo INTEGER NOT NULL DEFAULT 1,
        ultima_busca TEXT,
        criado_em TEXT NOT NULL DEFAULT (datetime('now'))
    )""",
    """CREATE TABLE IF NOT EXISTS concurso_monitoria_links (
        monitoria_id INTEGER NOT NULL,
        link TEXT NOT NULL,
        PRIMARY KEY (monitoria_id, link),
        FOREIGN KEY (monitoria_id) REFERENCES concurso_monitorias(id) ON DELETE CASCADE
    )"""
]


def nota_salvar(uid, texto):
    with conectar() as conn:
        cur = conn.execute("INSERT INTO notas (user_id,texto,criado_em) VALUES (?,?,datetime('now'))", (uid, texto))
        conn.commit(); return cur.lastrowid


def nota_listar(uid, limite=20):
    with conectar() as conn:
        rows = conn.execute("SELECT id,texto,criado_em FROM notas WHERE user_id=? ORDER BY id DESC LIMIT ?",
                            (uid, limite)).fetchall()
        return [dict(r) for r in rows]


def nota_apagar(uid, nid):
    with conectar() as conn:
        cur = conn.execute("DELETE FROM notas WHERE id=? AND user_id=?", (nid, uid))
        conn.commit(); return cur.rowcount > 0


def migrar():
    with conectar() as conn:
        cols = {row["name"] for row in conn.execute("PRAGMA table_info(lembretes)")}
        if "intervalo_segundos" not in cols:
            conn.execute("ALTER TABLE lembretes ADD COLUMN intervalo_segundos INTEGER")


def lembrete_criar(uid, texto, quando, intervalo_segundos=None):
    with conectar() as conn:
        cur = conn.execute("INSERT INTO lembretes (user_id,texto,quando,criado_em,intervalo_segundos) VALUES (?,?,?,datetime('now'),?)",
                           (uid, texto, quando.isoformat(), intervalo_segundos))
        conn.commit(); return cur.lastrowid


def lembrete_listar(uid):
    with conectar() as conn:
        rows = conn.execute("SELECT id,texto,quando,intervalo_segundos FROM lembretes WHERE user_id=? AND enviado=0 ORDER BY quando",
                            (uid,)).fetchall()
        return [dict(r) for r in rows]


def lembrete_pendentes():
    with conectar() as conn:
        rows = conn.execute("SELECT id,user_id,texto FROM lembretes WHERE enviado=0 AND quando<=?",
                            (datetime.now().isoformat(),)).fetchall()
        return [dict(r) for r in rows]


def lembrete_marcar_enviado(lid):
    with conectar() as conn:
        row = conn.execute("SELECT quando,intervalo_segundos FROM lembretes WHERE id=? AND enviado=0", (lid,)).fetchone()
        if not row:
            return
        intervalo = row["intervalo_segundos"]
        if intervalo:
            proximo = datetime.fromisoformat(row["quando"]) + timedelta(seconds=intervalo)
            agora = datetime.now()
            while proximo <= agora:
                proximo += timedelta(seconds=intervalo)
            conn.execute("UPDATE lembretes SET quando=? WHERE id=?", (proximo.isoformat(), lid))
        else:
            conn.execute("UPDATE lembretes SET enviado=1 WHERE id=?", (lid,))
        conn.commit()


def lembrete_apagar(uid, lid):
    with conectar() as conn:
        cur = conn.execute("DELETE FROM lembretes WHERE id=? AND user_id=?", (lid, uid))
        conn.commit(); return cur.rowcount > 0


def concurso_monitoria_criar(uid, consulta):
    with conectar() as conn:
        cur = conn.execute(
            "INSERT INTO concurso_monitorias (user_id, consulta) VALUES (?, ?)", (uid, consulta)
        )
        conn.commit()
        return cur.lastrowid


def concurso_monitoria_listar(uid):
    with conectar() as conn:
        rows = conn.execute(
            "SELECT id, consulta, ativo, ultima_busca FROM concurso_monitorias WHERE user_id=? ORDER BY id DESC",
            (uid,),
        ).fetchall()
        return [dict(row) for row in rows]


def concurso_monitoria_apagar(uid, mid):
    with conectar() as conn:
        conn.execute("DELETE FROM concurso_monitoria_links WHERE monitoria_id=?", (mid,))
        cur = conn.execute("DELETE FROM concurso_monitorias WHERE id=? AND user_id=?", (mid, uid))
        conn.commit()
        return cur.rowcount > 0


def concurso_monitorias_ativas():
    with conectar() as conn:
        return [dict(row) for row in conn.execute(
            "SELECT id, user_id, consulta FROM concurso_monitorias WHERE ativo=1 ORDER BY id"
        ).fetchall()]


def concurso_monitoria_novos(mid, resultados):
    """Retorna resultados inéditos sem persistir; a persistência ocorre após o envio."""
    novos = []
    with conectar() as conn:
        for item in resultados:
            link = item.get("link")
            if not link:
                continue
            visto = conn.execute(
                "SELECT 1 FROM concurso_monitoria_links WHERE monitoria_id=? AND link=?", (mid, link)
            ).fetchone()
            if not visto:
                novos.append(item)
    return novos


def concurso_monitoria_marcar(mid, resultados):
    """Marca links após DM bem-sucedida e registra a data da busca."""
    with conectar() as conn:
        for item in resultados:
            if item.get("link"):
                conn.execute(
                    "INSERT OR IGNORE INTO concurso_monitoria_links (monitoria_id, link) VALUES (?, ?)",
                    (mid, item["link"]),
                )
        conn.execute("UPDATE concurso_monitorias SET ultima_busca=? WHERE id=?",
                     (datetime.now().date().isoformat(), mid))
        conn.commit()
