import discord
from discord import app_commands
from config import USER_ID
from services.polls import manager as polls
from services.polls.manager import EMOJIS


def _auth(i): return i.user.id == USER_ID


@app_commands.command(name="enquete", description="📊 Cria ou consulta enquetes")
@app_commands.describe(
    acao="O que fazer",
    pergunta="Pergunta (para criar)",
    opcoes="Opções separadas por vírgula (para criar)",
    poll_id="ID da enquete (para ver resultado)"
)
@app_commands.choices(acao=[
    app_commands.Choice(name="➕ Criar enquete", value="criar"),
    app_commands.Choice(name="📊 Ver resultado", value="resultado"),
])
async def cmd_enquete(interaction: discord.Interaction,
                      acao: app_commands.Choice[str],
                      pergunta: str = None,
                      opcoes: str = None,
                      poll_id: str = None):
    if not _auth(interaction):
        return await interaction.response.send_message("❌ Sem permissão.", ephemeral=True)

    val = acao.value

    if val == "criar":
        if not pergunta or not opcoes:
            return await interaction.response.send_message(
                "❌ Informe `pergunta` e `opcoes`.", ephemeral=True)
        lista = [o.strip() for o in opcoes.split(",") if o.strip()][:10]
        if len(lista) < 2:
            return await interaction.response.send_message("❌ Precisa de 2+ opções.", ephemeral=True)
        pid, poll = polls.criar(pergunta, lista)
        linhas = [f"{EMOJIS[i]} {op}" for i, op in enumerate(poll["opcoes"])]
        msg = await interaction.channel.send(
            f"📊 **{pergunta}**\n\n" + "\n".join(linhas) + f"\n\n_ID: `{pid}`_")
        for i in range(len(poll["opcoes"])):
            await msg.add_reaction(EMOJIS[i])
        await interaction.response.send_message("✅ Enquete criada!", ephemeral=True)

    elif val == "resultado":
        if not poll_id:
            return await interaction.response.send_message("❌ Informe o `poll_id`.", ephemeral=True)
        res = polls.resultados(poll_id)
        await interaction.response.send_message(
            res if res else f"❌ Enquete `{poll_id}` não encontrada.", ephemeral=True)