import discord
from discord import app_commands

from config import USER_ID
from core import db_productivity
from services.fun.motivacional_scheduler import sistema_ativo, definir_sistema_ativo


@app_commands.command(name="ajuda", description="Veja os recursos do bot e exemplos de uso")
async def cmd_ajuda(interaction: discord.Interaction):
    if interaction.user.id != USER_ID:
        return await interaction.response.send_message("Sem permissão.", ephemeral=True)
    embed = discord.Embed(title="📚 Guia rápido do bot", color=discord.Color.blurple())
    embed.add_field(name="Produtividade", value=(
        "`/snippet` — salvar/buscar código por nome ou tag\n"
        "`/dev` — explicar erro, gerar regex ou cron\n"
        "`/health` — monitora sites/serviços, testa agora e avisa em queda/volta\n"
        "`/standup` — registrar o dia/ver semana\n"
        "`/lembrete` — aviso único/recorrente por DM (`3h`, repetição) ou data/hora\n"
        "`/limpar` — apagar mensagens do canal atual (com confirmação)\n"
        "`/limpar_dm` — apagar até 250 mensagens do bot na DM (suas mensagens ficam)"), inline=False)
    embed.add_field(name="Pesquisa e aprendizado", value=(
        "`/info` — notícias, clima e concursos\n"
        "`/monitorar_concurso` — novidades diárias\n"
        "`/diagnostico` — testa banco, conexão e serviços do bot\n"
        "`/technews` — notícias tech + GitHub\n"
        "`/desafio` — desafio e solução\n"
        "`/dicionario` — significado de palavra\n"
        "`/dominios` — disponibilidade e preços (requer chaves Porkbun)"), inline=False)
    embed.add_field(name="Integrações e preferências", value=(
        "`/webhook` — endpoint externo e alertas GitHub\n"
        "`/preferencias` — desligar/reativar DMs diários\n"
        "`/motivacional` — consultar/ativar/desativar mensagens motivacionais automáticas\n"
        "Horários automáticos seguem o fuso local do computador/servidor."), inline=False)
    embed.add_field(name="Exemplos", value=(
        "`/snippet acao:Salvar nome:docker tags:ops codigo:...`\n"
        "`/health acao:Adicionar nome:site url:https://example.com/health`\n"
        "`/monitorar_concurso acao:Criar busca consulta:INSS`"), inline=False)
    await interaction.response.send_message(embed=embed, ephemeral=True)


@app_commands.command(name="preferencias", description="Ative/desative avisos diários por DM")
@app_commands.describe(tipo="Aviso automático", estado="Ativar ou desativar")
@app_commands.choices(
    tipo=[
        app_commands.Choice(name="Resumo tech diário", value="technews"),
        app_commands.Choice(name="Desafio e solução", value="desafio"),
        app_commands.Choice(name="Lembrete de stand-up", value="standup"),
    ],
    estado=[app_commands.Choice(name="Ativar", value="on"), app_commands.Choice(name="Desativar", value="off")],
)
async def cmd_preferencias(interaction: discord.Interaction, tipo: app_commands.Choice[str],
                           estado: app_commands.Choice[str]):
    if interaction.user.id != USER_ID:
        return await interaction.response.send_message("Sem permissão.", ephemeral=True)
    enabled = estado.value == "on"
    db_productivity.preference_definir(interaction.user.id, tipo.value, enabled)
    status = "ativado" if enabled else "desativado"
    await interaction.response.send_message(f"✅ Aviso **{tipo.name}** {status}.", ephemeral=True)


@app_commands.command(name="motivacional", description="Ative/desative mensagens motivacionais automáticas")
@app_commands.describe(acao="Controle do envio automático")
@app_commands.choices(acao=[
    app_commands.Choice(name="Ver status", value="status"),
    app_commands.Choice(name="Ativar", value="ativar"),
    app_commands.Choice(name="Desativar", value="desativar"),
])
async def cmd_motivacional(interaction: discord.Interaction, acao: app_commands.Choice[str]):
    if interaction.user.id != USER_ID:
        return await interaction.response.send_message("Sem permissão.", ephemeral=True)
    if acao.value == "ativar":
        definir_sistema_ativo(True)
    elif acao.value == "desativar":
        definir_sistema_ativo(False)
    estado = "ativo" if sistema_ativo() else "desativado"
    await interaction.response.send_message(
        f"💪 Envio automático de mensagens motivacionais: **{estado}**.", ephemeral=True)
