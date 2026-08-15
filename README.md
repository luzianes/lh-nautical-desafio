# Desafio Técnico — LH Nautical

Pipeline de dados de ponta a ponta sobre a base operacional da LH Nautical
(24 CSVs, 2020–2026): da ingestão bruta à inteligência aplicada.

## Estrutura

```
lh-nautical/
├── data/lh_nautical_csv/         # 24 CSVs de origem (não versionados)
├── sql/
│   ├── 01_eda_orders.sql         # Questão 1.1
│   ├── 03_validacao_linhas.sql   # Questão 3.2
│   ├── 04_clientes_fieis.sql     # Questão 4.1
│   ├── 05_calendario_vendas.sql  # Questão 5.1
│   └── schema.sql                # Questão 2.2 (gerado)
├── python/
│   ├── 00_inspecionar_csvs.py    # apoio
│   ├── 02_gerar_schema.py        # Questão 2.1
│   ├── 03_carregar_dados.py      # Questão 3.1
│   ├── 06_previsao_demanda.py    # Questão 6.1
│   └── 07_recomendacao.py        # Questão 7.1
├── out/                          # CSVs de resultado (fonte do dashboard)
├── docs/respostas.md             # respostas discursivas
└── dashboard/
    ├── lh-nautical.pbix          # dashboard Power BI
    └── lh-nautical.pdf           # versão exportada
```

## Como executar

**1. Banco de dados** (PostgreSQL 16 via Docker):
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
python python/00_inspecionar_csvs.py   # conferir estrutura dos CSVs
python python/02_gerar_schema.py       # gera