"""Demo offline do dashboard BI.

Uso::

    python run.py
"""

from __future__ import annotations

from dashboard import criar_banco, gerar_html, inserir_vendas, resumo_por_regiao, serie_mensal

VENDAS = [
    {"mes": "2026-10", "regiao": "Litoral", "receita": 12000.0, "custo": 8000.0},
    {"mes": "2026-10", "regiao": "Capital", "receita": 15000.0, "custo": 9000.0},
    {"mes": "2026-11", "regiao": "Litoral", "receita": 18000.0, "custo": 11000.0},
    {"mes": "2026-11", "regiao": "Capital", "receita": 17000.0, "custo": 10000.0},
]


def main() -> int:
    """Executa a demo e imprime os indicadores.

    Returns:
        ``0`` em sucesso.
    """
    conn = criar_banco()
    try:
        inserir_vendas(conn, VENDAS)
        print("por regiao:", resumo_por_regiao(conn))
        print("serie mensal:", serie_mensal(conn))
        html = gerar_html("Receita por região", resumo_por_regiao(conn))
        print("html:", len(html), "bytes")
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
