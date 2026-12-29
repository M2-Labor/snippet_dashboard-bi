# dashboard-bi

![Banner](assets/banner.svg)

[![CI](https://github.com/M2-Labor/snippet_dashboard-bi/actions/workflows/ci.yml/badge.svg)](https://github.com/M2-Labor/snippet_dashboard-bi/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE) ![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![Tests](https://img.shields.io/badge/tests-8%20passed-brightgreen)

Dashboard BI mínimo: SQLite + agregações SQL + HTML standalone com SVG inline.
Cobre "SQL, modelagem de dados, dashboards e integrações com BI". Stdlib only.

## Como rodar

```bash
python run.py
```

Testes:

```bash
python -m pytest -q --cov=dashboard --cov-report=term
```

## O que prova

- Schema relacional + carga de dados
- **Consultas SQL agregadas** (GROUP BY, SUM, cálculo de lucro, ordenação)
- Série mensal ordenada cronologicamente
- **Dashboard HTML standalone** com barras SVG proporcionais, sem JS/externos
- Escape de HTML (evita XSS em rótulos); 8 testes offline

## Output real

```text
$ python run.py
por regiao: [{'regiao': 'Capital', 'receita': 32000.0, 'custo': 19000.0, 'lucro': 13000.0}, {'regiao': 'Litoral', 'receita': 30000.0, 'custo': 19000.0, 'lucro': 11000.0}]
serie mensal: [{'mes': '2026-10', 'receita': 27000.0}, {'mes': '2026-11', 'receita': 35000.0}]
html: 576 bytes
```

## Limitação

Sem conexão a Power BI/ERP; dashboard é estático. Próximo passo: exportar
CSV para Power BI e adicionar filtros por período.

## Estrutura

```text
dashboard.py     # SQLite + agregações + HTML/SVG
run.py           # demo offline
test_dashboard.py
```
