# EduScore Chat

Chatbot educacional de linha de comando para analise de desempenho escolar. O sistema interpreta perguntas em linguagem natural sobre notas de alunos e responde com dados, estatisticas e comparacoes.

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![JSON](https://img.shields.io/badge/JSON-000000?style=for-the-badge&logo=json&logoColor=white)

## Sobre o projeto

O EduScore Chat nasceu como um motor de recomendacao educacional e evoluiu para um sistema completo de analise de dados escolares. O foco esta em **arquitetura limpa** e **separacao de responsabilidades**, preparado para escalar com machine learning no futuro.

### Arquitetura

O sistema segue uma arquitetura em 4 camadas independentes:

```
Texto do usuario
      |
  [Parser]         -> converte texto em query estruturada (dict)
      |
  [Analytics]      -> calcula sobre dados puros (sem tocar texto)
      |
  [Responses]      -> formata resultado para exibicao (sem calcular)
      |
  [Chatbot]        -> orquestra o fluxo entre as camadas
```

| Camada | Arquivo | Responsabilidade |
|---|---|---|
| Data Layer | `data_layer.py` | Acesso ao JSON, busca de alunos e notas |
| Analytics Engine | `analytics.py` | Calculos puros: media, ranking, filtros, estatisticas |
| Intent Parser | `parser.py` | Linguagem natural -> dicts estruturados |
| Response Formatter | `responses.py` | Dados -> texto formatado para o usuario |
| Orchestrator | `chatbot.py` | Conecta parser, analytics e responses |

### Funcionalidades

**Consultas individuais**
- Nota de um aluno em uma materia
- Boletim completo com status de aprovacao
- Media geral do aluno
- Ponto forte e ponto fraco
- Situacao detalhada (aprovado/reprovado por materia)

**Analise da turma**
- Media da turma (geral ou por materia)
- Mediana
- Nota maxima e minima (com identificacao dos alunos)
- Ranking geral ou por materia
- Top N alunos
- Alunos acima/abaixo de um valor
- Aprovados e reprovados com percentual
- Melhor e pior aluno
- Materia mais facil e mais dificil
- Aluno mais regular e mais irregular (desvio padrao)
- Quem tirou 10 / quem zerou
- Estatisticas completas por materia
- Medias por materia com grafico de barras
- Resumo geral da turma (dashboard)

**Comparacao entre alunos**
- Tabela lado a lado com todas as materias
- Placar de vitorias e empates
- Comparacao de medias

**Conversa natural**
- Saudacoes, despedidas, agradecimentos
- Respostas a elogios, espanto, risadas
- Menu de ajuda com exemplos
- Suporte a Ollama (LLM local) como fallback de NLP

## Como usar

```bash
python main.py
```

Exemplos de perguntas:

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

## Estrutura do projeto

```
eduscore-chat/
  config.py          # configuracoes e constantes
  data_layer.py      # acesso aos dados (JSON)
  analytics.py       # motor de calculos
  parser.py          # interpretacao de linguagem natural
  responses.py       # formatacao de respostas
  chatbot.py         # orquestrador
  main.py            # ponto de entrada
  data/
    alunos.json      # base de dados dos alunos
```

## Tecnologias

- **Python 3** — sem dependencias externas para o core
- **JSON** — persistencia de dados
- **Regex** — parser de linguagem natural
- **Ollama** (opcional) — LLM local como fallback de NLP

## Proximos passos

- [ ] Recomendacoes personalizadas de estudo com base no desempenho
- [ ] Deteccao de alunos em risco com criterios configuráveis
- [ ] Historico de notas e analise de evolucao
- [ ] Interface web

## Contato

[![Gmail](https://img.shields.io/badge/Gmail-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:wfsahb@gmail.com)
[![GitHub](https://img.shields.io/badge/GitHub-100000?style=for-the-badge&logo=github&logoColor=white)](https://github.com/cauafdev)
