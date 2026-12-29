"""Testes offline do dashboard BI (SQLite + HTML)."""

from __future__ import annotations

import pytest

from dashboard import criar_banco, gerar_html, inserir_vendas, resumo_por_regiao, serie_mensal

VENDAS = [
    {"mes": "2026-10", "regiao": "Litoral", "receita": 100.0, "custo": 60.0},
    {"mes": "2026-10", "regiao": "Capital", "receita": 200.0, "custo": 120.0},
    {"mes": "2026-11", "regiao": "Litoral", "receita": 50.0, "custo": 20.0},
]


@pytest.fixture
def conn():
    """Conexão in-memory com as vendas de exemplo."""
    conexao = criar_banco()
    inserir_vendas(conexao, VENDAS)
    yield conexao
    conexao.close()


def test_inserir_vendas_conta_registros() -> None:
    """Inserção retorna a quantidade de linhas."""
    conn = criar_banco()
    try:
        assert inserir_vendas(conn, VENDAS) == 3
    finally:
        conn.close()


def test_resumo_por_regiao_ordenado_por_receita(conn) -> None:
    """Região com maior receita vem primeiro."""
    resumo = resumo_por_regiao(conn)
    assert [r["regiao"] for r in resumo] == ["Capital", "Litoral"]
    assert resumo[0]["receita"] == 200.0
    assert resumo[0]["lucro"] == 80.0


def test_resumo_lucro_soma(conn) -> None:
    """Litoral: receita 150, custo 80, lucro 70."""
    litoral = next(r for r in resumo_por_regiao(conn) if r["regiao"] == "Litoral")
    assert litoral == {"regiao": "Litoral", "receita": 150.0, "custo": 80.0, "lucro": 70.0}


def test_serie_mensal_ordenada(conn) -> None:
    """Série mensal soma receita e ordena por mês."""
    serie = serie_mensal(conn)
    assert serie == [
        {"mes": "2026-10", "receita": 300.0},
        {"mes": "2026-11", "receita": 50.0},
    ]


def test_banco_vazio(conn) -> None:
    """Sem dados, agregações retornam listas vazias."""
    conn_vazio = criar_banco()
    try:
        assert resumo_por_regiao(conn_vazio) == []
        assert serie_mensal(conn_vazio) == []
    finally:
        conn_vazio.close()


def test_gerar_html_contem_valores(conn) -> None:
    """HTML contém título, região e valor."""
    documento = gerar_html("Receita", resumo_por_regiao(conn))
    assert "<!doctype html>" in documento
    assert "Receita" in documento
    assert "Capital" in documento
    assert "200.00" in documento
    assert "<svg" in documento


def test_gerar_html_escapa_conteudo() -> None:
    """Região com caracteres HTML é escapada."""
    documento = gerar_html("<script>", [{"regiao": "<b>x</b>", "receita": 1.0}])
    assert "<script>" not in documento
    assert "&lt;script&gt;" in documento
    assert "&lt;b&gt;x&lt;/b&gt;" in documento


def test_gerar_html_sem_dados() -> None:
    """Sem linhas, ainda gera HTML válido."""
    documento = gerar_html("Vazio", [])
    assert "<svg" in documento
