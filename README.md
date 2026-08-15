# Desafio Técnico — LH Nautical

Pipeline de dados de ponta a ponta sobre a base operacional da LH Nautical
(24 CSVs, 2020–2026): da ingestão bruta à inteligência aplicada.

Respostas discursivas completas (enunciado + resposta de cada questão,
1 a 7) em [`docs/respostas.md`](docs/respostas.md).

## Estrutura

```
lh-nautical/
├── data/lh_nautical_csv/           # 24 CSVs de origem (não versionados)
├── sql/
│   ├── 01_eda_orders.sql           # Questão 1.1
│   ├── 03_validacao_linhas.sql     # Questão 3.2
│   ├── 04_clientes_fieis.sql       # Questão 4.1
│   ├── 05_calendario_vendas.sql    # Questão 5.1
│   └── schema.sql                  # Questão 2.2 (gerado)
├── python/
│   ├── 00_inspecionar_csvs.py      # apoio (inspeção dos CSVs)
│   ├── 02_gerar_schema.py          # Questão 2.1 — só biblioteca padrão
│   ├── 03_carregar_dados.py        # Questão 3.1 — carga no Postgres
│   ├── 06_previsao_demanda.py      # Questão 6.1 — lê os CSVs diretamente
│   └── 07_recomendacao.py          # Questão 7.1 — lê os CSVs diretamente
├── out/                             # CSVs de resultado (fonte dos dashboards)
│   ├── 01_kpis.csv, 01_canal_status.csv, 01_por_ano.csv
│   ├── 04_top10_clientes.csv, 04_categorias_top10.csv
│   ├── 05_media_dia_semana.csv, 05_comparacao_metodos.csv
│   ├── 06_serie_mensal.csv, 06_previsao_q1_2026.csv
│   └── 07_ranking_similaridade.csv
├── docs/respostas.md                # respostas discursivas (enunciado + resposta)
└── dashboard/
    ├── lh-nautical-painel.html      # painel HTML autocontido (abre offline)
    ├── lh-nautical.pbix             # dashboard Power BI
    └── lh-nautical.pdf              # versão exportada do Power BI
```

## Como executar

**1. Banco de dados** (PostgreSQL 16 via Docker) — necessário para as
questões 1 a 5, que consultam o banco carregado na questão 3:
```bash
docker run --name lh-postgres -e POSTGRES_PASSWORD=lh123 \
  -e POSTGRES_DB=lh_nautical -p 5432:5432 -d postgres:16
```

**2. Ambiente Python:**
```bash
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**3. Pipeline, na ordem:**
```bash
python python/00_inspecionar_csvs.py   # conferir estrutura dos CSVs (apoio)
python python/02_gerar_schema.py       # gera sql/schema.sql a partir dos CSVs
python python/03_carregar_dados.py     # aplica o schema e carrega os 24 CSVs no Postgres
```

**4. Questões em SQL** (rode no cliente de sua preferência, com o banco da
etapa 3 já carregado):
```
sql/01_eda_orders.sql
sql/03_validacao_linhas.sql
sql/04_clientes_fieis.sql
sql/05_calendario_vendas.sql
```

**5. Previsão de demanda e recomendação** — não dependem do banco, leem os
CSVs de `data/lh_nautical_csv/` diretamente:
```bash
python python/06_previsao_demanda.py
python python/07_recomendacao.py
```
Cada script imprime o resultado no terminal e grava os CSVs de apoio em `out/`.

**6. Dashboard:** `dashboard/lh-nautical-painel.html` abre direto no
navegador (sem dependências, sem servidor). `dashboard/lh-nautical.pbix`
usa como fonte os CSVs de `out/` — abra no Power BI Desktop e aponte a
fonte de dados para essa pasta.
