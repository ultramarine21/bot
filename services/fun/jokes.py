import random

PIADAS = [
    "Por que o livro de matemática se matou? Porque tinha muitos problemas.",
    "O que o pato disse para a pata? Vem quá!",
    "Por que o computador foi ao médico? Porque estava com um vírus!",
    "O que é um pontinho amarelo no céu? Um avião de milho.",
    "Qual é o fim da picada? Quando o pernilongo vai embora.",
    "O que o zero disse para o oito? Que cinto bonito!",
    "Por que a galinha atravessou a rua? Para chegar do outro lado.",
    "O que o tomate foi fazer no banco? Tirar o extrato!",
]

CURIOSIDADES = [
    "🐙 Polvos têm 3 corações e sangue azul.",
    "🐝 Abelhas conseguem reconhecer rostos humanos.",
    "🍯 Mel nunca estraga - já encontraram potes comestíveis de 3000 anos.",
    "🦈 Tubarões existem há mais tempo que as árvores.",
    "🐘 Elefantes são os únicos animais que não conseguem pular.",
    "🐌 Caracóis podem dormir por até 3 anos.",
    "🦋 Borboletas sentem o gosto com as patas.",
    "🍌 Bananas são tecnicamente bagas.",
]

FRASES_ANIME = [
    "O importante não é o que você perdeu, mas o que você faz com o que sobrou. – Naruto",
    "Se você não arriscar, não pode criar um futuro. – Luffy (One Piece)",
    "Não é o rosto que faz um herói, são as ações. – All Might (MHA)",
    "Desistir é o que torna um sonho impossível. – Naruto Uzumaki",
    "Não importa o quão difícil seja, levante-se e continue. – Tanjiro",
    "Se você vai fazer algo, faça direito. – Levi Ackerman",
    "Um herói é aquele que persevera. – Midoriya",
    "Mesmo que o mundo esteja contra você, nunca desista. – Edward Elric",
]

ABERTURAS_MOTIVACIONAIS = [
    "Para hoje:", "Um lembrete para este momento:", "Leve esta ideia com você:",
    "Seu incentivo de hoje:", "Quando precisar, lembre-se:", "Uma pausa para lembrar:",
    "Uma palavra amiga:", "Guarde isto no coração:", "Para seguir em frente:",
    "Se bater a dúvida:", "No seu próprio ritmo:", "Uma dose de coragem:",
    "Antes de continuar:", "Não se esqueça:", "Uma reflexão para agora:",
    "Seu próximo passo começa assim:", "Uma verdade importante:",
    "Para os dias desafiadores:", "Com carinho, lembre-se:", "Hoje também vale:",
    "Um pensamento positivo:", "Para renovar as forças:", "Acredite nisto:",
    "Um conselho gentil:", "Siga com esta lembrança:",
]

IDEIAS_MOTIVACIONAIS = [
    "cada passo pequeno ainda é um passo na direção que você escolheu.",
    "você pode recomeçar quantas vezes forem necessárias.",
    "progresso consistente vale mais do que perfeição adiada.",
    "descansar também faz parte de continuar.",
    "o seu ritmo não precisa ser igual ao de ninguém.",
    "pedir ajuda é uma forma corajosa de seguir em frente.",
    "um dia difícil não define a sua história inteira.",
    "o esforço que ninguém vê também tem valor.",
    "você merece reconhecer o caminho que já percorreu.",
    "um objetivo grande fica mais leve quando vira uma tarefa pequena.",
    "errar pode mostrar um caminho que ainda não tinha sido tentado.",
    "a constância nasce de escolhas simples repetidas com intenção.",
    "você não precisa resolver tudo nesta mesma hora.",
    "a sua experiência de hoje pode virar força amanhã.",
    "comparar o seu começo com o meio de alguém não é justo com você.",
    "há coragem em continuar mesmo sem ter todas as respostas.",
    "uma pausa consciente pode ajudar você a enxergar melhor.",
    "cada tentativa ensina algo útil para a próxima.",
    "o que está ao seu alcance agora já é um bom começo.",
    "você pode mudar de estratégia sem abandonar o seu propósito.",
    "celebrar uma pequena vitória ajuda a manter o caminho vivo.",
    "a paciência com você mesmo também é uma forma de disciplina.",
    "um passo possível hoje é melhor do que esperar pelo momento perfeito.",
    "a sua voz interior pode ser firme sem ser cruel.",
    "o futuro se constrói com as decisões possíveis do presente.",
    "você já atravessou momentos que pareciam impossíveis.",
    "fazer menos com atenção pode ser melhor do que fazer tudo no automático.",
    "seu valor não depende de uma lista de tarefas concluídas.",
    "a mudança começa quando você escolhe tentar de novo.",
    "há aprendizado até nos caminhos que você decide não repetir.",
    "uma conversa sincera pode abrir espaço para novas soluções.",
    "a determinação também pode ser tranquila e cuidadosa.",
    "você pode proteger sua energia e ainda assim avançar.",
    "nem todo avanço faz barulho; alguns crescem em silêncio.",
    "a prática transforma o que parece distante em algo familiar.",
    "um plano flexível ajuda você a continuar quando algo muda.",
    "seu melhor de hoje pode ser diferente do seu melhor de ontem.",
    "reconhecer um limite é sabedoria, não fracasso.",
    "a esperança fica mais forte quando acompanha uma ação concreta.",
    "você pode aprender sem se cobrar saber tudo de imediato.",
    "o começo não precisa ser elegante; só precisa acontecer.",
    "a gentileza consigo mesmo pode sustentar grandes mudanças.",
    "cada escolha alinhada aos seus valores conta.",
    "a pausa de agora pode preparar um retorno mais forte.",
    "você pode focar no próximo passo sem carregar o caminho inteiro.",
    "o que você constrói com cuidado merece tempo para crescer.",
    "a sua dedicação continua importante mesmo quando o resultado demora.",
    "há muitas maneiras válidas de chegar a um objetivo.",
    "você não precisa sentir confiança para dar um primeiro passo.",
]

FRASES_MOTIVACIONAIS = [
    f"{abertura} {ideia[0].upper()}{ideia[1:]}"
    for abertura in ABERTURAS_MOTIVACIONAIS
    for ideia in IDEIAS_MOTIVACIONAIS
]


def frase_anime() -> str:
    return f"🎌 {random.choice(FRASES_ANIME)}"

def frase_motivacional() -> str:
    from services.fun.motivacional_scheduler import escolher_frase
    return f"💪 **Mensagem para você**\n{escolher_frase()}"

def piada(): return f"😂 {random.choice(PIADAS)}"
def curiosidade(): return f"💡 {random.choice(CURIOSIDADES)}"
