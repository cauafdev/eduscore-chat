"""Response formatting — converts analytics results into user-facing text.

All display logic lives here. No calculations, no text parsing.
"""

import random


# ── Formatadores reutilizáveis ──

_MATERIAS_DISPLAY = {
    "matematica": "matematica",
    "ciencias_natureza": "ciencias da natureza",
    "ciencias_humanas": "ciencias humanas",
    "linguagens": "linguagens",
    "redacao": "redacao",
}


def fmt_nome(nome):
    return nome.title()


def fmt_materia(materia):
    return _MATERIAS_DISPLAY.get(materia, materia)


def _ctx_materia(materia):
    if materia:
        return f" em {fmt_materia(materia)}"
    return " (media geral)"


def _fmt_ranking_linha(posicao, nome, valor):
    medalha = " " if posicao > 3 else [" 1o.", " 2o.", " 3o."][posicao - 1]
    return f"  {medalha} {posicao}. {fmt_nome(nome)}: {valor}"


def _fmt_lista(itens, fn_linha):
    return "\n".join(fn_linha(item) for item in itens)


def _pct(parte, total):
    return round(parte / total * 100, 1)


# ── Templates de conversa casual ──

_CASUAL = {
    "saudacao": [
        "Ola! Que bom te ver por aqui! Como posso te ajudar hoje?",
        "Oi! Tudo bem? Estou pronta pra te ajudar com as notas da turma!",
        "Eae! Bora consultar umas notas? E so perguntar!",
        "Oi, oi! Bem-vindo(a) ao EduScore Chat! No que posso ajudar?",
        "Fala! Seja bem-vindo(a)! Estou aqui pra te ajudar com tudo sobre a turma!",
        "Opa! Que bom que voce veio! Bora explorar os dados da turma?",
    ],
    "despedida": [
        "Ate mais! Foi otimo te ajudar! Bons estudos!",
        "Tchau! Qualquer coisa, estou por aqui! Bons estudos!",
        "Ate a proxima! Espero ter ajudado! Se cuida!",
        "Falou! Bons estudos e ate mais!",
        "Ate logo! Foi um prazer! Volte sempre que precisar!",
        "Tchau, tchau! Arrasou nas perguntas! Bons estudos!",
    ],
    "tudo_bem": [
        "Tudo sim! E com voce? Espero que esteja tudo otimo! Como posso te ajudar hoje?",
        "Tudo otimo por aqui! E voce, como vai? Estou pronta pra te ajudar!",
        "Tudo maravilha! Bora consultar umas notas? Estou aqui pra isso!",
        "Tudo joia! E contigo? Me conta, no que posso te ajudar?",
        "Tudo certinho! Espero que voce tambem esteja bem! O que quer saber hoje?",
    ],
    "agradecimento": [
        "De nada! Foi um prazer ajudar! Se precisar de mais alguma coisa, e so chamar!",
        "Imagina! Estou aqui pra isso! Qualquer duvida, pode perguntar!",
        "Disponha! Fico feliz em ajudar! Bons estudos!",
        "Por nada! Se tiver mais alguma duvida, e so falar!",
        "Nao tem de que! Adoro ajudar! Manda mais perguntas ai!",
    ],
    "quem_e_voce": [
        (
            "Eu sou o EduScore Chat! Sou um assistente educacional e posso te ajudar com:\n"
            "  - Consultar notas individuais\n"
            "  - Calcular medias (da turma ou de um aluno)\n"
            "  - Fazer rankings e comparacoes\n"
            "  - Ver aprovados e reprovados\n"
            "  - Analisar estatisticas da turma\n"
            "  - E muito mais! E so perguntar!"
        ),
    ],
    "ajuda": [
        (
            "Claro! Aqui esta tudo que posso fazer por voce:\n\n"
            "  Notas e Boletim:\n"
            '    "Qual a nota da Julia em matematica?"\n'
            '    "Mostra o boletim do Rafael"\n'
            '    "Quais as notas da Maria Souza?"\n\n'
            "  Medias:\n"
            '    "Qual a media da turma?"\n'
            '    "Media da turma em redacao"\n'
            '    "Qual a media da Ana Oliveira?"\n\n'
            "  Rankings:\n"
            '    "Ranking de matematica"\n'
            '    "Ranking geral"\n'
            '    "Top 5 em ciencias da natureza"\n\n'
            "  Filtros:\n"
            '    "Quem tirou menos que 4 em redacao?"\n'
            '    "Alunos acima de 8 em matematica"\n'
            '    "Quem tirou 10?"\n'
            '    "Quem zerou?"\n\n'
            "  Aprovados/Reprovados:\n"
            '    "Quem esta aprovado em linguagens?"\n'
            '    "Quem reprovou em humanas?"\n\n'
            "  Analises:\n"
            '    "Qual o melhor aluno?"\n'
            '    "Qual o pior aluno?"\n'
            '    "Compare Julia Silva com Maria Souza"\n'
            '    "Qual a materia mais dificil?"\n'
            '    "Qual a materia mais facil?"\n'
            '    "Qual o ponto forte da Julia?"\n'
            '    "Qual o ponto fraco do Rafael?"\n'
            '    "Qual o aluno mais regular?"\n'
            '    "Qual a situacao da Beatriz?"\n'
            '    "Resumo da turma"\n'
            '    "Estatisticas de matematica"\n'
            '    "Qual a mediana em redacao?"'
        ),
    ],
    "elogio": [
        "Ahh, que fofo! Muito obrigada! Fico feliz que esteja gostando!",
        "Owwn, valeu! Voce tambem e demais! Vamos continuar?",
        "Obrigada! Isso me motiva a ajudar ainda mais!",
        "Que bom que gostou! Pergunta mais coisas, estou adorando ajudar!",
        "Ahhh, para! Voce vai me deixar sem graca! Haha, brincadeira, manda mais!",
    ],
    "como_funciona": [
        (
            "E bem simples! Voce me faz perguntas sobre as notas dos alunos e eu respondo!\n"
            "Pode perguntar sobre notas, medias, rankings, comparacoes, aprovados, reprovados...\n"
            'Tenta algo como: "Qual a nota da Julia Silva em matematica?" ou "Resumo da turma"\n'
            'Ou digita "ajuda" pra ver a lista completa do que posso fazer!'
        ),
    ],
    "risada": [
        "Hahaha! Que bom que esta se divertindo! No que mais posso ajudar?",
        "Kkkk! Bora continuar? Manda mais perguntas!",
        "Hehe! Adoro essa energia! O que quer saber agora?",
        "Kkk tambem estou me divertindo! Pergunta mais!",
    ],
    "espanto": [
        "Pois e! Interessante, ne? Quer saber mais alguma coisa?",
        "Surpreendente, ne? Se quiser explorar mais dados, e so pedir!",
        "Eu sei! Os dados sao bem curiosos! Quer ver mais?",
        "Ne?! Tem muita coisa legal pra descobrir nos dados da turma!",
    ],
    "concordancia": [
        "Otimo! Se quiser perguntar mais alguma coisa, estou aqui!",
        "Perfeito! Manda a proxima pergunta!",
        "Beleza! No que mais posso te ajudar?",
        "Fechou! Bora continuar?",
    ],
    "desculpa": [
        "Imagina, sem problemas! Como posso te ajudar?",
        "Relaxa, ta tudo certo! O que quer saber?",
        "De boa! Acontece! Estou aqui pra ajudar!",
    ],
    "triste": [
        "Ahh, nao fica assim! Posso te ajudar com alguma coisa pra melhorar?",
        "Poxa! Mas olha, se precisar de algo, estou aqui! Bora analisar umas notas?",
        "Eita! Espero que melhore! Enquanto isso, posso te ajudar com algo?",
    ],
}


