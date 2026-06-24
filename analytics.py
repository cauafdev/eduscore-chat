"""Analytics engine — pure calculations over student data.

Every function receives raw data (dicts/lists), never text.
Every function returns structured data (dicts/lists/tuples), never formatted strings.
"""


def _media(valores):
    if not valores:
        return None
    return round(sum(valores) / len(valores), 2)


def _mediana(valores):
    if not valores:
        return None
    s = sorted(valores)
    n = len(s)
    if n % 2 == 1:
        return s[n // 2]
    return round((s[n // 2 - 1] + s[n // 2]) / 2, 2)


def _desvio_padrao(valores):
    n = len(valores)
    if n < 2:
        return 0.0
    media = sum(valores) / n
    variancia = sum((x - media) ** 2 for x in valores) / n
    return round(variancia ** 0.5, 2)


def _media_aluno(dados_aluno):
    return _media(list(dados_aluno.values()))


# ── Consultas individuais ──

def media_aluno(alunos, nome):
    dados = alunos.get(nome)
    if dados is None:
        return None
    return _media_aluno(dados)


def situacao_aluno(alunos, nome, nota_corte=6):
    dados = alunos.get(nome)
    if dados is None:
        return None
    aprovadas = [(m, n) for m, n in dados.items() if n >= nota_corte]
    reprovadas = [(m, n) for m, n in dados.items() if n < nota_corte]
    return {
        "media": _media_aluno(dados),
        "aprovadas": sorted(aprovadas, key=lambda x: x[1], reverse=True),
        "reprovadas": sorted(reprovadas, key=lambda x: x[1]),
    }


def materia_forte(alunos, nome):
    dados = alunos.get(nome)
    if not dados:
        return None, None
    melhor = max(dados, key=dados.get)
    return melhor, dados[melhor]


def materia_fraca(alunos, nome):
    dados = alunos.get(nome)
    if not dados:
        return None, None
    pior = min(dados, key=dados.get)
    return pior, dados[pior]


# ── Turma: médias ──

def media_turma(alunos, materia=None):
    if materia:
        notas = [d[materia] for d in alunos.values() if materia in d]
        return _media(notas)
    todas = []
    for d in alunos.values():
        todas.extend(d.values())
    return _media(todas)


def mediana_turma(alunos, materia=None):
    if materia:
        notas = [d[materia] for d in alunos.values() if materia in d]
        return _mediana(notas)
    medias = [_media_aluno(d) for d in alunos.values()]
    return _mediana(medias)


def medias_por_materia(alunos, materias):
    resultado = []
    for materia in materias:
        notas = [d[materia] for d in alunos.values() if materia in d]
        resultado.append((materia, _media(notas)))
    resultado.sort(key=lambda x: x[1], reverse=True)
    return resultado


# ── Turma: extremos ──

def _extremo_materia(alunos, materia, fn):
    pares = [(nome, d[materia]) for nome, d in alunos.items() if materia in d]
    if not pares:
        return None, []
    valor = fn(n for _, n in pares)
    nomes = [nome for nome, n in pares if n == valor]
    return valor, nomes


def nota_maxima(alunos, materia=None):
    if materia:
        return _extremo_materia(alunos, materia, max)
    melhor = -1
    melhores = []
    for nome, dados in alunos.items():
        for mat, nota in dados.items():
            if nota > melhor:
                melhor = nota
                melhores = [(nome, mat)]
            elif nota == melhor:
                melhores.append((nome, mat))
    return melhor, melhores


def nota_minima(alunos, materia=None):
    if materia:
        return _extremo_materia(alunos, materia, min)
    pior = float("inf")
    piores = []
    for nome, dados in alunos.items():
        for mat, nota in dados.items():
            if nota < pior:
                pior = nota
                piores = [(nome, mat)]
            elif nota == pior:
                piores.append((nome, mat))
    return pior, piores


# ── Turma: ranking ──

def ranking(alunos, materia=None):
    if materia:
        pares = [(nome, d[materia]) for nome, d in alunos.items() if materia in d]
        pares.sort(key=lambda x: x[1], reverse=True)
        return pares
    medias = [(nome, _media_aluno(d)) for nome, d in alunos.items()]
    medias.sort(key=lambda x: x[1], reverse=True)
    return medias


def melhor_aluno(alunos):
    r = ranking(alunos)
    if not r:
        return None, []
    melhor = r[0][1]
    return melhor, [(n, m) for n, m in r if m == melhor]


def pior_aluno(alunos):
    r = ranking(alunos)
    if not r:
        return None, []
    pior = r[-1][1]
    return pior, [(n, m) for n, m in r if m == pior]


# ── Turma: filtros ──

def filtrar_alunos(alunos, limite, materia=None, modo="abaixo"):
    comparar = (lambda v: v < limite) if modo == "abaixo" else (lambda v: v >= limite)
    resultado = []
    for nome, dados in alunos.items():
        if materia:
            nota = dados.get(materia)
            if nota is not None and comparar(nota):
                resultado.append((nome, nota))
        else:
            med = _media_aluno(dados)
            if comparar(med):
                resultado.append((nome, med))
    ascendente = modo == "abaixo"
    resultado.sort(key=lambda x: x[1], reverse=not ascendente)
    return resultado


def alunos_com_nota(alunos, valor, materia=None):
    resultado = []
    for nome, dados in alunos.items():
        if materia:
            if dados.get(materia) == valor:
                resultado.append((nome, materia))
        else:
            for mat, nota in dados.items():
                if nota == valor:
                    resultado.append((nome, mat))
    return resultado


# ── Turma: regularidade ──

def regularidade_alunos(alunos):
    resultado = []
    for nome, dados in alunos.items():
        dp = _desvio_padrao(list(dados.values()))
        resultado.append((nome, dp))
    resultado.sort(key=lambda x: x[1])
    return resultado


# ── Turma: matérias ──

def materia_extremo(alunos, materias, modo="facil"):
    medias = {}
    for materia in materias:
        notas = [d[materia] for d in alunos.values() if materia in d]
        if notas:
            medias[materia] = _media(notas)
    if not medias:
        return None, None
    fn = max if modo == "facil" else min
    escolhida = fn(medias, key=medias.get)
    return escolhida, medias[escolhida]


# ── Comparação ──

def comparar_alunos(alunos, nome1, nome2):
    d1 = alunos.get(nome1)
    d2 = alunos.get(nome2)
    if d1 is None or d2 is None:
        return None
    por_materia = []
    for materia in d1:
        por_materia.append((materia, d1.get(materia, 0), d2.get(materia, 0)))
    return {
        "por_materia": por_materia,
        "media1": _media_aluno(d1),
        "media2": _media_aluno(d2),
    }


# ── Estatísticas completas ──

def estatisticas_materia(alunos, materia):
    notas = [d[materia] for d in alunos.values() if materia in d]
    if not notas:
        return None
    return {
        "media": _media(notas),
        "mediana": _mediana(notas),
        "maxima": max(notas),
        "minima": min(notas),
        "desvio_padrao": _desvio_padrao(notas),
        "aprovados": sum(1 for n in notas if n >= 6),
        "reprovados": sum(1 for n in notas if n < 6),
        "total": len(notas),
    }


def resumo_turma(alunos, materias):
    med_melhor, lista_melhor = melhor_aluno(alunos)
    med_pior, lista_pior = pior_aluno(alunos)
    facil, media_facil = materia_extremo(alunos, materias, "facil")
    dificil, media_dificil = materia_extremo(alunos, materias, "dificil")
    aprovados = filtrar_alunos(alunos, 6, modo="acima")
    reprovados = filtrar_alunos(alunos, 6, modo="abaixo")
    return {
        "total": len(alunos),
        "media_geral": media_turma(alunos),
        "mediana": mediana_turma(alunos),
        "melhor_aluno": (med_melhor, lista_melhor),
        "pior_aluno": (med_pior, lista_pior),
        "materia_facil": (facil, media_facil),
        "materia_dificil": (dificil, media_dificil),
        "aprovados": len(aprovados),
        "reprovados": len(reprovados),
    }
