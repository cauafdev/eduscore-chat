"""Intent parser — converts raw text into structured queries.

Returns dicts like:
    {"intent": "media_turma", "materia": "matematica"}
    {"intent": "comparar", "alunos": ["julia silva", "maria souza"]}
    {"intent": "abaixo_de", "limite": 4.0, "materia": "ciencias_natureza"}

Never calls analytics or formats output.
"""

import re
import unicodedata
from config import SAUDACOES, ALIASES_MATERIAS


# ── Normalização ──

def normalizar(texto):
    texto = texto.lower().strip()
    texto = unicodedata.normalize("NFD", texto)
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def _contem(padrao, texto):
    return bool(re.search(r"(?:^|\s)" + re.escape(padrao) + r"(?:\s|$|[?!.,])", texto))


# ── Extração de entidades ──

def extrair_materia(texto):
    texto_norm = normalizar(texto)
    for alias, materia in ALIASES_MATERIAS.items():
        if normalizar(alias) in texto_norm:
            return materia
    return None


def extrair_aluno(texto, nomes):
    texto_norm = normalizar(texto)
    encontrado = None
    melhor_len = 0
    for nome in nomes:
        nome_norm = normalizar(nome)
        if nome_norm in texto_norm and len(nome_norm) > melhor_len:
            encontrado = nome
            melhor_len = len(nome_norm)
    return encontrado


def extrair_dois_alunos(texto, nomes):
    texto_norm = normalizar(texto)
    encontrados = []
    for nome in nomes:
        nome_norm = normalizar(nome)
        pos = texto_norm.find(nome_norm)
        if pos != -1:
            encontrados.append((nome, pos))
    encontrados.sort(key=lambda x: x[1])
    unicos = []
    for nome, _ in encontrados:
        if nome not in unicos:
            unicos.append(nome)
    if len(unicos) >= 2:
        return unicos[0], unicos[1]
    return None, None


def extrair_numero(texto):
    match = re.search(r"(\d+(?:[.,]\d+)?)", normalizar(texto))
    if match:
        return float(match.group(1).replace(",", "."))
    return None


def extrair_top_n(texto):
    match = re.search(r"top\s*(\d+)", normalizar(texto))
    if match:
        return int(match.group(1))
    return None


# ── Detecção de intenção analítica ──

_INTENT_RULES = [
    ("comparar",        r"(compar|versus|vs\.?|diferenca entre)"),
    ("resumo",          r"(resumo|visao geral|panorama|dashboard|relatorio da turma)"),
    ("estatisticas",    r"(estatistica|desvio padrao|dispersao)"),
    ("top_n",           r"top\s*\d+"),
    ("quem_tirou_10",   r"(tirou 10|tiraram 10|nota 10|gabarit)"),
    ("quem_zerou",      r"(tirou 0|tiraram 0|tirou zero|tiraram zero|zerou|zeraram|nota 0|nota zero)"),
    ("materia_facil",   r"(materia mais facil|materia facil|disciplina mais facil)"),
    ("materia_dificil", r"(materia mais dificil|materia dificil|disciplina mais dificil)"),
    ("mediana",         r"(mediana)"),
    ("aluno_regular",   r"(mais regular|mais consistente|mais estavel|mais equilibrad)"),
    ("aluno_irregular", r"(mais irregular|mais inconsistente|mais instavel|mais desequilibrad)"),
    ("ponto_forte",     r"(ponto forte|materia forte|melhor materia|materia favorita|onde vai bem|se destaca)"),
    ("ponto_fraco",     r"(ponto fraco|materia fraca|pior materia|dificuldade|onde vai mal)"),
    ("situacao",        r"(situacao d|status d|como .{1,20} esta indo|como .{1,20} ta indo)"),
    ("medias_materias", r"(media.{0,5}materia|media.{0,5}disciplina|media.{0,5}cada|medias por materia)"),
    ("ranking",         r"(ranking|classificacao|classificar|ordenar|rank)"),
    ("melhor_aluno",    r"(melhor alun|melhor da turma|primeiro lugar|aluno destaque)"),
    ("pior_aluno",      r"(pior alun|pior da turma|ultimo lugar|lanterna)"),
    ("aprovados",       r"(aprovad|passou|passaram)"),
    ("reprovados",      r"(reprovad|bombou|bombaram|nao passou|nao passaram)"),
    ("media_turma",     r"(media d[aoe] turma|media geral da turma|media geral)"),
    ("media_aluno",     r"media d[aoe]s? "),
    ("nota_maxima",     r"(nota maxima|maior nota|nota mais alta|quem tirou mais|quem tirou a maior)"),
    ("nota_minima",     r"(nota minima|menor nota|nota mais baixa|quem tirou a menor)"),
    ("abaixo_de",       r"(abaixo de|menos que|menor que|menores que|tiraram menos|nota menor|notas menores)"),
    ("acima_de",        r"(acima de|mais que|maior que|maiores que|tiraram mais|nota maior|notas maiores)"),
    ("contar_alunos",   r"(quantos alunos|quantas pessoas|tamanho da turma|total de alunos)"),
    ("listar_alunos",   r"(listar alunos|lista de alunos|todos os alunos|quais alunos|nomes dos alunos|quais sao os alunos)"),
    ("listar_materias", r"(listar materia|lista de materia|todas as materia|quais materia|quais sao as materia)"),
    ("notas_aluno",     r"(todas as notas|boletim|notas d[aoe])"),
]


