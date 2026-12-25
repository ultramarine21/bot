import discord
from discord import app_commands
from config import USER_ID
from .registry import COMANDOS
from .tasks import iniciar_loop_automatico
from services.cron.scheduler import CronScheduler
from core.database import inicializar


class BotNotificador(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.reactions = True
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)
        self.cron_scheduler = None
        self.webhook_runner = None
        self._background_started = False

    async def setup_hook(self):
        for cmd in COMANDOS:
            self.tree.add_command(cmd)
        await self.tree.sync()
        print(f"✅ {len(COMANDOS)} comandos sincronizados.")

    async def on_ready(self):
        inicializar()
        print(f"✅ Bot {self.user.name} ONLINE!")

        # 🔥 DEFINE O STATUS COMO ONLINE
        await self.change_presence(
            status=discord.Status.online,
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name="/ajuda "
            )
        )

        try:
            u = await self.fetch_user(USER_ID)
            print(f"👤 Notificando: {u.name}")
        except Exception:
            print(f"⚠️ Usuário {USER_ID} não encontrado.")

        if not self._background_started:
            self._background_started = True
            self.loop.create_task(iniciar_loop_automatico(self))
            if self.webhook_runner is None:
                from services.webhooks.server import iniciar as iniciar_webhooks
                self.webhook_runner = await iniciar_webhooks(self)
            if self.cron_scheduler is None:
                self.cron_scheduler = CronScheduler(self)
            self.cron_scheduler.start()

    async def on_reaction_add(self, reaction, user):
        if user.bot: return
        from services.polls import manager as polls
        from services.polls.manager import EMOJIS
        if str(reaction.emoji) not in EMOJIS: return
        if "ID: `" in reaction.message.content:
            try:
                pid = reaction.message.content.split("ID: `")[1].split("`")[0]
                polls.votar(pid, EMOJIS.index(str(reaction.emoji)), user.id)
            except (IndexError, ValueError):
                pass


def criar_bot():
    return BotNotificador()
