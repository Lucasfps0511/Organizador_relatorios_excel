# Organizador de Relatórios Excel

Ferramenta em Python que transforma uma planilha de vendas desorganizada em um relatório limpo, padronizado e formatado.

## O problema

Planilhas preenchidas à mão costumam ter textos inconsistentes, preços em vários formatos, campos vazios e linhas repetidas, o que distorce totais e dificulta análises.

| Antes                    | Depois                       |
| ------------------------ | ---------------------------- |
| ` notebook`            | `Notebook`                 |
| `acessorios`           | `Acessórios`              |
| `R$ 50` | `R$ 50,00` |                              |
| `05/11/26`             | `05/11/2026`               |
| `célia alves (go)`    | `Célia Alves` e UF `GO` |

# Organizador de Relatórios Excel

Ferramenta em Python que transforma uma planilha de vendas desorganizada em um relatório limpo, padronizado e formatado.

## O problema

Planilhas preenchidas à mão costumam ter textos inconsistentes, preços em vários formatos, campos vazios e linhas repetidas, o que distorce totais e dificulta análises.

| Antes                    | Depois                       |
| ------------------------ | ---------------------------- |
| ` notebook`            | `Notebook`                 |
| `acessorios`           | `Acessórios`              |
| `R$ 50` | `R$ 50,00` |                              |
| `05/11/26`             | `05/11/2026`               |
| `célia alves (go)`    | `Célia Alves` e UF `GO` |

## Funcionalidades

- Padroniza nomes de produtos, categorias e vendedores
- Converte preços em texto para valores numéricos
- Interpreta datas no padrão brasileiro (dia/mês/ano)
- Separa a UF do nome do vendedor
- Preenche categorias, vendedores e UFs ausentes
- Remove linhas duplicadas
- Avisa sobre quantidades e preços inválidos, sem apagar dados
- Calcula o total de cada venda
- Exporta o resultado com datas, moeda e largura de colunas formatadas

## Tecnologias

Python, pandas, openpyxl e pytest.

## Como executar

Requer Python 3.12 ou superior. Na pasta do projeto:

```bash
pip install -r requirements.txt
python src/main.py
```

A entrada é `data/vendas_baguncadas.xlsx`, com as colunas `Produto`, `Categoria`, `Quantidade`, `Preço`, `Data` e `Vendedor`. O resultado é salvo em `data/saida/vendas_limpas.xlsx`.

## Testes

```bash
pip install -r test-requirements.txt
pytest -v
```

São 39 testes automatizados, que cobrem a limpeza, o preenchimento, o cálculo, a validação e a exportação.

## Estrutura

```
├── requirements.txt
├── test-requirements.txt
├── data/
│   ├── vendas_baguncadas.xlsx
│   └── saida/
├── src/
│   └── main.py
└── tests/
    └── test_main.py
```

## Limitações conhecidas

- Datas em texto no formato ano-mês-dia podem ter dia e mês trocados
- Datas inválidas ficam vazias, sem aviso
- Vendas idênticas em todas as colunas são tratadas como duplicatas
- O preenchimento de categoria depende dos produtos cadastrados no código

## Autor

Lucas Fernandes PAcheco Sousa

## Funcionalidades

- Padroniza nomes de produtos, categorias e vendedores
- Converte preços em texto para valores numéricos
- Interpreta datas no padrão brasileiro (dia/mês/ano)
- Separa a UF do nome do vendedor
- Preenche categorias, vendedores e UFs ausentes
- Remove linhas duplicadas
- Avisa sobre quantidades e preços inválidos, sem apagar dados
- Calcula o total de cada venda
- Exporta o resultado com datas, moeda e largura de colunas formatadas

## Tecnologias

Python, pandas, openpyxl e pytest.

## Como executar

Requer Python 3.12 ou superior. Na pasta do projeto:

```bash
pip install -r requirements.txt
python src/main.py
```

A entrada é `data/vendas_baguncadas.xlsx`, com as colunas `Produto`, `Categoria`, `Quantidade`, `Preço`, `Data` e `Vendedor`. O resultado é salvo em `data/saida/vendas_limpas.xlsx`.

## Testes

```bash
pip install -r test-requirements.txt
pytest -v
```

São 39 testes automatizados, que cobrem a limpeza, o preenchimento, o cálculo, a validação e a exportação.

## Estrutura

```
├── requirements.txt
├── test-requirements.txt
├── data/
│   ├── vendas_baguncadas.xlsx
│   └── saida/
├── src/
│   └── main.py
└── tests/
    └── test_main.py
```

## Limitações conhecidas

- Datas em texto no formato ano-mês-dia podem ter dia e mês trocados
- Datas inválidas ficam vazias, sem aviso
- Vendas idênticas em todas as colunas são tratadas como duplicatas
- O preenchimento de categoria depende dos produtos cadastrados no código

## Autor

Lucas Fernandes Pacheco Sousa
