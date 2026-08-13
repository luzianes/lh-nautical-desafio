"""
Motor de recomendação item-item por similaridade de cosseno.

Item de referência: "Motor de Popa 1949"
Saída: ranking dos 5 produtos mais similares (pelo nome).

Uso:  python python/07_recomendacao.py
"""
import pandas as pd
import psycopg2
from sklearn.metrics.pairwise import cosine_similarity

PRODUTO_REFERENCIA = "Motor de Popa 1949"
TOP_N = 5

# Cadastros claramente inválidos encontrados na exploração da tabela products.
# O ranking é apresentado nas duas versões: com e sem esses registros.
NOMES_INVALIDOS = {"asdf", "TBD"}

CONEXAO = dict(host="localhost", port=5432, dbname="lh_nautical",
               user="postgres", password="lh123")

# Pares cliente-produto distintos.

QUERY = """
SELECT DISTINCT
    o.customer_id,
    p.name AS produto
FROM order_items      oi
JOIN orders           o  ON o.id  = oi.order_id
JOIN product_variants pv ON pv.id = oi.product_variant_id
JOIN products         p  ON p.id  = pv.product_id
WHERE o.customer_id IS NOT NULL
"""


def main():
    conn = psycopg2.connect(**CONEXAO)
    df = pd.read_sql(QUERY, conn)
    conn.close()

    # -----------------------------------------------------------------------
    # 1. MATRIZ DE INTERAÇÃO USUÁRIO x PRODUTO (binária)
    # -----------------------------------------------------------------------
    df["comprou"] = 1
    matriz = df.pivot_table(
        index="customer_id",
        columns="produto",
        values="comprou",
        aggfunc="max",     # max de 1s = 1 -> garante binário
        fill_value=0,
    )

    print(f"Matriz de interação: {matriz.shape[0]} clientes "
          f"x {matriz.shape[1]} produtos")
    densidade = matriz.values.mean()
    print(f"Densidade da matriz: {densidade:.2%} "
          f"(matrizes de recomendação são naturalmente esparsas)\n")

    # -----------------------------------------------------------------------
    # 2. SIMILARIDADE DE COSSENO PRODUTO x PRODUTO
    #    matriz.T -> cada produto vira um vetor no espaço dos clientes.
    # -----------------------------------------------------------------------
    similaridade = pd.DataFrame(
        cosine_similarity(matriz.T),
        index=matriz.columns,
        columns=matriz.columns,
    )

    if PRODUTO_REFERENCIA not in similaridade.index:
        print(f"Produto '{PRODUTO_REFERENCIA}' não encontrado na matriz.")
        return

    # -----------------------------------------------------------------------
    # 3. RANKING (o próprio produto é removido)
    # -----------------------------------------------------------------------
    ranking = (
        similaridade[PRODUTO_REFERENCIA]
        .drop(labels=[PRODUTO_REFERENCIA])
        .sort_values(ascending=False)
    )

    print(f"TOP {TOP_N} mais similares a '{PRODUTO_REFERENCIA}' (ranking bruto):")
    for posicao, (nome, score) in enumerate(ranking.head(TOP_N).items(), 1):
        alerta = "   <== cadastro inválido" if nome in NOMES_INVALIDOS else ""
        print(f"  {posicao}. {nome:<28} {score:.4f}{alerta}")

    ranking_limpo = ranking.drop(
        labels=[n for n in NOMES_INVALIDOS if n in ranking.index]
    )

    if len(ranking_limpo) < len(ranking):
        print(f"\nTOP {TOP_N} desconsiderando cadastros inválidos "
              f"({', '.join(sorted(NOMES_INVALIDOS))}):")
        for posicao, (nome, score) in enumerate(
            ranking_limpo.head(TOP_N).items(), 1
        ):
            print(f"  {posicao}. {nome:<28} {score:.4f}")

    # Exportação para o dashboard
    ranking.head(20).rename("similaridade").to_frame().to_csv(
        "out/07_ranking_similaridade.csv"
    )
    print("\nArquivo salvo: out/07_ranking_similaridade.csv")


if __name__ == "__main__":
    main()