def casual(tipo):
    respostas = _CASUAL.get(tipo, [])
    return random.choice(respostas) if respostas else None


# ── Erros padronizados ──

def erro_aluno_nao_encontrado():
    return "Nao consegui identificar o aluno. Pode repetir o nome completo?"


def erro_materia_nao_encontrada(materias_disponiveis):
    lista = ", ".join(fmt_materia(m) for m in materias_disponiveis)
    return f"Nao consegui identificar a materia. Materias disponiveis: {lista}."


def erro_nao_entendido():
    return (
        "Hmm, nao entendi muito bem sua pergunta.\n"
        "Posso te ajudar com varias coisas! Tenta algo como:\n"
        '  "Qual a nota da Julia Silva em matematica?"\n'
        '  "Qual a media da turma em redacao?"\n'
        '  "Compare Julia Silva com Maria Souza"\n'
        '  "Qual a materia mais dificil?"\n'
        '  "Resumo da turma"\n'
        '\nDigite "ajuda" pra ver tudo que posso fazer!'
    )


# ── Formatadores de resultado ──

def nota_individual(nome, materia, nota):
    return f"A nota de {fmt_nome(nome)} em {fmt_materia(materia)} e {nota}."


def media_turma(media, materia=None):
    if materia:
        return f"A media da turma em {fmt_materia(materia)} e {media}!"
    return f"A media geral da turma considerando todas as materias e {media}!"


