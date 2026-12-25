# 🤖 Bot Tudo-em-Um

Bot Discord com e-mail, IA (Groq + Gemini), notas, lembretes, cron jobs, diversão, clima, notícias e concursos.

## Instalação
```bash
python -m venv .venv
.venv\Scripts\activate    # Windows
source .venv/bin/activate # Linux/Mac
pip install -r requirements.txt

## Produtividade e alertas

- `/snippet`: guardar, buscar por nome/tag e apagar snippets pessoais.
- `/dev`: explicar stack traces, gerar regex e expressões cron com a IA.
- `/health`: monitorar URLs HTTPS públicas a cada 5 minutos; DM em queda e recuperação.
- `/technews`: notícias de tecnologia e repositórios recentes em alta no GitHub.
- `/standup`: registrar o dia e consultar o histórico da semana; lembrete diário às 20h.
- `/desafio`: desafio de algoritmo; o bot envia um desafio às 9h e a solução às 21h.
- O resumo tech diário é enviado por DM a partir das 8h.

Os horários usam o fuso local da máquina que executa o bot. Sandbox de código e acesso remoto a logs não estão incluídos: executar código externo ou acessar uma VPS requer configuração e isolamento adicionais.
