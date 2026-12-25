def aplicar_filtros(concursos: list, filtros: dict) -> list:
    res = []
    for c in concursos:
        titulo = c.get("titulo", "").lower()
        if filtros.get("palavra_chave") and filtros["palavra_chave"].lower() not in titulo:
            continue
        if filtros.get("uf") and filtros["uf"].lower() not in titulo:
            continue
        res.append(c)
    return res


def remover_duplicatas(concursos: list) -> list:
    vistos, unicos = set(), []
    for c in concursos:
        if c["link"] not in vistos:
            vistos.add(c["link"])
            unicos.append(c)
    return unicos