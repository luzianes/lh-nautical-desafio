import csv
import os

PASTA_CSV = "data/lh_nautical_csv"


def inspecionar(caminho):
    """Percorre o arquivo inteiro e coleta estrutura, exemplo e vazios."""
    with open(caminho, encoding="utf-8", newline="") as f:
        leitor = csv.DictReader(f)
        colunas = leitor.fieldnames or []
        exemplo = {}
        vazios = {c: 0 for c in colunas}
        total = 0

        for linha in leitor:
            total += 1
            for c in colunas:
                valor = (linha.get(c) or "").strip()
                if valor == "":
                    vazios[c] += 1
                elif c not in exemplo:
                    exemplo[c] = valor

    return total, colunas, exemplo, vazios


def main():
    arquivos = sorted(a for a in os.listdir(PASTA_CSV) if a.endswith(".csv"))
    print(f"{len(arquivos)} arquivos CSV encontrados em {PASTA_CSV}\n")

    for arquivo in arquivos:
        total, colunas, exemplo, vazios = inspecionar(
            os.path.join(PASTA_CSV, arquivo)
        )
        print("=" * 78)
        print(f"{arquivo}  ({total} linhas, {len(colunas)} colunas)")
        print("=" * 78)
        for c in colunas:
            pct = (vazios[c] / total * 100) if total else 0
            print(f"  {c:<26} ex: {str(exemplo.get(c, ''))[:32]:<34}"
                  f" vazios: {pct:5.1f}%")
        print()


if __name__ == "__main__":
    main()