def media_aluno(nome, media):
    return f"A media geral de {fmt_nome(nome)} e {media}!"


def nota_extremo(valor, detalhes, materia=None, modo="maxima"):
    label = "maior" if modo == "maxima" else "menor"
    if materia:
        nomes = ", ".join(fmt_nome(n) for n in detalhes)
        plural = "pertence aos alunos" if len(detalhes) > 1 else "pertence a"
        return f"A {label} nota em {fmt_materia(materia)} e {valor}, e {plural}: {nomes}!"
    desc = ", ".join(
        f"{fmt_nome(n)} em {fmt_materia(m)}" for n, m in detalhes
    )
    return f"A {label} nota da turma e {valor}! Quem tirou: {desc}."


def lista_filtrada(resultado, limite, materia=None, modo="abaixo"):
    ctx = _ctx_materia(materia)
    label = "abaixo" if modo == "abaixo" else "acima"
    if not resultado:
        if modo == "abaixo":
            return f"Nenhum aluno tirou abaixo de {limite}{ctx}. Otima noticia!"
        return f"Nenhum aluno tirou acima de {limite}{ctx}."
    linhas = [f"Alunos com nota {label} de {limite}{ctx}:"]
    for nome, nota in resultado:
        linhas.append(f"  - {fmt_nome(nome)}: {nota}")
    linhas.append(f"\nTotal: {len(resultado)} aluno(s).")
    return "\n".join(linhas)


def ranking_fmt(dados, materia=None):
    if materia:
        titulo = f"Ranking da turma em {fmt_materia(materia)}:"
    else:
        titulo = "Ranking geral da turma (por media):"
    linhas = [titulo]
    for i, (nome, valor) in enumerate(dados, 1):
        linhas.append(_fmt_ranking_linha(i, nome, valor))
    return "\n".join(linhas)


def melhor_pior_aluno(media, lista, modo="melhor"):
    nomes = ", ".join(fmt_nome(n) for n, _ in lista)
    if modo == "melhor":
        if len(lista) == 1:
            return f"O melhor aluno da turma e {nomes} com media {media}! Parabens!"
        return f"Os melhores alunos da turma sao: {nomes}, todos com media {media}! Parabens!"
    if len(lista) == 1:
        return f"O aluno com menor media e {nomes} com {media}. Bora estudar mais!"
    return f"Os alunos com menor media sao: {nomes}, todos com {media}. Bora estudar mais!"


def aprovados_reprovados(resultado, total, materia=None, modo="aprovados"):
    ctx = _ctx_materia(materia)
    if modo == "aprovados":
        if not resultado:
            return "Nenhum aluno aprovado com a nota de corte 6. Eita!"
        linhas = [f"Alunos aprovados (nota >= 6){ctx}:"]
        for nome, nota in resultado:
            linhas.append(f"  - {fmt_nome(nome)}: {nota}")
        pct = _pct(len(resultado), total)
        linhas.append(f"\nTotal: {len(resultado)}/{total} aluno(s) aprovado(s) ({pct}%)!")
    else:
        if not resultado:
            ctx2 = f" em {fmt_materia(materia)}" if materia else ""
            return f"Nenhum aluno reprovado{ctx2}! Toda a turma arrasou!"
        linhas = [f"Alunos reprovados (nota < 6){ctx}:"]
        for nome, nota in resultado:
            linhas.append(f"  - {fmt_nome(nome)}: {nota}")
        pct = _pct(len(resultado), total)
        linhas.append(f"\nTotal: {len(resultado)}/{total} aluno(s) reprovado(s) ({pct}%).")
    return "\n".join(linhas)


def contar_alunos(total):
    return f"A turma tem {total} alunos no total!"


def listar_alunos(nomes):
    ordenados = sorted(fmt_nome(n) for n in nomes)
    linhas = [f"Alunos da turma ({len(ordenados)}):"]
    for nome in ordenados:
        linhas.append(f"  - {nome}")
    return "\n".join(linhas)