def _detectar_intencao(texto_norm):
    for intent, pattern in _INTENT_RULES:
        if re.search(pattern, texto_norm):
            return intent
    return None


# ── Detecção de conversa casual ──

_CASUAL_PATTERNS = {
    "tudo_bem": [
        "tudo bem", "tudo bom", "tudo otimo", "tudo certo",
        "como voce esta", "como voce ta", "como ce ta",
        "como esta voce", "como vai voce", "como vai",
    ],
    "agradecimento": [
        "obrigado", "obrigada", "valeu", "vlw", "agradecer",
        "muito obrigado", "muito obrigada", "brigado", "brigada",
    ],
    "quem_e_voce": [
        "quem e voce", "qual seu nome", "qual o seu nome",
        "voce e quem", "o que voce e", "o que voce faz",
        "se apresente", "se apresenta",
    ],
    "ajuda": [
        "ajuda", "help", "me ajuda", "pode me ajudar", "preciso de ajuda",
        "o que voce pode fazer", "o que sabe fazer",
        "quais comandos", "o que posso perguntar",
    ],
    "elogio": [
        "voce e legal", "voce e demais", "voce e otimo", "voce e otima",
        "gostei", "muito bom", "mandou bem", "show", "top",
        "arrasou", "incrivel", "genial", "perfeito", "perfeita",
        "sensacional", "espetacular", "fantastico",
    ],
    "como_funciona": ["como funciona", "como usar", "como uso"],
    "risada": ["haha", "kkk", "kk", "rsrs", "hehe", "huahua", "kkkkk", "lol", "hahaha"],
    "espanto": ["nossa", "caramba", "eita", "uau", "oxe", "vish", "meu deus", "serio", "verdade", "jura"],
    "concordancia": ["beleza", "boa", "entendi", "ok", "certo", "blz", "tranquilo", "de boa", "fechou", "pode crer", "massa"],
    "desculpa": ["desculpa", "perdao", "foi mal", "me desculpe", "desculpe", "sorry"],
    "triste": ["triste", "que pena", "poxa", "putz", "droga", "que ruim", "que chato"],
}

_DESPEDIDAS = ["tchau", "sair", "bye", "adeus", "ate mais", "ate logo", "flw", "falou"]


def _detectar_casual(texto_norm):
    for tipo, padroes in _CASUAL_PATTERNS.items():
        for p in padroes:
            if normalizar(p) in texto_norm:
                return tipo
    return None


def _eh_saudacao(texto_norm):
    for s in SAUDACOES:
        if _contem(normalizar(s), texto_norm):
            return True
    return False


def _eh_despedida(texto_norm):
    for d in _DESPEDIDAS:
        if _contem(normalizar(d), texto_norm):
            return True
    return False


# ── API pública ──

def parse(texto, nomes_alunos):
    """Converte texto do usuario em query estruturada.

    Returns:
        dict com "intent" e parametros extraidos.
    """
    texto_norm = normalizar(texto)

    if _eh_despedida(texto_norm):
        return {"intent": "despedida"}

    intencao = _detectar_intencao(texto_norm)

    if not intencao:
        casual = _detectar_casual(texto_norm)
        if casual:
            return {"intent": "casual", "tipo": casual}

        if _eh_saudacao(texto_norm):
            return {"intent": "saudacao"}

    query = {"intent": intencao or "nota_individual"}
    query["materia"] = extrair_materia(texto)
    query["aluno"] = extrair_aluno(texto, nomes_alunos)
    query["numero"] = extrair_numero(texto)
    query["top_n"] = extrair_top_n(texto)

    if intencao == "comparar":
        a1, a2 = extrair_dois_alunos(texto, nomes_alunos)
        query["alunos"] = [a1, a2]

    return query
