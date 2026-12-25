import random


def dado(lados: int = 6) -> str:
    return f"🎲 Você rolou um **{random.randint(1, lados)}** (de 1 a {lados})"


def moeda() -> str:
    return f"💰 Deu **{random.choice(['Cara 🪙', 'Coroa 👑'])}**!"


def escolher(opcoes: list) -> str:
    if len(opcoes) < 2:
        return "❌ Precisa de pelo menos 2 opções."
    return f"🤔 De {len(opcoes)} opções, escolhi: **{random.choice(opcoes)}**"