def listar_materias(materias):
    linhas = ["Materias disponiveis:"]
    for m in materias:
        linhas.append(f"  - {fmt_materia(m).title()}")
    return "\n".join(linhas)


def boletim(nome, notas, media):
    linhas = [f"Boletim de {fmt_nome(nome)}:"]
    for materia, nota in notas.items():
        status = "Aprovado(a)" if nota >= 6 else "Reprovado(a)"
        linhas.append(f"  - {fmt_materia(materia).title()}: {nota} ({status})")
    linhas.append(f"\n  Media geral: {media}")
    situacao = "APROVADO(A)" if media >= 6 else "EM RECUPERACAO"
    linhas.append(f"  Situacao: {situacao}")
    return "\n".join(linhas)


def comparacao(nome1, nome2, dados):
    n1 = fmt_nome(nome1)
    n2 = fmt_nome(nome2)
    m1 = dados["media1"]
    m2 = dados["media2"]
    linhas = [f"Comparacao: {n1} vs {n2}"]
    linhas.append(f"{'Materia':<25} {n1:>12} {n2:>12}  Vantagem")
    linhas.append("  " + "-" * 65)
    v1 = v2 = empates = 0
    for materia, nota1, nota2 in dados["por_materia"]:
        mat_fmt = fmt_materia(materia).title()
        if nota1 > nota2:
            vantagem = f"<< {n1}"
            v1 += 1
        elif nota2 > nota1:
            vantagem = f"{n2} >>"
            v2 += 1
        else:
            vantagem = "Empate"
            empates += 1
        linhas.append(f"  {mat_fmt:<23} {nota1:>12} {nota2:>12}  {vantagem}")
    linhas.append("  " + "-" * 65)
    linhas.append(f"  {'Media':<23} {m1:>12} {m2:>12}")
    linhas.append("")
    linhas.append(f"  Placar: {n1} {v1} x {v2} {n2} ({empates} empate(s))")
    if m1 > m2:
        linhas.append(f"  No geral, {n1} esta na frente com media {m1} contra {m2}!")
    elif m2 > m1:
        linhas.append(f"  No geral, {n2} esta na frente com media {m2} contra {m1}!")
    else:
        linhas.append(f"  Estao empatados com media {m1}! Disputa acirrada!")
    return "\n".join(linhas)


def materia_extremo_fmt(materia, media, modo="facil"):
    mat = fmt_materia(materia).title()
    if modo == "facil":
        return (
            f"A materia mais facil da turma e {mat} com media {media}!\n"
            "E onde a turma se sai melhor no geral."
        )
    return (
        f"A materia mais dificil da turma e {mat} com media {media}.\n"
        "E onde a turma mais precisa de reforco!"
    )


def mediana_fmt(valor, materia=None):
    if materia:
        return f"A mediana da turma em {fmt_materia(materia)} e {valor}!"
    return f"A mediana geral da turma (por media dos alunos) e {valor}!"


def regularidade(nome, dp, media, modo="regular"):
    n = fmt_nome(nome)
    if modo == "regular":
        return (
            f"O aluno mais regular da turma e {n}!\n"
            f"Desvio padrao: {dp} (quanto menor, mais regular)\n"
            f"Media: {media}\n"
            "Isso significa que as notas dele(a) sao bem equilibradas entre as materias!"
        )
    return (
        f"O aluno mais irregular da turma e {n}!\n"
        f"Desvio padrao: {dp} (quanto maior, mais irregular)\n"
        f"Media: {media}"
    )


def ponto_forte_fraco(nome, materia, nota, modo="forte"):
    n = fmt_nome(nome)
    m = fmt_materia(materia)
    if modo == "forte":
        return f"O ponto forte de {n} e {m} com nota {nota}! Arrasou!"
    return (
        f"O ponto fraco de {n} e {m} com nota {nota}.\n"
        "Mas com dedicacao da pra melhorar! Bora estudar!"
    )


