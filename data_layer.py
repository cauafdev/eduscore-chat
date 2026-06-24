import json
from config import DATA_PATH


class DataLayer:
    def __init__(self):
        self._alunos = self._carregar()

    def _carregar(self):
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            return json.load(f)["alunos"]

    @property
    def alunos(self):
        return self._alunos

    def nomes_alunos(self):
        return list(self._alunos.keys())

    def nomes_materias(self):
        for dados in self._alunos.values():
            return list(dados.keys())
        return []

    def notas_aluno(self, nome):
        return self._alunos.get(nome)

    def nota(self, nome, materia):
        dados = self._alunos.get(nome)
        if dados is None:
            return None
        return dados.get(materia)

    def notas_materia(self, materia):
        return [
            (nome, dados[materia])
            for nome, dados in self._alunos.items()
            if materia in dados
        ]

    def total_alunos(self):
        return len(self._alunos)
