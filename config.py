import json, os, sys
from dotenv import load_dotenv

load_dotenv()

try:
    with open('config.json', 'r', encoding='utf-8') as f:
        C = json.load(f)
except FileNotFoundError:
    print("❌ config.json não encontrado!")
    sys.exit(1)

# Discord
TOKEN = os.getenv("DISCORD_TOKEN")
USER_ID = int(os.getenv("DISCORD_USER_ID", 0))

# E-mail
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
IMAP_SERVER = C['imap_server']
INTERVALO_MINUTOS = C['check_interval_minutes']

# 🔥 NOVO: lista de filtros
FILTROS = C.get("filtros", [])

# Compatibilidade com o código antigo (usa o primeiro filtro)
FILTER_DOMAIN = FILTROS[0]["dominio"] if FILTROS else "dfg.com.br"
PALAVRAS_CHAVE = FILTROS[0]["palavras_chave"] if FILTROS else ["venda"]

# IA
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
IA_PADRAO = os.getenv("IA_PADRAO", "groq").lower()

# Busca de domínios (Porkbun API)
PORKBUN_API_KEY = os.getenv("PORKBUN_API_KEY", "")
PORKBUN_SECRET_API_KEY = os.getenv("PORKBUN_SECRET_API_KEY", "")

# Webhooks de entrada (publicar a porta por proxy/túnel HTTPS em produção)
WEBHOOK_HOST = os.getenv("WEBHOOK_HOST", "0.0.0.0")
WEBHOOK_PORT = int(os.getenv("WEBHOOK_PORT", "8080"))
WEBHOOK_PUBLIC_URL = os.getenv("WEBHOOK_PUBLIC_URL", "").rstrip("/")




# Anime aleatório
ANIME_CONFIG = C.get("anime_aleatorio", {
    "ativo": False,
    "vezes_por_dia": 3,
    "horario_inicio": 8,
    "horario_fim": 23,
})

# Mensagens motivacionais automáticas
MOTIVACIONAL_CONFIG = C.get("mensagens_motivacionais", {
    "ativo": False,
    "vezes_por_dia": 1,
    "horario_inicio": 8,
    "horario_fim": 23,
})



# Cron
CRON_JOBS = []
for job in C.get('cron_jobs', []):
    url = job['url_template'].replace('{ECOTORRENT_KEY}', os.getenv('ECOTORRENT_KEY', ''))
    CRON_JOBS.append({
        "nome": job["nome"], "url": url,
        "intervalo_minutos": job.get("intervalo_minutos", 60),
        "metodo": job.get("metodo", "GET").upper(),
        "notificar": job.get("notificar", False),
        "horarios_fixos": job.get("horarios_fixos"),
    })

# Validação
_obrig = {"DISCORD_TOKEN": TOKEN, "EMAIL_USER": EMAIL_USER, "EMAIL_PASS": EMAIL_PASS}
_falt = [k for k, v in _obrig.items() if not v]
if _falt:
    print(f"❌ Faltando no .env: {', '.join(_falt)}")
    sys.exit(1)