def situacao_fmt(nome, dados):
    n = fmt_nome(nome)
    aprovadas = dados["aprovadas"]
    reprovadas = dados["reprovadas"]
    med = dados["media"]
    total = len(aprovadas) + len(reprovadas)
    linhas = [f"Situacao de {n}:"]
    linhas.append(f"  Media geral: {med}")
    linhas.append(f"  Aprovado(a) em {len(aprovadas)}/{total} materias")
    if aprovadas:
        linhas.append("\n  Aprovado(a):")
        for mat, nota in aprovadas:
            linhas.append(f"    - {fmt_materia(mat).title()}: {nota}")
    if reprovadas:
        linhas.append("\n  Reprovado(a):")
        for mat, nota in reprovadas:
            linhas.append(f"    - {fmt_materia(mat).title()}: {nota}")
    if not reprovadas:
        linhas.append(f"\n  {n} esta voando! Aprovado(a) em tudo!")
    elif len(reprovadas) >= 3:
        linhas.append(f"\n  {n} precisa de bastante reforco. Bora focar!")
    else:
        linhas.append(f"\n  {n} so precisa melhorar em algumas materias. Da pra recuperar!")
    return "\n".join(linhas)


def quem_tirou(resultado, valor):
    label = str(valor) if valor != 0 else "zero"
    if not resultado:
        if valor == 0:
            return "Ninguem zerou na turma! Otima noticia!"
        return f"Ninguem tirou {label} na turma. Mas quem sabe na proxima!"
    linhas = [f"Quem tirou {label} na turma:"]
    for nome, materia in resultado:
        linhas.append(f"  - {fmt_nome(nome)} em {fmt_materia(materia)}")
    linhas.append(f"\nTotal: {len(resultado)} nota(s) {label}!")
    return "\n".join(linhas)


def top_n(resultado, n, materia=None):
    ctx = _ctx_materia(materia)
    linhas = [f"Top {n} alunos{ctx}:"]
    for i, (nome, valor) in enumerate(resultado, 1):
        linhas.append(_fmt_ranking_linha(i, nome, valor))
    return "\n".join(linhas)


def resumo_fmt(dados):
    total = dados["total"]
    med_melhor, lista_melhor = dados["melhor_aluno"]
    med_pior, lista_pior = dados["pior_aluno"]
    facil_mat, facil_med = dados["materia_facil"]
    dif_mat, dif_med = dados["materia_dificil"]
    nomes_melhor = ", ".join(fmt_nome(n) for n, _ in lista_melhor)
    nomes_pior = ", ".join(fmt_nome(n) for n, _ in lista_pior)
    linhas = [
        "=== RESUMO DA TURMA ===",
        "",
        f"  Total de alunos: {total}",
        f"  Media geral: {dados['media_geral']}",
        f"  Mediana: {dados['mediana']}",
        "",
        f"  Melhor(es) aluno(s): {nomes_melhor} (media {med_melhor})",
        f"  Aluno(s) com menor media: {nomes_pior} (media {med_pior})",
        "",
        f"  Materia mais facil: {fmt_materia(facil_mat).title()} (media {facil_med})",
        f"  Materia mais dificil: {fmt_materia(dif_mat).title()} (media {dif_med})",
        "",
        f"  Aprovados (media >= 6): {dados['aprovados']}/{total} ({_pct(dados['aprovados'], total)}%)",
        f"  Reprovados (media < 6): {dados['reprovados']}/{total} ({_pct(dados['reprovados'], total)}%)",
        "",
        "========================",
        "",
        "Quer explorar algum detalhe? E so perguntar!",
    ]
    return "\n".join(linhas)


def estatisticas_fmt(materia, stats):
    mat = fmt_materia(materia).title()
    titulo = f"=== Estatisticas de {mat} ==="
    t = stats["total"]
    linhas = [
        titulo, "",
        f"  Media: {stats['media']}",
        f"  Mediana: {stats['mediana']}",
        f"  Nota maxima: {stats['maxima']}",
        f"  Nota minima: {stats['minima']}",
        f"  Desvio padrao: {stats['desvio_padrao']}",
        "",
        f"  Aprovados: {stats['aprovados']}/{t} ({_pct(stats['aprovados'], t)}%)",
        f"  Reprovados: {stats['reprovados']}/{t} ({_pct(stats['reprovados'], t)}%)",
        "",
        "=" * len(titulo),
    ]
    return "\n".join(linhas)


def medias_materias_fmt(resultado):
    linhas = ["Media da turma por materia (da maior pra menor):"]
    for materia, media in resultado:
        mat = fmt_materia(materia).title()
        barra = "#" * int(media)
        linhas.append(f"  {mat:<25} {media:>5}  {barra}")
    return "\n".join(linhas)
