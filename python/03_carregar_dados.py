import csv
import os
import re
from datetime import datetime

import psycopg2

PASTA_CSV = "data/lh_nautical_csv"
ARQUIVO_SCHEMA = "sql/schema.sql"

CONEXAO = dict(
    host="localhost",
    port=5432,
    dbname="lh_nautical",
    user="postgres",
    password="lh123",
)

ACENTOS = [("áàâãä", "a"), ("éèêë", "e"), ("íìîï", "i"),
           ("óòôõö", "o"), ("úùûü", "u"), ("ç", "c"), ("ñ", "n")]


def normaliza_nome(nome):
    nome = nome.strip().lower()
    for grupo, substituto in ACENTOS:
        for caractere in grupo:
            nome = nome.replace(caractere, substituto)
    nome = re.sub(r"[^a-z0-9_]", "_", nome)
    nome = re.sub(r"_+", "_", nome).strip("_")
    if not nome:
        nome = "coluna"
    if nome[0].isdigit():
        nome = "col_" + nome
    return nome


def aplica_schema(conn):
    """Executa o schema.sql"""
    with open(ARQUIVO_SCHEMA, encoding="utf-8") as f:
        ddl = f.read()
    with conn.cursor() as cur:
        cur.execute(ddl)
    conn.commit()
    print("Schema aplicado no banco de dados.\n")


def carrega_arquivo(conn, caminho, tabela):
    """Carrega um CSV usando COPY"""
    with open(caminho, encoding="utf-8", newline="") as f:
        cabecalho = next(csv.reader(f))
        f.seek(0)

        colunas = ", ".join(f'"{normaliza_nome(c)}"' for c in cabecalho)
        comando = (
            f'COPY "{tabela}" ({colunas}) FROM STDIN '
            f"WITH (FORMAT csv, HEADER true, NULL '', ENCODING 'UTF8')"
        )

        with conn.cursor() as cur:
            cur.execute(f'TRUNCATE TABLE "{tabela}"')  
            cur.copy_expert(comando, f)

    conn.commit()

    with conn.cursor() as cur:
        cur.execute(f'SELECT COUNT(*) FROM "{tabela}"')
        return cur.fetchone()[0]


def main():
    inicio = datetime.now()
    conn = psycopg2.connect(**CONEXAO)
    aplica_schema(conn)

    arquivos = sorted(a for a in os.listdir(PASTA_CSV) if a.endswith(".csv"))
    total_geral = 0
    falhas = []

    for arquivo in arquivos:
        tabela = normaliza_nome(os.path.splitext(arquivo)[0])
        caminho = os.path.join(PASTA_CSV, arquivo)
        try:
            linhas = carrega_arquivo(conn, caminho, tabela)
            total_geral += linhas
            print(f"[ok]   {tabela:<28} {linhas:>8} linhas")
        except Exception as erro:
            conn.rollback()
            falhas.append((tabela, str(erro).strip()))
            print(f"[ERRO] {tabela:<28} {erro}")

    conn.close()

    print("\n" + "=" * 60)
    print(f"Tabelas carregadas : {len(arquivos) - len(falhas)}/{len(arquivos)}")
    print(f"Total de linhas    : {total_geral}")
    print(f"Tempo decorrido    : {datetime.now() - inicio}")
    if falhas:
        print("\nFalhas:")
        for tabela, erro in falhas:
            print(f"  - {tabela}: {erro}")
    print("=" * 60)


if __name__ == "__main__":
    main()