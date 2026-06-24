"""Chatbot orchestrator — routes parsed intents to analytics and formats responses.

No text parsing, no calculations, no hardcoded response strings.
"""

import json
import urllib.request
import urllib.error

from config import OLLAMA_URL, OLLAMA_MODEL
from data_layer import DataLayer
import analytics as an
import parser as ps
import responses as rsp


class Chatbot:
    def __init__(self):
        self._data = DataLayer()
        self._nomes = self._data.nomes_alunos()
        self._materias = self._data.nomes_materias()
        self.usar_ollama = self._verificar_ollama()

        self._handlers = {
            "media_turma":     self._h_media_turma,
            "media_aluno":     self._h_media_aluno,
            "nota_maxima":     self._h_nota_extremo,
            "nota_minima":     self._h_nota_extremo,
            "abaixo_de":       self._h_filtro,
            "acima_de":        self._h_filtro,
            "ranking":         self._h_ranking,
            "melhor_aluno":    self._h_melhor_pior,
            "pior_aluno":      self._h_melhor_pior,
            "aprovados":       self._h_aprovados_reprovados,
            "reprovados":      self._h_aprovados_reprovados,
            "contar_alunos":   self._h_contar,
            "listar_alunos":   self._h_listar_alunos,
            "listar_materias": self._h_listar_materias,
            "notas_aluno":     self._h_boletim,
            "comparar":        self._h_comparar,
            "materia_facil":   self._h_materia_extremo,
            "materia_dificil": self._h_materia_extremo,
            "mediana":         self._h_mediana,
            "aluno_regular":   self._h_regularidade,
            "aluno_irregular": self._h_regularidade,
            "ponto_forte":     self._h_ponto,
            "ponto_fraco":     self._h_ponto,
            "situacao":        self._h_situacao,
            "quem_tirou_10":   self._h_quem_tirou,
            "quem_zerou":      self._h_quem_tirou,
            "top_n":           self._h_top_n,
            "resumo":          self._h_resumo,
            "estatisticas":    self._h_estatisticas,
            "medias_materias": self._h_medias_materias,
        }

    # ── Ollama (fallback NLP) ──

    def _verificar_ollama(self):
        try:
            req = urllib.request.Request("http://localhost:11434/api/tags")
            with urllib.request.urlopen(req, timeout=3):
                return True
        except (urllib.error.URLError, OSError):
            return False

    def _consultar_ollama(self, texto):
        nomes_str = ", ".join(self._nomes)
        materias_str = ", ".join(self._materias)
        prompt = (
            "Voce e um assistente que extrai informacoes de perguntas sobre notas de alunos.\n"
            f"Alunos disponiveis: {nomes_str}\n"
            f"Materias disponiveis: {materias_str}\n\n"
            f'Pergunta do usuario: "{texto}"\n\n'
            "Responda APENAS em formato JSON com as chaves: aluno, materia.\n"
            "Se nao identificar, use null.\n"
            "Responda somente o JSON, sem texto adicional."
        )
        payload = json.dumps({
            "model": OLLAMA_MODEL, "prompt": prompt, "stream": False,
        }).encode("utf-8")
        req = urllib.request.Request(
            OLLAMA_URL, data=payload,
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                raw = body.get("response", "").strip()
                inicio = raw.find("{")
                fim = raw.rfind("}") + 1
                if inicio == -1 or fim == 0:
                    return None, None
                dados = json.loads(raw[inicio:fim])
                return dados.get("aluno"), dados.get("materia")
        except (urllib.error.URLError, OSError, json.JSONDecodeError, ValueError):
            return None, None

    # ── Handlers (analytics → response) ──

    def _h_media_turma(self, q):
        media = an.media_turma(self._data.alunos, q["materia"])
        return rsp.media_turma(media, q["materia"])

    def _h_media_aluno(self, q):
        if not q["aluno"]:
            return rsp.erro_aluno_nao_encontrado()
        media = an.media_aluno(self._data.alunos, q["aluno"])
        return rsp.media_aluno(q["aluno"], media)

    def _h_nota_extremo(self, q):
        modo = "maxima" if q["intent"] == "nota_maxima" else "minima"
        fn = an.nota_maxima if modo == "maxima" else an.nota_minima
        valor, detalhes = fn(self._data.alunos, q["materia"])
        return rsp.nota_extremo(valor, detalhes, q["materia"], modo)

    def _h_filtro(self, q):
        if q["numero"] is None:
            modo = q["intent"].replace("_de", "")
            exemplo = "menos que 5" if modo == "abaixo" else "mais que 7"
            return f'Nao entendi o valor. Tenta assim: "Quais alunos tiraram {exemplo} em matematica?"'
        modo = "abaixo" if q["intent"] == "abaixo_de" else "acima"
        resultado = an.filtrar_alunos(self._data.alunos, q["numero"], q["materia"], modo)
        return rsp.lista_filtrada(resultado, q["numero"], q["materia"], modo)

    def _h_ranking(self, q):
        dados = an.ranking(self._data.alunos, q["materia"])
        return rsp.ranking_fmt(dados, q["materia"])

    def _h_melhor_pior(self, q):
        modo = "melhor" if q["intent"] == "melhor_aluno" else "pior"
        fn = an.melhor_aluno if modo == "melhor" else an.pior_aluno
        media, lista = fn(self._data.alunos)
        return rsp.melhor_pior_aluno(media, lista, modo)

    def _h_aprovados_reprovados(self, q):
        modo_filtro = "acima" if q["intent"] == "aprovados" else "abaixo"
        resultado = an.filtrar_alunos(self._data.alunos, 6, q["materia"], modo_filtro)
        total = self._data.total_alunos()
        modo_rsp = "aprovados" if q["intent"] == "aprovados" else "reprovados"
        return rsp.aprovados_reprovados(resultado, total, q["materia"], modo_rsp)

    def _h_contar(self, _q):
        return rsp.contar_alunos(self._data.total_alunos())

    def _h_listar_alunos(self, _q):
        return rsp.listar_alunos(self._nomes)

    def _h_listar_materias(self, _q):
        return rsp.listar_materias(self._materias)

    def _h_boletim(self, q):
        if not q["aluno"]:
            return rsp.erro_aluno_nao_encontrado()
        notas = self._data.notas_aluno(q["aluno"])
        if notas is None:
            return rsp.erro_aluno_nao_encontrado()
        media = an.media_aluno(self._data.alunos, q["aluno"])
        return rsp.boletim(q["aluno"], notas, media)

    def _h_comparar(self, q):
        a1, a2 = q.get("alunos", [None, None])
        if not a1 or not a2:
            return (
                "Para comparar, preciso de dois nomes completos!\n"
                'Tenta assim: "Compare Julia Silva com Maria Souza"'
            )
        dados = an.comparar_alunos(self._data.alunos, a1, a2)
        if dados is None:
            return "Nao encontrei um dos alunos no banco de dados."
        return rsp.comparacao(a1, a2, dados)

    def _h_materia_extremo(self, q):
        modo = "facil" if q["intent"] == "materia_facil" else "dificil"
        materia, media = an.materia_extremo(self._data.alunos, self._materias, modo)
        return rsp.materia_extremo_fmt(materia, media, modo)

    def _h_mediana(self, q):
        valor = an.mediana_turma(self._data.alunos, q["materia"])
        return rsp.mediana_fmt(valor, q["materia"])

    def _h_regularidade(self, q):
        dados = an.regularidade_alunos(self._data.alunos)
        if q["intent"] == "aluno_regular":
            nome, dp = dados[0]
            modo = "regular"
        else:
            nome, dp = dados[-1]
            modo = "irregular"
        media = an.media_aluno(self._data.alunos, nome)
        texto = rsp.regularidade(nome, dp, media, modo)
        if modo == "irregular":
            forte, nota_forte = an.materia_forte(self._data.alunos, nome)
            fraca, nota_fraca = an.materia_fraca(self._data.alunos, nome)
            texto += (
                f"\nVai super bem em {rsp.fmt_materia(forte)} ({nota_forte}) "
                f"mas tem dificuldade em {rsp.fmt_materia(fraca)} ({nota_fraca})."
            )
        return texto

    def _h_ponto(self, q):
        if not q["aluno"]:
            return rsp.erro_aluno_nao_encontrado()
        modo = "forte" if q["intent"] == "ponto_forte" else "fraco"
        fn = an.materia_forte if modo == "forte" else an.materia_fraca
        materia, nota = fn(self._data.alunos, q["aluno"])
        return rsp.ponto_forte_fraco(q["aluno"], materia, nota, modo)

    def _h_situacao(self, q):
        if not q["aluno"]:
            return rsp.erro_aluno_nao_encontrado()
        dados = an.situacao_aluno(self._data.alunos, q["aluno"])
        if dados is None:
            return rsp.erro_aluno_nao_encontrado()
        return rsp.situacao_fmt(q["aluno"], dados)

    def _h_quem_tirou(self, q):
        valor = 10 if q["intent"] == "quem_tirou_10" else 0
        resultado = an.alunos_com_nota(self._data.alunos, valor, q["materia"])
        return rsp.quem_tirou(resultado, valor)

    def _h_top_n(self, q):
        n = q["top_n"] or 5
        dados = an.ranking(self._data.alunos, q["materia"])[:n]
        return rsp.top_n(dados, n, q["materia"])

    def _h_resumo(self, _q):
        dados = an.resumo_turma(self._data.alunos, self._materias)
        return rsp.resumo_fmt(dados)

    def _h_estatisticas(self, q):
        if not q["materia"]:
            return (
                "Para ver estatisticas, me diz de qual materia!\n"
                'Exemplo: "Estatisticas de matematica"'
            )
        stats = an.estatisticas_materia(self._data.alunos, q["materia"])
        if stats is None:
            return "Nao encontrei dados dessa materia."
        return rsp.estatisticas_fmt(q["materia"], stats)

    def _h_medias_materias(self, _q):
        dados = an.medias_por_materia(self._data.alunos, self._materias)
        return rsp.medias_materias_fmt(dados)

    # ── Entry point ──

    def processar(self, texto):
        query = ps.parse(texto, self._nomes)
        intent = query["intent"]

        if intent == "despedida":
            return rsp.casual("despedida")

        if intent == "casual":
            return rsp.casual(query["tipo"])

        if intent == "saudacao":
            return rsp.casual("saudacao")

        handler = self._handlers.get(intent)
        if handler:
            return handler(query)

        aluno = query.get("aluno")
        materia = query.get("materia")

        if (aluno is None or materia is None) and self.usar_ollama:
            a_ol, m_ol = self._consultar_ollama(texto)
            if aluno is None and a_ol:
                aluno = a_ol
            if materia is None and m_ol:
                materia = m_ol

        if aluno is None and materia is None:
            return rsp.erro_nao_entendido()
        if aluno is None:
            return rsp.erro_aluno_nao_encontrado()
        if materia is None:
            return rsp.erro_materia_nao_encontrada(self._materias)

        nota = self._data.nota(aluno, materia)
        if nota is None:
            return rsp.erro_aluno_nao_encontrado()
        return rsp.nota_individual(aluno, materia, nota)
