import discord
from discord import app_commands

from config import USER_ID
from services.info import domains


@app_commands.command(name="dominios", description="🔎 Procura domínios disponíveis e compara preços")
@app_commands.describe(nome="Nome sem extensão, por exemplo: minha-marca")
async def cmd_dominios(interaction: discord.Interaction, nome: str):
    if interaction.user.id != USER_ID:
        return await interaction.response.send_message("❌ Sem permissão.", ephemeral=True)

    try:
        nome = domains.normalizar_nome(nome)
    except ValueError as exc:
        return await interaction.response.send_message(f"❌ {exc}", ephemeral=True)

    await interaction.response.defer(ephemeral=True, thinking=True)
    try:
        resultado = await domains.buscar(nome)
    except RuntimeError as exc:
        return await interaction.followup.send(f"⚠️ {exc}", ephemeral=True)

    encontrados = resultado["resultados"]
    if not encontrados:
        detalhe = "\nAlgumas consultas falharam; tente novamente." if resultado["erros"] else ""
        return await interaction.followup.send(
            f"Não encontrei domínios disponíveis para **{nome}** entre os TLDs consultados ({resultado['tlds_consultados']}).{detalhe}",
            ephemeral=True,
        )

    def dinheiro(valor):
        try:
            return f"US$ {float(valor):.2f}"
        except (TypeError, ValueError):
            return "não informado"

    encontrados.sort(key=lambda item: (item["registro"] is None, float(item["registro"] or 0)))
    embed = discord.Embed(
        title=f"🔎 Domínios disponíveis: {nome}",
        description=f"Encontrados **{len(encontrados)}**; catálogo com {resultado['tlds_catalogo']} TLDs. Consultados até {resultado['tlds_consultados']} nesta busca. Preços em USD, sujeitos a alteração.",
        color=discord.Color.green(),
    )
    for item in encontrados[:20]:
        embed.add_field(
            name=f"🌐 {item['dominio']}",
            value=f"Registro: **{dinheiro(item['registro'])}**\nRenovação: **{dinheiro(item['renovacao'])}**",
            inline=True,
        )
    if len(encontrados) > 20:
        embed.set_footer(text=f"Mostrando os 20 mais baratos de {len(encontrados)} disponíveis.")
    elif resultado["erros"]:
        embed.set_footer(text=f"{len(resultado['erros'])} TLD(s) sem resposta; não foram tratados como indisponíveis.")
    await interaction.followup.send(embed=embed, ephemeral=True)
