"""
Previsão de demanda: baseline de média móvel de 3 meses.

Produto : "Bússola de Bordo 702"
Treino  : dados até 31/12/2025
Teste   : 1o trimestre de 2026 (jan, fev, mar)
Métrica : MAE (Mean Absolute Error)

CADEIA DE JOINS (confirmada na inspeção dos CSVs):
    order_items.order_id           -> orders.id
    order_items.product_variant_id -> product_variants.id
    product_variants.product_id    -> products.id

Fonte dos dados: os 4 CSVs exigidos pelo enunciado (products.csv,
product_variants.csv, orders.csv, order_items.csv), lidos diretamente de
data/lh_nautical_csv — sem depender do banco carregado na questão 3.

ACHADO DE QUALIDADE DOS DADOS:
    O nome "Bússola de Bordo 702" aparece em DOIS product_id distintos
    (74 e 240) na tabela products, com marcas e categorias diferentes.
    Como o enunciado identifica o produto pelo NOME, o cenário principal
    agrega os dois cadastros. O script imprime também o cenário
    alternativo (apenas o id 74) como análise de sensibilidade.

Uso:  python python/06_previsao_demanda.py
"""
import numpy as np
import pandas as pd

PASTA_CSV = "data/lh_nautical_csv"
PRODUTO = "Bússola de Bordo 702"
FIM_TREINO = "2025-12"
INICIO_TESTE, FIM_TESTE = "2026-01", "2026-03"
JANELA = 3


def carrega_dataset_unificado(pasta_csv, produto):
    """
    Junta order_items, orders, product_variants e products num único
    dataset na granularidade de item, filtrado pelo produto informado.
    """
    order_items = pd.read_csv(f"{pasta_csv}/order_items.csv")
    orders = pd.read_csv(f"{pasta_csv}/orders.csv", usecols=["id", "created_at"])
    product_variants = pd.read_csv(f"{pasta_csv}/product_variants.csv", usecols=["id", "product_id"])
    products = pd.read_csv(f"{pasta_csv}/products.csv", usecols=["id", "name"])

    df = order_items.merge(orders, left_on="order_id", right_on="id", suffixes=("", "_o"))
    df = df.merge(product_variants, left_on="product_variant_id", right_on="id", suffixes=("", "_pv"))
    df = df.merge(products, left_on="product_id", right_on="id", suffixes=("", "_p"))

    df = df[df["name"] == produto]
    df = df.rename(columns={"created_at": "data_pedido", "name": "produto", "quantity": "quantidade"})
    df["data_pedido"] = pd.to_datetime(df["data_pedido"]).dt.date

    return df[["data_pedido", "product_id", "produto", "quantidade"]]


def serie_mensal(df):
    """
    Converte o dataset em série mensal de unidades vendidas.
    Meses sem venda são preenchidos com 0.
    """
    df = df.copy()
    df["mes"] = pd.to_datetime(df["data_pedido"]).dt.to_period("M")
    serie = df.groupby("mes")["quantidade"].sum()
    indice = pd.period_range(serie.index.min(), FIM_TESTE, freq="M")
    return serie.reindex(indice, fill_value=0).astype(float)


def prever_recursivo(treino, meses_teste, janela=JANELA):
    """
    Previsão multi-step SEM tocar em nenhum dado de 2026.
    """
    historico = list(treino.values)
    previsoes = []
    for _ in meses_teste:
        previsao = float(np.mean(historico[-janela:]))
        previsoes.append(previsao)
        historico.append(previsao)   # realimenta com a previsão
    return np.array(previsoes)


def prever_walk_forward(treino, teste, janela=JANELA):
    """
    Previsão one-step-ahead: a cada mês, incorpora o valor real já observado.
    """
    historico = list(treino.values)
    previsoes = []
    for valor_real in teste.values:
        previsoes.append(float(np.mean(historico[-janela:])))
        historico.append(valor_real)  # realimenta com o real
    return np.array(previsoes)


def avaliar(nome_cenario, serie):
    treino = serie[serie.index <= pd.Period(FIM_TREINO, freq="M")]
    teste = serie[(serie.index >= pd.Period(INICIO_TESTE, freq="M"))
                  & (serie.index <= pd.Period(FIM_TESTE, freq="M"))]

    prev_rec = prever_recursivo(treino, teste.index)
    prev_wf = prever_walk_forward(treino, teste)

    resultado = pd.DataFrame({
        "mes": teste.index.astype(str),
        "previsto": np.round(prev_rec, 2),
        "real": teste.values,
    })
    resultado["erro_absoluto"] = (resultado["previsto"] - resultado["real"]).abs()

    mae_rec = resultado["erro_absoluto"].mean()
    mae_wf = np.abs(prev_wf - teste.values).mean()

    print("\n" + "=" * 68)
    print(nome_cenario)
    print("=" * 68)
    print(f"Últimos {JANELA} meses de treino : {treino.tail(JANELA).values}")
    print(f"Média móvel inicial       : {np.mean(treino.tail(JANELA).values):.2f}\n")
    print(resultado.to_string(index=False))
    print(f"\nMAE (recursivo)           : {mae_rec:.2f} unidades")
    print(f"TOTAL PREVISTO Q1/2026    : {int(round(prev_rec.sum()))}")
    print(f"Total real Q1/2026        : {int(teste.sum())}")
    print(f"[sensibilidade] MAE walk-forward: {mae_wf:.2f} | "
          f"total previsto: {int(round(prev_wf.sum()))}")

    return resultado, treino, teste


def main():
    df = carrega_dataset_unificado(PASTA_CSV, PRODUTO)

    print(f"Produto             : {PRODUTO}")
    print(f"Linhas de venda     : {len(df)}")
    print(f"product_id distintos: {sorted(df['product_id'].unique())}")

    # Cenário principal: agrega todos os cadastros com esse nome
    serie_a = serie_mensal(df)
    resultado, treino, teste = avaliar(
        "CENÁRIO PRINCIPAL - produto identificado pelo NOME", serie_a
    )

    # Sensibilidade: apenas o cadastro mais antigo
    if df["product_id"].nunique() > 1:
        id_principal = int(df["product_id"].min())
        serie_b = serie_mensal(df[df["product_id"] == id_principal])
        avaliar(f"SENSIBILIDADE - apenas product_id = {id_principal}", serie_b)

    # Exportação para o dashboard
    resultado.to_csv("out/06_previsao_q1_2026.csv", index=False)
    serie_a.rename("quantidade").to_frame().to_csv("out/06_serie_mensal.csv", index_label="mes")
    print("\nArquivos salvos em out/ para uso no dashboard.")


if __name__ == "__main__":
    main()
