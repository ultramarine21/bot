import discord
from discord import app_commands

from config import USER_ID
from services.productivity.diagnostics import executar


@app_commands.command(name="diagnostico", description="Testa a configuração e os serviços internos do bot")
async def cmd_diagnostico(interaction: discord.Interaction):
    if interaction.user.id != USER_ID:
        return await interaction.response.send_message("❌ Sem permissão.", ephemeral=True)
    await interaction.response.defer(ephemeral=True, thinking=True)
    from outputs.discord.registry import COMANDOS
    checks = executar(interaction.client, COMANDOS)
    try:
        publicados = await interaction.client.tree.fetch_commands()
        nomes_publicados = {command.name for command in publicados}
        faltando = sorted({command.name for command in COMANDOS} - nomes_publicados)
        checks.append(("Comandos publicados no Discord", not faltando,
                       f"{len(nomes_publicados)} publicado(s)" +
                       (f"; ainda ausentes: {', '.join(faltando)}" if faltando else "; /limpar incluído")))
    except discord.HTTPException as exc:
        checks.append(("Comandos publicados no Discord", False,
                       f"Não consegui consultar a API (HTTP {exc.status}). Confira token e logs."))
    embed = discord.Embed(title="🩺 Diagnóstico do bot", color=discord.Color.green())
    falhas = 0
    for nome, ok, detalhe in checks:
        if not ok:
            falhas += 1
        status = "✅" if ok else "⚠️"
        embed.add_field(name=f"{status} {nome}", value=detalhe[:500], inline=False)
    embed.color = discord.Color.green() if not falhas else discord.Color.orange()
    embed.set_footer(text="Verificações seguras: não executa jobs externos nem envia mensagens de teste.")
    await interaction.followup.send(embed=embed, ephemeral=True)
