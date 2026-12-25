import discord
from discord import app_commands

from config import USER_ID
from core import db_notes


@app_commands.command(name="monitorar_concurso", description="Receba por DM novidades diárias de concursos")
@app_commands.describe(
    acao="Gerenciar sua busca",
    consulta="Ex.: INSS, concursos Rio de Janeiro, concursos federais",
    monitoria_id="ID da busca salva",
)
@app_commands.choices(acao=[
    app_commands.Choice(name="Criar busca", value="criar"),
    app_commands.Choice(name="Listar buscas", value="listar"),
    app_commands.Choice(name="Apagar busca", value="apagar"),
])
async def cmd_monitorar_concurso(interaction: discord.Interaction,
                                  acao: app_commands.Choice[str],
                                  consulta: str = None,
                                  monitoria_id: int = None):
    if interaction.user.id != USER_ID:
        return await interaction.response.send_message("❌ Sem permissão.", ephemeral=True)

    if acao.value == "criar":
        if not consulta or len(consulta.strip()) < 2:
            return await interaction.response.send_message(
                "Informe o que procurar, por exemplo `INSS` ou `concursos Rio de Janeiro`.", ephemeral=True)
        consulta = consulta.strip()[:120]
        mid = db_notes.concurso_monitoria_criar(interaction.user.id, consulta)
        return await interaction.response.send_message(
            f"✅ Busca **#{mid} — {discord.utils.escape_markdown(consulta)}** salva.\n"
            "Vou consultar diariamente a partir das **08:00** (horário local do bot) e mandar por DM apenas links novos. "
            "A primeira execução estabelece a referência e pode trazer resultados recentes.",
            ephemeral=True,
        )

    if acao.value == "listar":
        buscas = db_notes.concurso_monitoria_listar(interaction.user.id)
        if not buscas:
            return await interaction.response.send_message("Você ainda não salvou buscas.", ephemeral=True)
        linhas = [
            f"**#{item['id']}** — {discord.utils.escape_markdown(item['consulta'])} • "
            f"{'Ativa' if item['ativo'] else 'Pausada'} • última busca: {item['ultima_busca'] or 'ainda não executada'}"
            for item in buscas
        ]
        return await interaction.response.send_message("\n".join(linhas), ephemeral=True)

    if not monitoria_id:
        return await interaction.response.send_message("Informe o ID da busca para apagar.", ephemeral=True)
    ok = db_notes.concurso_monitoria_apagar(interaction.user.id, monitoria_id)
    return await interaction.response.send_message(
        f"🗑️ Busca #{monitoria_id} apagada." if ok else "Não encontrei essa busca.", ephemeral=True)
