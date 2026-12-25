from outputs.discord.core import criar_bot
from config import TOKEN

if __name__ == "__main__":
    print("🚀 INICIANDO BOT (slash commands com grupos)")
    bot = criar_bot()
    bot.run(TOKEN)