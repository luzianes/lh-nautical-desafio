"""
Motor de recomendação item-item por similaridade de cosseno.

Item de referência: "Motor de Popa 1949"
Saída: ranking dos 5 produtos mais similares (pelo nome).

Fonte dos dados: CSVs de order_items, orders, product_variants e products,
lidos diretamente de data/lh_nautical_csv, respeitando a lista de
bibliotecas permitidas pelo enunciado (pandas, numpy, sklearn).

Uso:  python python/07_recomendacao.py
"""
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

PASTA_CSV = "data/lh_nautical_csv"
PRODUTO_REFERENCIA = "Motor de Popa 1949"
TOP_N = 5

# Cadastros claramente inválidos encontrados na exploração da tabela products.
# O ranking é apresentado nas duas versões: com e sem esses registros.
NOMES_INVALIDOS = {"asdf", "TBD"}


def carrega_pares_cliente_produto(pasta_csv):
    """
    Pares cliente-produto distintos, a partir de order_items, orders,
    product_variants e products.
    """
    order_items = pd.read_csv(f"{pasta_csv}/order_items.csv", usecols=["order_id", "product_variant_id"])
    orders = pd.read_csv(f"{pasta_csv}/orders.csv", usecols=["id", "customer_id"])
    product_variants = pd.read_csv(f"{pasta_csv}/product_variants.csv", usecols=["id", "product_id"])
    products = pd.read_csv(f"{pasta_csv}/products.csv", usecols=["id", "name"])

    df = order_items.merge(orders, left_on="order_id", right_on="id", suffixes=("", "_o"))
    df = df.merge(product_variants, left_on="product_variant_id", right_on="id", suffixes=("", "_pv"))
    df = df.merge(products, left_on="product_id", right_on="id", suffixes=("", "_p"))

    df = df.rename(columns={"name": "produto"})
    df = df[df["customer_id"].notna()]
    return df[["customer_id", "produto"]].drop_duplicates()


def main():
    df = carrega_pares_cliente_produto(PASTA_CSV)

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
