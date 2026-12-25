"""Servidor HTTP para receber avisos externos e encaminhá-los ao Discord."""
import asyncio
import hashlib
import hmac
import json
import logging
import re
import time
from collections import defaultdict, deque

from aiohttp import web

from config import WEBHOOK_HOST, WEBHOOK_PORT
from core import db_webhooks

log = logging.getLogger(__name__)
_tentativas = defaultdict(deque)


def criar_app(bot):
    app = web.Application(client_max_size=16 * 1024)

    async def receber(request: web.Request):
        identificador = request.match_info["webhook_id"]
        if not re.fullmatch(r"[A-Za-z0-9_-]{8,32}", identificador):
            raise web.HTTPNotFound()
        ip = request.remote or "unknown"
        agora = time.monotonic()
        fila = _tentativas[ip]
        while fila and agora - fila[0] > 60:
            fila.popleft()
        if len(fila) >= 30:
            raise web.HTTPTooManyRequests(text="Limite de solicitações excedido.")
        fila.append(agora)

        if request.content_type != "application/json":
            raise web.HTTPUnsupportedMediaType(text="Envie Content-Type: application/json.")
        raw_body = await request.read()
        try:
            payload = json.loads(raw_body)
        except Exception:
            raise web.HTTPBadRequest(text="JSON inválido.")
        if not isinstance(payload, dict):
            raise web.HTTPBadRequest(text="O corpo deve ser um objeto JSON.")

        registro = db_webhooks.buscar(identificador)
        token = request.headers.get("X-Webhook-Token", "")
        assinatura = request.headers.get("X-Hub-Signature-256", "")
        token_ok = bool(registro and token and db_webhooks.token_valido(registro, token))
        # GitHub usa HMAC-SHA256. O segredo exibido no setup é o hash persistido do token.
        assinatura_esperada = ("sha256=" + hmac.new(registro["token_hash"].encode(), raw_body, hashlib.sha256).hexdigest()) if registro else ""
        assinatura_ok = bool(registro and assinatura and hmac.compare_digest(assinatura, assinatura_esperada))
        if not registro or not (token_ok or assinatura_ok):
            raise web.HTTPUnauthorized(text="Webhook ou token inválido.")

        from config import USER_ID
        if not USER_ID:
            raise web.HTTPServiceUnavailable(text="DISCORD_USER_ID não está configurado.")
        try:
            usuario = bot.get_user(USER_ID) or await bot.fetch_user(USER_ID)
        except Exception:
            raise web.HTTPServiceUnavailable(text="Não foi possível localizar o destinatário das mensagens.")

        titulo = payload.get("title", "Aviso externo")
        descricao = payload.get("message", payload.get("description", ""))
        evento = request.headers.get("X-GitHub-Event", "")
        if evento == "workflow_run":
            run = payload.get("workflow_run", {})
            repo = payload.get("repository", {}).get("full_name", "GitHub")
            titulo = f"GitHub Actions: {run.get('name', 'workflow')} — {run.get('conclusion') or run.get('status', 'atualizado')}"
            descricao = f"Repositório: **{repo}**\nBranch: `{run.get('head_branch', '?')}`\nEvento: `{payload.get('action', '?')}`\n[Ver execução]({run.get('html_url', 'https://github.com')})"
        elif evento == "deployment_status":
            status = payload.get("deployment_status", {})
            repo = payload.get("repository", {}).get("full_name", "GitHub")
            titulo = f"Deploy {status.get('state', 'atualizado')}: {repo}"
            descricao = f"Ambiente: `{status.get('environment', '?')}`\n[Ver deploy]({status.get('target_url') or status.get('environment_url') or 'https://github.com'})"
        elif evento == "pull_request":
            pr = payload.get("pull_request", {})
            repo = payload.get("repository", {}).get("full_name", "GitHub")
            titulo = f"Pull request: {payload.get('action', 'atualizado')} — {repo}"
            descricao = f"**{pr.get('title', 'Pull request')}**\nAutor: {pr.get('user', {}).get('login', '?')}\n[Ver PR]({pr.get('html_url', 'https://github.com')})"
        if not isinstance(titulo, str) or not isinstance(descricao, str):
            raise web.HTTPBadRequest(text="title e message devem ser texto.")
        embed = __import__("discord").Embed(
            title=titulo[:256], description=descricao[:4000] or "(sem mensagem)",
            color=__import__("discord").Color.blurple(),
        )
        origem = payload.get("source")
        if isinstance(origem, str) and origem:
            embed.set_footer(text=origem[:200])
        try:
            await usuario.send(embed=embed, allowed_mentions=__import__("discord").AllowedMentions.none())
        except Exception:
            log.exception("Falha ao encaminhar webhook %s", identificador)
            raise web.HTTPServiceUnavailable(text="Não foi possível enviar ao Discord.")
        return web.json_response({"ok": True})

    app.router.add_post("/webhooks/{webhook_id}", receber)
    return app


async def iniciar(bot):
    runner = web.AppRunner(criar_app(bot), access_log=None)
    await runner.setup()
    site = web.TCPSite(runner, WEBHOOK_HOST, WEBHOOK_PORT)
    await site.start()
    log.info("Webhook HTTP ouvindo em %s:%s", WEBHOOK_HOST, WEBHOOK_PORT)
    return runner
