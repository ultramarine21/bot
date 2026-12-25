from core.database import conectar


def ja_notificado(link: str) -> bool:
    with conectar() as conn:
        row = conn.execute("SELECT 1 FROM concursos WHERE link = ?", (link,)).fetchone()
        return row is not None


def salvar_concurso(c: dict):
    with conectar() as conn:
        conn.execute("""INSERT OR IGNORE INTO concursos
            (titulo, orgao, vagas, salario, escolaridade, uf, link, data_publicacao)
            VALUES (?,?,?,?,?,?,?,?)""",
            (c.get("titulo"), c.get("orgao"), c.get("vagas"), c.get("salario"),
             c.get("escolaridade"), c.get("uf"), c.get("link"), c.get("data_publicacao")))
        conn.commit()