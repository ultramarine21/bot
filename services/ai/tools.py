from .client import perguntar


async def resumir(texto: str) -> str:
    return await perguntar(f"Resuma em 2-3 linhas em português:\n\n{texto}",
                           sistema="Você resume textos de forma clara e objetiva.")


async def traduzir(texto: str, idioma: str = "inglês") -> str:
    return await perguntar(f"Traduza para {idioma}:\n\n{texto}",
                           sistema="Você é um tradutor profissional.")


async def explicar(termo: str) -> str:
    return await perguntar(f"Explique de forma simples para um iniciante: {termo}",
                           sistema="Você explica conceitos complexos de forma simples.")