# Bot Avisos — Discord

Bot pessoal para Discord com notificações por DM, lembretes, monitoramento de serviços, integração com e-mail, cron jobs e recursos de produtividade.

## Recursos

- **E-mail:** consulta uma caixa IMAP, filtra mensagens e encaminha avisos por DM.
- **Lembretes e notas:** lembretes únicos ou recorrentes, com atraso ou data/hora, e notas pessoais.
- **Monitoramento:** `/health` acompanha endpoints HTTPS públicos a cada 5 minutos e avisa quando o estado muda. Limite de 10 monitores por usuário.
- **Cron:** configura intervalos ou horários fixos, permite executar, consultar logs, ativar/desativar e remover jobs.
- **Webhooks:** endpoint de entrada para integrações externas e eventos GitHub.
- **Produtividade:** snippets, stand-up, notícias tech, desafios e diagnósticos.
- **Mensagens motivacionais:** frases sem repetição até percorrer o catálogo, com envio automático controlável pelo comando `/motivacional` e GIF de anime quando disponível.
- **Pesquisa e diversão:** notícias, clima, concursos, dicionário e conteúdo de anime.

Os horários automáticos usam o fuso horário local do servidor.

## Requisitos

- Python 3.10 ou superior (testado com Python 3.12).
- Um aplicativo/bot criado no [Discord Developer Portal](https://discord.com/developers/applications).
- Credenciais IMAP para o recurso de e-mail (Gmail exige senha de app quando a verificação em duas etapas está ativa).

## Instalação local

```bash
git clone https://github.com/ultramarine21/bot.git
cd bot
python -m venv .venv
```

Ative o ambiente virtual:

```bash
# Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Instale dependências e crie as configurações:

```bash
pip install -r requirements.txt
cp .env.example .env
cp config.example.json config.json
```

No PowerShell, use `Copy-Item .env.example .env` e `Copy-Item config.example.json config.json` no lugar de `cp`.

Preencha `.env` e `config.json` e inicie o bot:

```bash
python run.py
```

Os comandos de barra são sincronizados na inicialização. A publicação global pode demorar a aparecer no Discord.

## Configuração

### `.env`

Preencha pelo menos:

```env
DISCORD_TOKEN=token_do_bot
DISCORD_USER_ID=id_discord_do_usuario_que_recebe_os_alertas
EMAIL_USER=conta_de_email
EMAIL_PASS=senha_de_app_ou_credencial_imap
```

Variáveis opcionais:

| Variável | Uso |
| --- | --- |
| `GROQ_API_KEY` / `GEMINI_API_KEY` | Habilitam o provedor de IA configurado. |
| `IA_PADRAO` | Provedor padrão: `groq` ou `gemini`. |
| `ECOTORRENT_KEY` | Substitui `{ECOTORRENT_KEY}` nos jobs configurados. |
| `PORKBUN_API_KEY` / `PORKBUN_SECRET_API_KEY` | Consulta de domínios Porkbun. |
| `WEBHOOK_HOST` | Interface de escuta do webhook; padrão `0.0.0.0`. |
| `WEBHOOK_PORT` | Porta local do webhook; padrão `8080`. |
| `WEBHOOK_PUBLIC_URL` | URL pública HTTPS para gerar links, por exemplo `https://hooks.exemplo.com`. |

**Nunca publique `.env`, tokens, senhas ou chaves.** O `.env`, bancos, logs, `config.json` e dados locais estão ignorados pelo Git.

### `config.json`

Crie-o a partir de `config.example.json`. Ele guarda configurações sem credenciais: servidor IMAP, filtros de e-mail, frequência de consulta, mensagens automáticas e cron jobs. Não coloque chaves secretas nele.

## Comandos principais

| Comando | O que faz |
| --- | --- |
| `/ajuda` | Guia de comandos. |
| `/diagnostico` | Verifica conexão, banco e serviços internos. |
| `/health` | Adiciona, lista, testa ou remove monitores HTTPS. |
| `/lembrete` | Cria, lista ou apaga lembretes únicos e recorrentes. |
| `/cron` | Lista e gerencia jobs configurados, incluindo logs e remoção confirmada. |
| `/webhook` | Gerencia endpoints de entrada; requer URL pública HTTPS para uso externo. |
| `/motivacional` | Consulta, ativa ou desativa mensagens motivacionais automáticas. |
| `/limpar` | Apaga mensagens no canal de servidor atual, com confirmação. |
| `/limpar_dm` | Apaga mensagens enviadas pelo bot na DM; não apaga as do usuário. |
| `/snippet`, `/dev` | Gerencia snippets e ajuda com erros, regex e cron usando IA. |
| `/standup`, `/desafio`, `/technews` | Recursos de produtividade e resumos. |
| `/info`, `/dicionario`, `/dominios`, `/monitorar_concurso`, `/anime`, `/fun`, `/ia`, `/nota`, `/enquete`, `/email`, `/ping`, `/preferencias` | Pesquisa, diversão, integrações e preferências. |

Alguns recursos exigem chaves opcionais, permissões específicas ou contexto de servidor/DM.

## Deploy Linux com systemd

Exemplo de unidade (`/etc/systemd/system/bot-dfg.service`):

```ini
[Unit]
Description=Bot Avisos
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/caminho/para/bot
EnvironmentFile=/caminho/para/bot/.env
ExecStart=/caminho/para/bot/.venv/bin/python /caminho/para/bot/run.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Ative e acompanhe:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now bot-dfg.service
sudo systemctl status bot-dfg.service --no-pager
sudo journalctl -u bot-dfg.service -f
```

O usuário de `User=` precisa ter leitura e escrita na pasta do projeto e em `bot_data.db`. Faça backup do banco antes de migrações ou mudanças de permissão; evite executar o bot ou migrações como `root` se o serviço roda com outro usuário.

Para webhooks públicos, configure DNS e HTTPS no proxy reverso e encaminhe para `WEBHOOK_HOST:WEBHOOK_PORT`.

## Segurança e limites

- O bot é destinado ao usuário indicado em `DISCORD_USER_ID`; revise autorização antes de permitir uso por outras pessoas.
- O monitor HTTPS aceita somente destinos públicos e limita a 10 serviços por usuário.
- `/limpar_dm` só pode apagar mensagens do próprio bot; o Discord não permite que ele apague mensagens enviadas pelo usuário.
- `/cron executar` chama o endpoint externo configurado. Use somente URLs confiáveis.
- O diagnóstico não substitui a análise dos logs para falhas de rede ou permissões externas.

## Desenvolvimento e testes

```bash
python -m compileall -q core outputs services tests
```

Há scripts em `tests/`; alguns dependem de rede, credenciais ou serviços externos. Revise os efeitos antes de executar testes que enviem DMs, apaguem mensagens ou chamem jobs reais.
