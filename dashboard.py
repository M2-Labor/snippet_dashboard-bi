"""Dashboard BI mínimo: SQLite + agregações SQL + HTML standalone.

Carrega vendas, calcula indicadores por região e por mês via SQL e gera um
dashboard HTML com gráfico de barras em SVG inline (sem dependências).
"""

from __future__ import annotations

import html
import sqlite3
from collections.abc import Iterable
from typing import Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS vendas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mes TEXT NOT NULL,
    regiao TEXT NOT NULL,
    receita REAL NOT NULL,
    custo REAL NOT NULL
);
"""


def criar_banco(caminho: str = ":memory:") -> sqlite3.Connection:
    """Cria a conexão e garante o schema de vendas.

    Args:
        caminho: Caminho do arquivo ou ``":memory:"``.

    Returns:
        Conexão com ``row_factory`` por nome.
    """
    conn = sqlite3.connect(caminho)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def inserir_vendas(conn: sqlite3.Connection, registros: Iterable[dict[str, Any]]) -> int:
    """Insere registros de venda.

    Args:
        conn: Conexão aberta.
        registros: Dicionários com ``mes``, ``regiao``, ``receita`` e ``custo``.

    Returns:
        Quantidade de registros inseridos.
    """
    linhas = [
        (str(r["mes"]), str(r["regiao"]), float(r["receita"]), float(r["custo"]))
        for r in registros
    ]
    conn.executemany(
        "INSERT INTO vendas (mes, regiao, receita, custo) VALUES (?, ?, ?, ?)", linhas
    )
    conn.commit()
    return len(linhas)


def resumo_por_regiao(conn: sqlite3.Connection) -> list[dict[str, float | str]]:
    """Agrega receita, custo e lucro por região.

    Args:
        conn: Conexão aberta.

    Returns:
        Lista ordenada por receita decrescente.
    """
    linhas = conn.execute(
        "SELECT regiao, "
        "ROUND(SUM(receita), 2) AS receita, "
        "ROUND(SUM(custo), 2) AS custo, "
        "ROUND(SUM(receita - custo), 2) AS lucro "
        "FROM vendas GROUP BY regiao ORDER BY receita DESC"
    )
    return [
        {
            "regiao": str(linha["regiao"]),
            "receita": float(linha["receita"]),
            "custo": float(linha["custo"]),
            "lucro": float(linha["lucro"]),
        }
        for linha in linhas
    ]


def serie_mensal(conn: sqlite3.Connection) -> list[dict[str, float | str]]:
    """Soma receita por mês em ordem cronológica.

    Args:
        conn: Conexão aberta.

    Returns:
        Lista de ``{"mes": ..., "receita": ...}``.
    """
    linhas = conn.execute(
        "SELECT mes, ROUND(SUM(receita), 2) AS receita "
        "FROM vendas GROUP BY mes ORDER BY mes"
    )
    return [{"mes": str(linha["mes"]), "receita": float(linha["receita"])} for linha in linhas]


def gerar_html(titulo: str, linhas: Iterable[dict[str, float | str]]) -> str:
    """Gera um HTML standalone com barras proporcionais à receita.

    Args:
        titulo: Título do dashboard.
        linhas: Saída de :func:`resumo_por_regiao` (campo ``receita``).

    Returns:
        Documento HTML com SVG inline e escape de conteúdo.
    """
    dados = list(linhas)
    maximo = max((float(d["receita"]) for d in dados), default=1.0) or 1.0
    barras: list[str] = []
    for i, d in enumerate(dados):
        largura = 320 * float(d["receita"]) / maximo
        y = 20 + i * 34
        rotulo = html.escape(str(d["regiao"]))
        valor = html.escape(f"{float(d['receita']):.2f}")
        barras.append(
            f'<rect x="90" y="{y}" width="{largura:.1f}" height="22" fill="currentColor"/>'
            f'<text x="4" y="{y + 16}" font-size="13">{rotulo}</text>'
            f'<text x="{96 + largura:.1f}" y="{y + 16}" font-size="12">{valor}</text>'
        )
    altura = max(60, 20 + len(dados) * 34 + 20)
    conteudo = "".join(barras)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" role="img" '
        f'viewBox="0 0 520 {altura}" width="520">{conteudo}</svg>'
    )
    return (
        "<!doctype html><html lang=\"pt-BR\"><head><meta charset=\"utf-8\">"
        f"<title>{html.escape(titulo)}</title></head>"
        f"<body><h1>{html.escape(titulo)}</h1>{svg}</body></html>"
    )
