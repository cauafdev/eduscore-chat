# EduScore Chat

Command-line educational chatbot for student performance analysis. The system interprets natural language questions about student grades and responds with data, statistics and comparisons.

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![JSON](https://img.shields.io/badge/JSON-000000?style=for-the-badge&logo=json&logoColor=white)

## About the project

EduScore Chat started as an educational recommendation engine and evolved into a complete student data analysis system. The focus is on **clean architecture** and **separation of concerns**, prepared to scale with machine learning in the future.

### Architecture

The system follows a 4-layer independent architecture:

```
User text
    |
[Parser]         -> converts text into structured query (dict)
    |
[Analytics]      -> calculates on raw data (no text handling)
    |
[Responses]      -> formats result for display (no calculations)
    |
[Chatbot]        -> orchestrates the flow between layers
```

| Layer | File | Responsibility |
|---|---|---|
| Data Layer | `data_layer.py` | JSON access, student and grade lookup |
| Analytics Engine | `analytics.py` | Pure calculations: average, ranking, filters, statistics |
| Intent Parser | `parser.py` | Natural language -> structured dicts |
| Response Formatter | `responses.py` | Data -> formatted text for the user |
| Orchestrator | `chatbot.py` | Connects parser, analytics and responses |

### Features

**Individual queries**
- Student grade in a subject
- Full report card with approval status
- Student overall average
- Strengths and weaknesses
- Detailed status (approved/failed by subject)

**Class analysis**
- Class average (overall or by subject)
- Median
- Maximum and minimum grade (with student identification)
- Overall or per-subject ranking
- Top N students
- Students above/below a value
- Approved and failed with percentage
- Best and worst student
- Easiest and hardest subject
- Most regular and most irregular student (standard deviation)
- Who scored 10 / who scored zero
- Complete statistics by subject
- Averages by subject with bar chart
- General class summary (dashboard)

**Student comparison**
- Side-by-side table with all subjects
- Win and tie scoreboard
- Average comparison

**Natural conversation**
- Greetings, farewells, thank-yous
- Responses to compliments, surprise, laughter
- Help menu with examples
- Ollama support (local LLM) as NLP fallback

## How to use

```bash
python main.py
```

Example questions:

```
Qual a nota da Julia Silva em matematica?
Qual a media da turma em redacao?
Quais alunos tiraram menos que 4 em ciencias da natureza?
Qual o ranking de matematica?
Compare Julia Silva com Maria Souza
Qual a materia mais dificil?
Resumo da turma
Estatisticas de matematica
Top 5 em redacao
Qual a situacao da Beatriz Santos?
```

## Project structure

```
eduscore-chat/
  config.py          # settings and constants
  data_layer.py      # data access (JSON)
  analytics.py       # calculation engine
  parser.py          # natural language interpretation
  responses.py       # response formatting
  chatbot.py         # orchestrator
  main.py            # entry point
  data/
    alunos.json      # student database
```

## Technologies

- **Python 3** — no external dependencies for the core
- **JSON** — data persistence
- **Regex** — natural language parser
- **Ollama** (optional) — local LLM as NLP fallback

## Next steps

- [ ] Personalized study recommendations based on performance
- [ ] At-risk student detection with configurable criteria
- [ ] Grade history and progress analysis
- [ ] Web interface

## Contact

[![Gmail](https://img.shields.io/badge/Gmail-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:wfsahb@gmail.com)
[![GitHub](https://img.shields.io/badge/GitHub-100000?style=for-the-badge&logo=github&logoColor=white)](https://github.com/cauafdev)
