import aiohttp
import json
from datetime import datetime
from config import USER_ID
from core.db_cron import registrar_log
from core.embed_style import criar


def _mascarar(url):
    if "key=" in url:
        base, _, _ = url.partition("key=")
        return f"{base}key=[oculta]"
    return url


async def executar_job(bot, job):
    url_s = _mascarar(job["url"])
    try:
        async with aiohttp.ClientSession() as s:
            fn = s.post if job["metodo"] == "POST" else s.get
            async with fn(job["url"], timeout=30) as r:
                status, texto = r.status, await r.text()
        ok = 200 <= status < 300
        app_reason = None
        try:
            payload = json.loads(texto)
            if isinstance(payload, dict) and (payload.get("skipped") is True or
                    (payload.get("accepted") is False and payload.get("ran") is False)):
                ok = False
                app_reason = payload.get("reason") or "O serviço recebeu a chamada, mas não executou o job."
        except (ValueError, TypeError):
            payload = None
        log_text = (f"Ignorado pelo serviço: {app_reason}" if app_reason else texto[:200])
        registrar_log(job["nome"], status, ok, log_text[:200])

        if job["notificar"]:
            try:
                u = await bot.fetch_user(USER_ID)
                if u and ok:
                    embed = criar(
                    title="Cron executado",
                    description=f"**{job['nome']}** rodou com sucesso.",
                    cor="sucesso",
                    campos=[
                        {"nome": "HTTP", "valor": f"`{status}`", "inline": True},
                        {"nome": "Método", "valor": f"`{job['metodo']}`", "inline": True},
                        {"nome": "Quando", "valor": datetime.now().strftime("%d/%m %H:%M"), "inline": True},
                        {"nome": "URL", "valor": f"`{url_s}`", "inline": False},
                    ]
                    )
                elif u:
                    embed = criar(
                    title="Cron ignorado pelo serviço" if app_reason else "Cron com erro",
                    description=(f"**{job['nome']}** recebeu HTTP {status}, mas o serviço não executou o trabalho."
                                 if app_reason else f"**{job['nome']}** retornou status inesperado."),
                    cor="erro",
                    campos=[
                        {"nome": "HTTP", "valor": f"`{status}`", "inline": True},
                        {"nome": "Quando", "valor": datetime.now().strftime("%d/%m %H:%M"), "inline": True},
                        {"nome": "URL", "valor": f"`{url_s}`", "inline": False},
                        {"nome": "Motivo" if app_reason else "Resposta",
                         "valor": f"```{(app_reason or texto)[:300]}```", "inline": False},
                    ]
                    )
                if u:
                    await u.send(embed=embed)
            except Exception as notify_error:
                print(f"[{datetime.now()}] Job {job['nome']} terminou, mas a notificação falhou: {notify_error}")
        return {"ok": ok, "status": status, "message": app_reason or texto[:1000]}

    except Exception as e:
        print(f"[{datetime.now()}] Erro {job['nome']}: {e}")
        registrar_log(job["nome"], 0, False, str(e))

        if job["notificar"]:
            try:
                u = await bot.fetch_user(USER_ID)
                if u:
                    embed = criar(
                    title="Cron falhou",
                    description=f"**{job['nome']}** não conseguiu executar.",
                    cor="erro",
                    campos=[
                        {"nome": "Erro", "valor": f"```{str(e)[:300]}```", "inline": False},
                        {"nome": "URL", "valor": f"`{url_s}`", "inline": False},
                    ]
                    )
                    await u.send(embed=embed)
            except Exception as notify_error:
                print(f"[{datetime.now()}] Falha ao enviar notificação do cron: {notify_error}")
        return {"ok": False, "status": 0, "message": str(e)[:1000]}
