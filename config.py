import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "alunos.json")

OLLAMA_MODEL = "llama3"
OLLAMA_URL = "http://localhost:11434/api/generate"

SAUDACOES = [
    "oi", "olá", "ola", "hey", "eae", "e aí", "e ai",
    "bom dia", "boa tarde", "boa noite", "hello", "hi",
    "fala", "salve", "tudo bem", "como vai",
]

ALIASES_MATERIAS = {
    "matematica": "matematica",
    "matemática": "matematica",
    "mat": "matematica",
    "ciencias da natureza": "ciencias_natureza",
    "ciências da natureza": "ciencias_natureza",
    "ciencias natureza": "ciencias_natureza",
    "ciências natureza": "ciencias_natureza",
    "natureza": "ciencias_natureza",
    "ciencias humanas": "ciencias_humanas",
    "ciências humanas": "ciencias_humanas",
    "humanas": "ciencias_humanas",
    "linguagens": "linguagens",
    "linguagem": "linguagens",
    "lingua": "linguagens",
    "língua": "linguagens",
    "redacao": "redacao",
    "redação": "redacao",
    "historia": "ciencias_humanas",
    "história": "ciencias_humanas",
    "fisica": "ciencias_natureza",
    "física": "ciencias_natureza",
    "biologia": "ciencias_natureza",
    "geografia": "ciencias_humanas",
    "portugues": "linguagens",
    "português": "linguagens",
}
