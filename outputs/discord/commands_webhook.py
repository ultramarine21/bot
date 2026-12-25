import discord
import hashlib
import logging
from discord import app_commands

from config import USER_ID, WEBHOOK_PUBLIC_URL
from core import db_webhooks

log = logging.getLogger(__name__)


@app_commands.command(name="webhook", description="Gerencia endpoints de avisos externos")
@app_commands.describe(acao="Operação", identificador="ID do webhook")
@app_commands.choices(acao=[
    app_commands.Choice(name="Criar", value="criar"),
    app_commands.Choice(name="Listar", value="listar"),
    app_commands.Choice(name="Testar", value="testar"),
    app_commands.Choice(name="Remover", value="remover"),
])
async def cmd_webhook(interaction: discord.Interaction, acao: app_commands.Choice[str],
                      identificador: str = None):
    if interaction.user.id != USER_ID:
        return await interaction.response.send_message("❌ Sem permissão.", ephemeral=True)

    if acao.value == "criar":
        if not USER_ID:
            return await interaction.response.send_message("DISCORD_USER_ID não está configurado no .env.", ephemeral=True)
        if not WEBHOOK_PUBLIC_URL or not WEBHOOK_PUBLIC_URL.startswith("https://"):
            return await interaction.response.send_message(
                "❌ Ainda não posso gerar um link público válido. Configure `WEBHOOK_PUBLIC_URL` no `.env` com seu domínio HTTPS, "
                "por exemplo `https://hooks.seudominio.com`, aponte-o para a VPS e encaminhe para a porta `WEBHOOK_PORT`. "
                "Depois reinicie o bot e tente novamente.",
                ephemeral=True,
            )
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            wid, token = db_webhooks.criar(interaction.user.id)
        except Exception:
            log.exception("Falha ao criar webhook de entrada")
            return await interaction.followup.send(
                "❌ Não consegui salvar o webhook no banco. Verifique os logs da VPS e se a migração do banco foi aplicada.",
                ephemeral=True,
            )
        url = f"{WEBHOOK_PUBLIC_URL}/webhooks/{wid}"
        return await interaction.followup.send(
            "✅ Endpoint criado. Os avisos serão enviados por DM para a conta configurada em DISCORD_USER_ID. Guarde o token — ele não será mostrado novamente.\n"
            f"URL: `{url}`\nToken (header `X-Webhook-Token`): `{token}`\n\n"
            f"Segredo HMAC para GitHub: `{hashlib.sha256(token.encode()).hexdigest()}`",
            ephemeral=True,
        )

    if acao.value == "listar":
        itens = db_webhooks.listar()
        if not itens:
            return await interaction.response.send_message("Nenhum webhook configurado.", ephemeral=True)
        linhas = [f"`{x['id']}` → DM • {'Ativo' if x['ativo'] else 'Revogado'}" for x in itens]
        return await interaction.response.send_message("**Webhooks**\n" + "\n".join(linhas), ephemeral=True)

    if not identificador:
        return await interaction.response.send_message("Informe o identificador do webhook.", ephemeral=True)
    registro = db_webhooks.buscar(identificador)
    if not registro:
        return await interaction.response.send_message("Webhook não encontrado ou revogado.", ephemeral=True)

    if acao.value == "remover":
        ok = db_webhooks.revogar(identificador)
        return await interaction.response.send_message("Webhook revogado." if ok else "Não foi possível revogar.", ephemeral=True)

    try:
        user = interaction.client.get_user(USER_ID) or await interaction.client.fetch_user(USER_ID)
        await user.send(embed=discord.Embed(title="✅ Teste de webhook", description="Integração funcionando.", color=discord.Color.green()))
    except discord.DiscordException:
        return await interaction.response.send_message("Não consegui enviar a DM. Verifique se as mensagens diretas estão habilitadas.", ephemeral=True)
    return await interaction.response.send_message("Teste enviado por DM.", ephemeral=True)
