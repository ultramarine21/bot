from core.db_email import estatisticas, ultimos


class FinanceReporter:
    @staticmethod
    def resumo():
        s = estatisticas()
        return (f"📊 **Resumo Financeiro**\n"
                f"📧 Total de e-mails: **{s['total_emails']}**\n"
                f"🛒 Total de vendas: **{s['total_vendas']}**\n"
                f"💰 Valor total: **R$ {s['total_valor']:.2f}**\n"
                f"📅 Hoje: **{s['hoje']}** e-mail(s)")

    @staticmethod
    def ultimos(limite=5):
        emails = ultimos(limite)
        if not emails: return "⚠️ Nenhum e-mail registrado ainda."
        linhas = [f"• [{e['tipo']}] {(e['assunto'] or 'Sem assunto')[:40]} - R$ {e.get('valor', 0):.2f}"
                  for e in emails]
        return "📋 **Últimos e-mails:**\n" + "\n".join(linhas)