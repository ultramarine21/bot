from datetime import datetime
from .database import conectar

TABELAS = [
    """CREATE TABLE IF NOT EXISTS emails (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        assunto TEXT, remetente TEXT, data_recebimento TEXT,
        tipo TEXT, pedido TEXT, valor REAL, codigo TEXT, processado_em TEXT
    )"""
]


def registrar(dados: dict):
    with conectar() as conn:
        conn.execute("""INSERT INTO emails (assunto, remetente, data_recebimento,
            tipo, pedido, valor, codigo, processado_em) VALUES (?,?,?,?,?,?,?,?)""",
            (dados.get('assunto'), dados.get('remetente'), dados.get('data'),
             dados.get('tipo'), dados.get('pedido'), dados.get('valor', 0.0),
             dados.get('codigo'), datetime.now().isoformat()))
        conn.commit()


def estatisticas():
    with conectar() as conn:
        total = conn.execute("SELECT COUNT(*) FROM emails").fetchone()[0]
        vendas = conn.execute("SELECT COUNT(*) FROM emails WHERE tipo='venda'").fetchone()[0]
        soma = conn.execute("SELECT COALESCE(SUM(valor),0) FROM emails WHERE tipo='venda'").fetchone()[0]
        hoje = datetime.now().strftime("%Y-%m-%d")
        hj = conn.execute("SELECT COUNT(*) FROM emails WHERE processado_em LIKE ?",
                          (f"{hoje}%",)).fetchone()[0]
        return {"total_emails": total, "total_vendas": vendas, "total_valor": soma, "hoje": hj}


def ultimos(limite=20):
    with conectar() as conn:
        rows = conn.execute("SELECT * FROM emails ORDER BY id DESC LIMIT ?", (limite,)).fetchall()
        return [dict(r) for r in rows]