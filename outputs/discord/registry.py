from .commands_email import cmd_email, cmd_ping
from .commands_notes import cmd_nota, cmd_lembrete
from .commands_polls import cmd_enquete
from .commands_cron import cmd_cron
from .commands_ai import cmd_ia
from .commands_fun import cmd_fun
from .commands_info import cmd_info
from .commands_anime import cmd_anime
from .commands_domains import cmd_dominios
from .commands_webhook import cmd_webhook
from .commands_concurso_monitor import cmd_monitorar_concurso
from .commands_dictionary import cmd_dicionario
from .commands_productivity import cmd_snippet, cmd_dev, cmd_health, cmd_technews, cmd_standup, cmd_desafio
from .commands_help import cmd_ajuda, cmd_preferencias, cmd_motivacional
from .commands_clear import cmd_limpar, cmd_limpar_dm
from .commands_diagnostics import cmd_diagnostico

COMANDOS = [
    cmd_email,      # /email → check, ultimo, debug, financas, ultimos
    cmd_ping,       # /ping
    cmd_ia,         # /ia → perguntar, resumir, traduzir, explicar
    cmd_fun,        # /fun → meme, anime, piada, curiosidade, dado, moeda, escolher
    cmd_info,       # /info → clima, noticia, concursos
    cmd_anime,      # /anime → agora, horarios, status
    cmd_nota,       # /nota → criar, listar, apagar
    cmd_lembrete,   # /lembrete → criar, listar, apagar
    cmd_cron,       # /cron → listar, ativar, desativar, timer, info, executar
    cmd_enquete,    # /enquete → criar, resultado
    cmd_dominios,   # /dominios → procurar disponibilidade e preço
    cmd_webhook,    # /webhook → criar, listar, testar e remover entrada
    cmd_monitorar_concurso, # /monitorar_concurso → alertas diários de novidades
    cmd_dicionario, # /dicionario → definições em português
    cmd_snippet,
    cmd_dev,
    cmd_health,
    cmd_technews,
    cmd_standup,
    cmd_desafio,
    cmd_ajuda,
    cmd_preferencias,
    cmd_motivacional,
    cmd_limpar,
    cmd_limpar_dm,
    cmd_diagnostico,
]
