"""Verificações locais seguras, sem executar jobs externos nem enviar mensagens."""
from core.database import conectar, inicializar
from core import db_webhooks
from config import USER_ID, CRON_JOBS, WEBHOOK_PUBLIC_URL, PORKBUN_API_KEY, PORKBUN_SECRET_API_KEY
from services.ai.client import GROQ_API_KEY, GEMINI_API_KEY


def executar(bot, comandos):
    checks = []

    try:
        inicializar()
        with conectar() as conn:
            result = conn.execute("PRAGMA quick_check").fetchone()[0]
            conn.execute("CREATE TEMP TABLE IF NOT EXISTS _bot_selftest (value INTEGER)")
            conn.execute("INSERT INTO _bot_selftest VALUES (1)")
            rw = conn.execute("SELECT value FROM _bot_selftest").fetchone()[0] == 1
            conn.execute("DROP TABLE _bot_selftest")
        checks.append(("Banco SQLite", result == "ok" and rw,
                       "integridade e leitura/escrita OK" if result == "ok" and rw else str(result)))
    except Exception as exc:
        checks.append(("Banco SQLite", False, f"{type(exc).__name__}: {str(exc)[:120]}"))

    webhook_id = None
    try:
        if USER_ID <= 0:
            raise RuntimeError("DISCORD_USER_ID não configurado")
        webhook_id, token = db_webhooks.criar(USER_ID)
        registro = db_webhooks.buscar(webhook_id)
        ok = bool(registro and db_webhooks.token_valido(registro, token))
        checks.append(("Armazenamento de webhook", ok,
                       "criação, busca e validação local OK" if ok else "falha ao validar token local"))
    except Exception as exc:
        checks.append(("Armazenamento de webhook", False, f"{type(exc).__name__}: {str(exc)[:120]}"))
    finally:
        if webhook_id:
            try:
                with conectar() as conn:
                    conn.execute("DELETE FROM inbound_webhooks WHERE id=?", (webhook_id,))
            except Exception:
                pass

    nomes_esperados = {command.name for command in comandos}
    try:
        nomes_sincronizados = {command.name for command in bot.tree.get_commands()}
        ausentes = sorted(nomes_esperados - nomes_sincronizados)
        checks.append(("Comandos carregados", not ausentes,
                       f"{len(nomes_sincronizados)} encontrados" + (f"; ausentes: {', '.join(ausentes)}" if ausentes else "")))
    except Exception as exc:
        checks.append(("Comandos carregados", False, f"{type(exc).__name__}: {str(exc)[:120]}"))

    checks.append(("Conexão Discord", bool(bot.is_ready()),
                   f"online como {bot.user}" if bot.is_ready() and bot.user else "cliente ainda não está pronto"))

    cron = getattr(bot, "cron_scheduler", None)
    checks.append(("Loop de cron", bool(cron and cron._rodando and cron._task and not cron._task.done()),
                   f"{len(getattr(cron, 'url_map', {}))} job(s) configurado(s)" if cron else "scheduler não iniciado"))

    runner = getattr(bot, "webhook_runner", None)
    checks.append(("Servidor de webhooks", bool(runner),
                   "servidor iniciado" if runner else "servidor não iniciado"))
    checks.append(("URL pública de webhook", bool(WEBHOOK_PUBLIC_URL),
                   "HTTPS configurada" if WEBHOOK_PUBLIC_URL.startswith("https://") else
                   "não configurada; link externo não será alcançável" if not WEBHOOK_PUBLIC_URL else "URL precisa começar com https://"))

    checks.append(("Destino de alertas", USER_ID > 0, "DISCORD_USER_ID configurado" if USER_ID > 0 else "DISCORD_USER_ID ausente"))
    checks.append(("IA", bool(GROQ_API_KEY or GEMINI_API_KEY),
                   "ao menos uma chave configurada" if GROQ_API_KEY or GEMINI_API_KEY else "sem chave Groq/Gemini"))
    checks.append(("Busca de domínios", bool(PORKBUN_API_KEY and PORKBUN_SECRET_API_KEY),
                   "chaves Porkbun configuradas" if PORKBUN_API_KEY and PORKBUN_SECRET_API_KEY else "chaves Porkbun ausentes (comando indisponível)"))
    checks.append(("Cron jobs cadastrados", bool(CRON_JOBS), f"{len(CRON_JOBS)} definido(s) em config.json"))
    return checks
