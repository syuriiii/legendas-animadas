"""A coleção organizada: em que nível cada modelo está e o apelido que diz quando usar.

Nível 1 FAVORITAS — o time titular: a skill escolhe daqui primeiro.
Nível 2 ESPECIAIS — para uma ocasião específica (moda, documentário, dica...).
Nível 4 HOLLYWOOD E ÍCONES — efeito de cinema ou ícone animado junto da palavra; quando o vídeo pede barulho.
Nível 3 RESERVAS  — continuam funcionando; use só se pedirem aquele efeito.

O nome que aparece no editor vira "★ Véu · cinema elegante" (favoritas) ou "Ouro · luxo".
Para promover/rebaixar um modelo, mude o nível aqui e rode gerar.py + ponte-tscaps/recompilar.sh.
"""

# id: (nível, apelido)
COLECAO = {
    # ---------------- FAVORITAS (12)
    "veu": (1, "cinema elegante"),
    "seda": (1, "premium padrão"),
    "lume": (1, "luz quente"),
    "reluz": (1, "brilho dourado"),
    "holofote": (1, "revelação"),
    "cortina": (1, "editorial"),
    "trailer": (1, "épico"),
    "decodifica": (1, "digitando"),
    "neon": (1, "noite"),
    "moeda": (1, "dinheiro"),
    "manchete": (1, "viral"),
    "vitrine": (1, "fundo claro"),
    # ---------------- ESPECIAIS (15)
    "ouro": (2, "luxo"),
    "atelie": (2, "moda"),
    "marfim": (2, "afetivo"),
    "cinema": (2, "documentário"),
    "noir": (2, "drama"),
    "murmurio": (2, "narração"),
    "brisa": (2, "viagem"),
    "cristal": (2, "beleza"),
    "miragem": (2, "mistério"),
    "assinatura": (2, "marca de luxo"),
    "marcatexto": (2, "dica"),
    "essencial": (2, "tutorial"),
    "anamorfico": (2, "sci-fi"),
    "pulsar": (2, "emoção"),
    "impacto": (2, "fitness"),
    # ---------------- RESERVAS (22)
    "capa": (3, "opinião"),
    "galeria": (3, "minimal"),
    "sussurro": (3, "calmo"),
    "caderno": (3, "vlog"),
    "dourado": (3, "mentoria"),
    "noturno": (3, "bar"),
    "jornal": (3, "notícia"),
    "confete": (3, "humor"),
    "grafite": (3, "urbano"),
    "aurora": (3, "startup"),
    "convergir": (3, "perfume"),
    "virada": (3, "virada 3D"),
    "rolagem": (3, "letreiro"),
    "neblina": (3, "poesia"),
    "prisma": (3, "RGB"),
    "orbita": (3, "produto"),
    "estrondo": (3, "slam"),
    "varredura": (3, "corporativo"),
    "queda": (3, "leve"),
    "eco": (3, "música"),
    "ziper": (3, "estalo"),
    "fenda": (3, "glitch"),
    # ---------------- HOLLYWOOD E ÍCONES (20)
    "chamas": (4, "pega fogo"),
    "raio": (4, "tempestade"),
    "laser": (4, "corte de luz"),
    "terror": (4, "filme de medo"),
    "colosso": (4, "ouro 3D"),
    "galaxia": (4, "saga espacial"),
    "quadrinhos": (4, "super-herói"),
    "holograma": (4, "futuro"),
    "letreiro": (4, "noite de estreia"),
    "projetor": (4, "cinema antigo"),
    "bomba": (4, "explosão"),
    "foguete": (4, "decolagem"),
    "grana": (4, "chuva de dinheiro"),
    "coroa": (4, "realeza"),
    "abducao": (4, "disco voador"),
    "claquete": (4, "gravando"),
    "sirene": (4, "alerta"),
    "alvo": (4, "mira"),
    "paixao": (4, "corações"),
    "ideia": (4, "lâmpada"),
}

NIVEIS = {1: "Favoritas", 2: "Especiais", 3: "Reservas", 4: "Hollywood e ícones"}

# Modelos que mantêm a serifa de display original em vez da Apple Garamond: é a fonte que dá a cara deles.
# (Cinzel, Italiana, Abril e Gloock nunca são trocadas; esta lista cobre Bodoni, Playfair, DM Serif e Fraunces.)
MANTER_SERIFA = {
    "ouro",       # Playfair em versal espaçada: luxo de revista
    "atelie",     # DM Serif Display itálica gigante
    "capa",       # Playfair black itálica de capa de revista
    "cortina",    # Bodoni itálica alta contra Archivo
    "virada",     # Bodoni versal: o flip de placa de luxo
    "brisa",      # Bodoni fina: leveza de moda
    "convergir",  # Bodoni itálica com Italiana
    "miragem",    # Fraunces: calor e personalidade
}


def nivel(id_):
    return COLECAO.get(id_, (3, ""))[0]


def nome_exibido(id_, nome):
    n, apelido = COLECAO.get(id_, (3, ""))
    nome = f"{nome} · {apelido}" if apelido else nome
    return ("★ " + nome) if n == 1 else nome
