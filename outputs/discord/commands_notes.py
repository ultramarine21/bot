import discord
from discord import app_commands
from datetime import datetime, timedelta
from config import USER_ID
from core import db_notes
from core.embed_style import criar, sucesso, erro, info, aviso


def _auth(i): return i.user.id == USER_ID


@app_commands.command(name="nota", description="Gerencia suas notas")
@app_commands.describe(acao="Ação", texto="Texto da nota", nota_id="ID da nota")
@app_commands.choices(acao=[
    app_commands.Choice(name="Criar", value="criar"),
    app_commands.Choice(name="Listar", value="listar"),
    app_commands.Choice(name="Apagar", value="apagar"),
])
async def cmd_nota(interaction: discord.Interaction,
                   acao: app_commands.Choice[str],
                   texto: str = None, nota_id: int = None):
    if not _auth(interaction):
        return await interaction.response.send_message(embed=erro("Sem permissão"), ephemeral=True)

    val = acao.value
    if val == "criar":
        if not texto:
            return await interaction.response.send_message(
                embed=aviso("Falta o texto", "Informe `texto`."), ephemeral=True)
        nid = db_notes.nota_salvar(interaction.user.id, texto)
        await interaction.response.send_message(
            embed=sucesso(f"Nota #{nid} salva", texto), ephemeral=True)

    elif val == "listar":
        notas = db_notes.nota_listar(interaction.user.id)
        if not notas:
            return await interaction.response.send_message(
                embed=info("Nenhuma nota", "Você ainda não criou notas."), ephemeral=True)
        campos = [{"nome": f"#{n['id']}", "valor": n['texto'], "inline": False} for n in notas]
        await interaction.response.send_message(
            embed=criar(f"Suas notas ({len(notas)})", cor="nota", campos=campos),
            ephemeral=True)

    elif val == "apagar":
        if not nota_id:
            return await interaction.response.send_message(
                embed=aviso("Falta o ID"), ephemeral=True)
        ok = db_notes.nota_apagar(interaction.user.id, nota_id)
        embed = sucesso(f"Nota #{nota_id} apagada") if ok else erro("Nota não encontrada")
        await interaction.response.send_message(embed=embed, ephemeral=True)


@app_commands.command(name="lembrete", description="Gerencia lembretes")
@app_commands.describe(acao="Ação", tempo="Atraso (30s, 10m, 2h) ou intervalo de repetição", texto="O que lembrar (você recebe por DM)", lembrete_id="ID", repetir="Repetir até apagar", data_hora="Opcional: DD/MM/AAAA HH:MM, horário local do bot")
@app_commands.choices(acao=[
    app_commands.Choice(name="Criar", value="criar"),
    app_commands.Choice(name="Listar", value="listar"),
    app_commands.Choice(name="Apagar", value="apagar"),
])
async def cmd_lembrete(interaction: discord.Interaction,
                       acao: app_commands.Choice[str],
                       tempo: str = None, texto: str = None, lembrete_id: int = None,
                       repetir: bool = False, data_hora: str = None):
    if not _auth(interaction):
        return await interaction.response.send_message(embed=erro("Sem permissão"), ephemeral=True)

    val = acao.value
    if val == "criar":
        if not texto:
            return await interaction.response.send_message(
                embed=aviso("Falta o texto", "Informe o que devo lembrar."), ephemeral=True)
        u = {"s": 1, "m": 60, "h": 3600, "d": 86400}
        seg = None
        if tempo:
            try:
                seg = int(tempo[:-1]) * u[tempo[-1].lower()]
            except (ValueError, KeyError, IndexError):
                return await interaction.response.send_message(
                    embed=erro("Formato inválido", "Use: `30s`, `10m`, `2h`, `1d`"), ephemeral=True)
            if seg < 30 or seg > 365 * 86400:
                return await interaction.response.send_message(
                    embed=erro("Tempo fora do limite", "Escolha entre 30 segundos e 365 dias."), ephemeral=True)

        if data_hora:
            try:
                quando = datetime.strptime(data_hora.strip(), "%d/%m/%Y %H:%M")
            except ValueError:
                return await interaction.response.send_message(
                    embed=erro("Data inválida", "Use o formato `DD/MM/AAAA HH:MM`, por exemplo `31/12/2026 09:30`."),
                    ephemeral=True)
            agora = datetime.now()
            if quando <= agora or quando > agora + timedelta(days=365):
                return await interaction.response.send_message(
                    embed=erro("Data fora do limite", "Escolha um horário futuro dentro de 365 dias."), ephemeral=True)
            if repetir and not seg:
                return await interaction.response.send_message(
                    embed=erro("Falta o intervalo", "Com data/hora e repetição, informe `tempo` como intervalo, por exemplo `3h`."),
                    ephemeral=True)
            if not repetir and tempo:
                return await interaction.response.send_message(
                    embed=erro("Escolha um horário", "Use `tempo` para atraso relativo ou `data_hora` para data exata; não os dois."),
                    ephemeral=True)
        else:
            if not seg:
                return await interaction.response.send_message(
                    embed=aviso("Falta o horário", "Informe `tempo` (ex.: `2h`) ou `data_hora` (ex.: `31/12/2026 09:30`)."),
                    ephemeral=True)
            quando = datetime.now() + timedelta(seconds=seg)

        if len(texto) > 1500:
            return await interaction.response.send_message(
                embed=erro("Texto muito longo", "O lembrete pode ter até 1500 caracteres."), ephemeral=True)
        intervalo = (seg if data_hora else seg) if repetir else None
        lid = db_notes.lembrete_criar(interaction.user.id, texto, quando, intervalo)
        repeticao = f"\nRepetição: **a cada {tempo}**, até apagar o lembrete." if repetir else "\nEste aviso será enviado uma única vez."
        await interaction.response.send_message(
            embed=sucesso(f"Lembrete #{lid} criado",
                          f"{texto}\n\nPara: **{quando.strftime('%d/%m %H:%M')}**\nO aviso será enviado por DM para você.{repeticao}"),
            ephemeral=True)

    elif val == "listar":
        ls = db_notes.lembrete_listar(interaction.user.id)
        if not ls:
            return await interaction.response.send_message(
                embed=info("Nenhum lembrete"), ephemeral=True)
        campos = []
        for l in ls:
            dt = datetime.fromisoformat(l['quando']).strftime('%d/%m %H:%M')
            intervalo = l.get("intervalo_segundos")
            if intervalo:
                unidade, sufixo = (86400, "d") if intervalo % 86400 == 0 else (3600, "h") if intervalo % 3600 == 0 else (60, "m") if intervalo % 60 == 0 else (1, "s")
                repeticao = f"\n🔁 A cada {intervalo // unidade}{sufixo}"
            else:
                repeticao = ""
            campos.append({"nome": f"#{l['id']} — {dt}{repeticao}", "valor": l['texto'], "inline": False})
        await interaction.response.send_message(
            embed=criar(f"Seus lembretes ({len(ls)})", cor="nota", campos=campos),
            ephemeral=True)

    elif val == "apagar":
        if not lembrete_id:
            return await interaction.response.send_message(embed=aviso("Falta o ID"), ephemeral=True)
        ok = db_notes.lembrete_apagar(interaction.user.id, lembrete_id)
        embed = sucesso(f"Lembrete #{lembrete_id} apagado") if ok else erro("Lembrete não encontrado")
        await interaction.response.send_message(embed=embed, ephemeral=True)
