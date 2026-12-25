"""Validação e checagem segura de endpoints públicos HTTPS."""
import asyncio
import ipaddress
import socket
from urllib.parse import urlparse

import aiohttp


async def validar_url(url: str):
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Use uma URL HTTPS pública, sem usuário/senha embutidos.")
    host = parsed.hostname.lower().rstrip(".")
    if host in {"localhost", "localhost.localdomain"} or host.endswith((".local", ".internal", ".localhost")):
        raise ValueError("Endereços locais/privados não são permitidos.")
    try:
        infos = await asyncio.get_running_loop().getaddrinfo(host, parsed.port or 443, type=socket.SOCK_STREAM)
    except OSError:
        raise ValueError("Não consegui resolver o host dessa URL.")
    addresses = {info[4][0] for info in infos}
    if not addresses or any(not ipaddress.ip_address(addr).is_global for addr in addresses):
        raise ValueError("O host deve resolver somente para IPs públicos.")
    return parsed


async def checar(url: str):
    await validar_url(url)
    timeout = aiohttp.ClientTimeout(total=12, connect=5)
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url, allow_redirects=False) as response:
                return response.status, 200 <= response.status < 400
    except (aiohttp.ClientError, asyncio.TimeoutError):
        return None, False
