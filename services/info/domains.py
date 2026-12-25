"""Consulta disponibilidade e preços de domínios pela API do Porkbun."""
import re

import aiohttp

from config import PORKBUN_API_KEY, PORKBUN_SECRET_API_KEY

API = "https://api.porkbun.com/api/json/v3"
MAX_TLDS_PER_SEARCH = 250


def normalizar_nome(nome: str) -> str:
    nome = nome.strip().lower().rstrip(".")
    if "." in nome:
        raise ValueError("Informe apenas o nome, sem TLD (ex.: `minhamarca`).")
    if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", nome):
        raise ValueError("Use de 1 a 63 caracteres: letras, números ou hífen (sem hífen nas pontas).")
    return nome


async def listar_tlds() -> list[str]:
    """Obtém os TLDs servidos pelo catálogo público atual da API."""
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=20)) as session:
        async with session.get(f"{API}/domain/pricing") as response:
            payload = await response.json(content_type=None)
            if response.status != 200 or payload.get("status") != "SUCCESS":
                raise RuntimeError(payload.get("message", "Não foi possível obter o catálogo de TLDs."))
            pricing = payload.get("pricing", {})
            return sorted(tld.lower().lstrip(".") for tld in pricing if re.fullmatch(r"[a-z0-9-]+", tld.lower().lstrip(".")))


async def buscar(nome: str) -> dict:
    nome = normalizar_nome(nome)
    if not PORKBUN_API_KEY or not PORKBUN_SECRET_API_KEY:
        raise RuntimeError("Configure PORKBUN_API_KEY e PORKBUN_SECRET_API_KEY no arquivo .env (porkbun.com/account/api).")

    tlds = await listar_tlds()
    # Endpoint bulk aceita no máximo 25 domínios por chamada.
    resultados, erros = [], []
    timeout = aiohttp.ClientTimeout(total=45)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        for inicio in range(0, min(len(tlds), MAX_TLDS_PER_SEARCH), 25):
            dominios = [f"{nome}.{tld}" for tld in tlds[inicio:inicio + 25]]
            try:
                async with session.post(
                    f"{API}/domain/checkDomain",
                    json={"apikey": PORKBUN_API_KEY, "secretapikey": PORKBUN_SECRET_API_KEY, "domains": dominios},
                ) as response:
                    payload = await response.json(content_type=None)
                    if response.status != 200 or payload.get("status") != "SUCCESS":
                        erros.append(payload.get("message", f"HTTP {response.status}"))
                        continue
                    for dominio, info in payload.get("domains", {}).items():
                        if str(info.get("avail", "")).lower() == "yes":
                            resultados.append({
                                "dominio": dominio,
                                "registro": info.get("price"),
                                "renovacao": info.get("renewalPrice"),
                                "moeda": "USD",
                            })
                    erros.extend(payload.get("unresolved", []))
            except (aiohttp.ClientError, TimeoutError) as exc:
                erros.append(f"Falha de rede: {exc}")

    return {"nome": nome, "tlds_consultados": min(len(tlds), MAX_TLDS_PER_SEARCH),
            "tlds_catalogo": len(tlds), "resultados": resultados, "erros": erros}
