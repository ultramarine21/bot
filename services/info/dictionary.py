"""Consulta definições em português no Dicionário Aberto."""
import aiohttp
import xml.etree.ElementTree as ET

API = "https://api.dicionario-aberto.net/word/{}"


async def buscar(palavra: str) -> dict | None:
    palavra = palavra.strip()
    if not palavra or len(palavra) > 100:
        return None
    timeout = aiohttp.ClientTimeout(total=12)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(API.format(aiohttp.helpers.quote(palavra, safe=""))) as response:
            if response.status != 200:
                raise RuntimeError(f"Dicionário Aberto respondeu HTTP {response.status}")
            payload = await response.json(content_type=None)

    if not isinstance(payload, list) or not payload:
        return None
    entry = next((item for item in payload if not item.get("deleted") and item.get("xml")), None)
    if not entry:
        return None

    root = ET.fromstring(entry["xml"])
    definitions = []
    for sense in root.findall(".//sense"):
        gram = " ".join((node.text or "").strip() for node in sense.findall("gramGrp") if node.text)
        definition = " ".join(" ".join((node.itertext())) for node in sense.findall("def")).strip()
        if definition:
            definitions.append(f"**{gram}** {definition}".strip())
    if not definitions:
        return None
    return {"palavra": entry.get("word", palavra), "texto": "\n".join(f"• {d}" for d in definitions)[:3000],
            "url": f"https://dicionario-aberto.net/word/{entry.get('normalized', palavra)}"}
