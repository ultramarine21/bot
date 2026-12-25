import uuid

_polls = {}
EMOJIS = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]


def criar(pergunta: str, opcoes: list):
    pid = str(uuid.uuid4())[:8]
    _polls[pid] = {"pergunta": pergunta, "opcoes": opcoes,
                   "votos": {i: set() for i in range(len(opcoes))}}
    return pid, _polls[pid]


def obter(pid): return _polls.get(pid)


def votar(pid: str, idx: int, uid: int) -> bool:
    poll = _polls.get(pid)
    if not poll or idx < 0 or idx >= len(poll["opcoes"]): return False
    for v in poll["votos"].values(): v.discard(uid)
    poll["votos"][idx].add(uid)
    return True


def resultados(pid: str):
    poll = _polls.get(pid)
    if not poll: return None
    linhas = [f"{EMOJIS[i]} **{op}** — {len(poll['votos'][i])} voto(s)"
              for i, op in enumerate(poll["opcoes"])]
    return f"📊 **{poll['pergunta']}**\n" + "\n".join(linhas)