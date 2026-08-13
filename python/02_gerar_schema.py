import csv
import os
import re
from datetime import datetime

PASTA_CSV = "data/lh_nautical_csv"
ARQUIVO_SAIDA = "sql/schema.sql"

FORMATOS_DATA = ("%Y-%m-%d", "%d/%m/%Y")
FORMATOS_TIMESTAMP = (
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%d %H:%M:%S.%f",
    "%Y-%m-%dT%H:%M:%S.%f",
)

# Ordem do tipo mais restritivo para o mais abrangente
HIERARQUIA = ["BOOLEAN", "INTEGER", "BIGINT", "NUMERIC",
              "DATE", "TIMESTAMP", "TEXT"]

# Combinações de tipos que possuem um "supertipo" natural.
COMPATIVEL = {
    ("INTEGER", "BIGINT"): "BIGINT",
    ("INTEGER", "NUMERIC"): "NUMERIC",
    ("BIGINT", "NUMERIC"): "NUMERIC",
    ("DATE", "TIMESTAMP"): "TIMESTAMP",
}

ACENTOS = [("áàâãä", "a"), ("éèêë", "e"), ("íìîï", "i"),
           ("óòôõö", "o"), ("úùûü", "u"), ("ç", "c"), ("ñ", "n")]


def normaliza_nome(nome):
    """'Data Criação' -> 'data_criacao'. Gera identificador snake_case seguro."""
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


def detecta_tipo(valor):
    """Retorna o tipo PostgreSQL mais restritivo compatível com o valor."""
    v = valor.strip()
    if v == "":
        return None  # valor vazio não define tipo

    if v.lower() in ("true", "false"):
        return "BOOLEAN"

    # Inteiro: rejeita zeros à esquerda (ex.: CEP "01310") para não perder dado
    if re.fullmatch(r"[+-]?\d+", v):
        if len(v.lstrip("+-")) > 1 and v.lstrip("+-").startswith("0"):
            return "TEXT"
        numero = int(v)
        return "BIGINT" if abs(numero) > 2_147_483_647 else "INTEGER"

    if re.fullmatch(r"[+-]?\d*\.\d+", v):
        return "NUMERIC"

    for formato in FORMATOS_TIMESTAMP:
        try:
            datetime.strptime(v, formato)
            return "TIMESTAMP"
        except ValueError:
            continue

    for formato in FORMATOS_DATA:
        try:
            datetime.strptime(v, formato)
            return "DATE"
        except ValueError:
            continue

    return "TEXT"


def combina_tipos(tipo_atual, tipo_novo):
    """Type widening: devolve o tipo capaz de acomodar os dois."""
    if tipo_atual is None:
        return tipo_novo
    if tipo_novo is None or tipo_atual == tipo_novo:
        return tipo_atual
    par = tuple(sorted([tipo_atual, tipo_novo], key=HIERARQUIA.index))
    return COMPATIVEL.get(par, "TEXT")


def analisa_csv(caminho):
    """Lê o arquivo inteiro. Devolve (colunas, tipos, tem_vazio)."""
    with open(caminho, encoding="utf-8", newline="") as f:
        leitor = csv.DictReader(f)
        colunas = leitor.fieldnames or []
        tipos = {c: None for c in colunas}
        tem_vazio = {c: False for c in colunas}

        for linha in leitor:
            for coluna in colunas:
                valor = linha.get(coluna) or ""
                if valor.strip() == "":
                    tem_vazio[coluna] = True
                    continue
                tipos[coluna] = combina_tipos(
                    tipos[coluna], detecta_tipo(valor)
                )

    # coluna 100% vazia não tem tipo inferível -> TEXT
    tipos = {c: (t or "TEXT") for c, t in tipos.items()}
    return colunas, tipos, tem_vazio


def gera_create_table(tabela, colunas, tipos, tem_vazio):
    """Monta o CREATE TABLE de uma tabela."""
    definicoes = []
    usados = {}

    for coluna in colunas:
        nome = normaliza_nome(coluna)
        if nome in usados:                    # evita colisão de nomes
            usados[nome] += 1
            nome = f"{nome}_{usados[nome]}"
        else:
            usados[nome] = 0
        restricao = "" if tem_vazio[coluna] else " NOT NULL"
        definicoes.append(f'    "{nome}" {tipos[coluna]}{restricao}')

    return (f'CREATE TABLE IF NOT EXISTS "{tabela}" (\n'
            + ",\n".join(definicoes)
            + "\n);")


def main():
    os.makedirs(os.path.dirname(ARQUIVO_SAIDA), exist_ok=True)
    arquivos = sorted(a for a in os.listdir(PASTA_CSV) if a.endswith(".csv"))

    saida = [
        "-- " + "=" * 74,
        "-- schema.sql",
        "-- Gerado automaticamente por python/02_gera_schema.py",
        f"-- Data de geracao : {datetime.now():%Y-%m-%d %H:%M:%S}",
        f"-- Origem          : {PASTA_CSV} ({len(arquivos)} arquivos)",
        "-- Banco de destino : PostgreSQL",
        "-- " + "=" * 74,
        "",
    ]

    for arquivo in arquivos:
        tabela = normaliza_nome(os.path.splitext(arquivo)[0])
        colunas, tipos, tem_vazio = analisa_csv(
            os.path.join(PASTA_CSV, arquivo)
        )
        print(f"[ok] {arquivo:<30} -> {tabela:<26} ({len(colunas)} colunas)")
        saida.append(f"-- Origem: {arquivo}")
        saida.append(gera_create_table(tabela, colunas, tipos, tem_vazio))
        saida.append("")

    with open(ARQUIVO_SAIDA, "w", encoding="utf-8") as f:
        f.write("\n".join(saida))

    print(f"\nSchema gerado com sucesso: {ARQUIVO_SAIDA}")
    print(f"Total de tabelas: {len(arquivos)}")


if __name__ == "__main__":
    main()