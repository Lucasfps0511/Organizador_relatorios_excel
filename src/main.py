import unicodedata
import pandas as pd
from pathlib import Path

PREPOSICOES = ["de", "da", "do", "das", "dos"]
CATEGORIAS = {"eletronicos": "Eletrônicos", "acessorios": "Acessórios"}
PRODUTOS_CATEGORIAS = {
    "Notebook": "Eletrônicos",
    "Teclado": "Eletrônicos",
    "Mouse": "Acessórios",
    "Fone de Ouvido": "Acessórios",
}
raiz_projeto = Path(__file__).resolve().parent.parent # diretório raiz do projeto; 
planilha = raiz_projeto / "data" / "vendas_baguncadas.xlsx" # caminho da planilha de vendas bagunçadas;
planilha_limpa = raiz_projeto / "data" / "saida" / "vendas_limpas.xlsx" # caminho da planilha de vendas limpas, que será criada na pasta saida;

def main():
    '''Lê a planilha, executa as etapas de limpeza e salva o resultado;'''
    print("\nIniciando o organizador de relatórios Excel...")
    df = pd.read_excel(planilha) 
    df = padronizar_textos(df)
    df = limpar_precos(df)
    df = padronizar_datas(df)
    df = padronizar_vendedores(df)
    df = tratar_valores_ausentes(df)
    df = remover_duplicatas(df)
    df = validar_dados(df)
    df = calcular_total(df)
    salvar_planilha(df, planilha_limpa)


def padronizar_textos(df):

    '''Padroniza os textos das colunas "Produto" e "Categoria";
    Em "Produto", remove espaços sobrando e coloca a inicial de cada palavra em maiúscula, mantendo preposições (de, da, do, das, dos) em minúsculas, com a função capitalizar;
    Em "Categoria", ignora acentos, maiúsculas e espaços para reconhecer o nome e o troca pelo nome oficial do dicionário CATEGORIAS, com a função padronizar_categoria; categorias desconhecidas são apenas capitalizadas;
    Valores ausentes (NaN) são mantidos como estão;
    Args:
        df (pandas.DataFrame): O dataframe contendo as colunas "Produto" e "Categoria";
    Returns:
        pandas.DataFrame: Uma cópia do dataframe com os textos padronizados;
    '''
    df = df.copy()
    df["Produto"] = df["Produto"].map(capitalizar) 
    df["Categoria"] = df["Categoria"].map(padronizar_categoria) 
    return df


def limpar_precos(df):

    '''Limpa os preços da coluna 'Preço' removendo os símbolos de moeda e convertendo para o tipo numérico;
    Args:
        df (pandas.DataFrame): O dataframe contendo a coluna 'Preço';
    Returns:
        pandas.DataFrame: Uma cópia do dataframe com os preços limpos;
    '''
    df = df.copy()
    era_texto = df["Preço"].map(lambda valor: isinstance(valor, str)) # Cria uma série booleana indicando quais valores eram texto antes da limpeza;
    df["Preço"] = df["Preço"].astype(str) 
    df["Preço"] = df["Preço"].str.replace(r"R?\$", "", regex=True).str.strip()
    tem_virgula = df["Preço"].str.contains(",", regex=False) 
    df.loc[tem_virgula, "Preço"] = df.loc[tem_virgula, "Preço"].str.replace(".", "", regex=False) # Com vírgula decimal, o ponto é separador de milhar
    so_milhar = era_texto & df["Preço"].str.fullmatch(r"\d{1,3}(\.\d{3})+") # Ex.: "3.500", sem centavos
    df.loc[so_milhar, "Preço"] = df.loc[so_milhar, "Preço"].str.replace(".", "", regex=False)
    df["Preço"] = df["Preço"].str.replace(",", ".", regex=False)
    df["Preço"] = pd.to_numeric(df["Preço"], errors="coerce") # Valores inválidos são convertidos para NaN;
    return df


def padronizar_datas(df):
    
    '''Converte a coluna 'Data' de texto para o tipo datetime, aceitando formatos mistos (ex: 03/02/2026 e 05/11/26);
    As datas são interpretadas como dia/mês/ano e valores inválidos são convertidos para NaT;
    Args:
        df (pandas.DataFrame): O dataframe contendo a coluna 'Data';
    Returns:
        pandas.DataFrame: Uma cópia do dataframe com a coluna 'Data' convertida para datetime;
    '''
    df = df.copy()
    df["Data"] = pd.to_datetime(df["Data"], format="mixed", dayfirst=True, errors="coerce")
    return df


def padronizar_vendedores(df):
    '''Separa a UF do nome do vendedor: cria a coluna "UF" (em maiúsculas) com o trecho entre parênteses e deixa na coluna "Vendedor" apenas o nome, com a inicial de cada palavra em maiúscula (preposições em minúsculas, com a função capitalizar);
    Vendedores sem UF ficam com "UF" ausente e valores ausentes (NaN) continuam ausentes;
    Args:
        df (pandas.DataFrame): O dataframe contendo a coluna "Vendedor";
    Returns:
        pandas.DataFrame: Uma cópia do dataframe com a coluna "Vendedor" limpa e a nova coluna "UF";
    '''
    df = df.copy()
    df["UF"] = df["Vendedor"].str.extract(r"\((\w{2})\)", expand=False).str.upper() # Captura a sigla de duas letras entre parênteses e coloca em maiúsculas; valores ausentes (NaN) continuam ausentes;
    df["Vendedor"] = df["Vendedor"].str.replace(r"\s*\(.*?\)", "", regex=True).map(capitalizar) # Remove a UF do nome do vendedor e capitaliza o nome
    return df


def tratar_valores_ausentes(df):
    '''Preenche valores ausentes (NaN) nas colunas "Categoria", "Vendedor" e "UF";
    Em "Categoria", preenche com a categoria respectiva do produto, usando o dicionário PRODUTOS_CATEGORIAS;
    Em "Vendedor", preenche com "Não informado";
    Em "UF", preenche com "Não informada";
    Args:
        df (pandas.DataFrame): O dataframe contendo as colunas "Categoria", "Produto", "Vendedor" e "UF";
    Returns:
        pandas.DataFrame: Uma cópia do dataframe com os valores ausentes preenchidos;
    '''
    df = df.copy()
    df["Categoria"] = df["Categoria"].fillna(df["Produto"].map(PRODUTOS_CATEGORIAS)) # Deduz a categoria pelo produto 
    df["Vendedor"] = df["Vendedor"].fillna("Não informado") 
    df["UF"] = df["UF"].fillna("Não informada")
    return df 


def capitalizar(texto):
    
    '''Converte para maiúscula a inicial de cada palavra do texto, mantendo as preposições (de, da, do, das, dos) em minúsculas, exceto quando forem a primeira palavra;
    Também remove espaços em branco sobrando no início, no fim e entre as palavras;
    Args:
        texto (str): O texto a ser capitalizado; valores que não são texto (como NaN) são devolvidos sem alteração;
    Returns:
        str: O texto capitalizado;
    '''
    if not isinstance(texto, str): 
        return texto 
    palavras = texto.split() 
    resultado = [] 
    for i, palavra in enumerate(palavras): 
        if palavra.lower() in PREPOSICOES and i > 0: 
            resultado.append(palavra.lower()) 
        else: 
            resultado.append(palavra.capitalize())
    return " ".join(resultado) 


def remover_acentos(texto):
    '''Remove os acentos de um texto; valores que não são texto são devolvidos sem alteração;
    Args: 
        texto (str): O texto do qual os acentos serão removidos; valores que não são texto (como NaN) são devolvidos sem alteração;
    Returns:
        str: O texto sem acentos;
    '''
    if not isinstance(texto, str): 
        return texto 
    texto_sem_acentos = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii") # Separa os acentos das letras (NFKD) e os descarta
    return texto_sem_acentos


def calcular_total(df):
    '''Cria a coluna "Total" com o resultado da multiplicação entre as colunas "Quantidade" e "Preço";
    Args:
        df (pandas.DataFrame): O dataframe contendo as colunas "Quantidade" e "Preço";
    Returns:
        pandas.DataFrame: Uma cópia do dataframe com a nova coluna "Total";
    '''
    df = df.copy()
    df["Total"] = df["Quantidade"] * df["Preço"]
    return df


def padronizar_categoria(texto):
    '''Padroniza o nome da categoria, ignorando acentos, maiúsculas e espaços;
    Se o nome da categoria não estiver no dicionário CATEGORIAS, apenas capitaliza o texto;
    Args:
        texto (str): O nome da categoria a ser padronizado; valores que não são texto (como NaN) são devolvidos sem alteração;
    Returns:
        str: O nome da categoria padronizado;
    '''
    if not isinstance(texto, str): 
        return texto 
    chave = remover_acentos(texto).strip().lower() 
    return CATEGORIAS.get(chave, capitalizar(texto)) # Categorias não cadastradas no dicionário são apenas capitalizadas, sem alteração do nome.


def remover_duplicatas(df):
    '''Remove linhas idênticas em todas as colunas e informa quantas foram removidas;
    Args:
        df (pandas.DataFrame): O dataframe a ser verificado;
    Returns:
        pandas.DataFrame: Uma cópia do dataframe sem duplicatas, com o índice reiniciado;
    '''
    df = df.copy()
    antes = len(df) 
    df = df.drop_duplicates().reset_index(drop=True) 
    print(f"Duplicatas removidas: {antes - len(df)}") 
    return df


def validar_dados(df):
    '''Valida os dados das colunas "Quantidade" e "Preço", verificando se são maiores que zero;
    Se algum valor inválido for encontrado, exibe uma mensagem no console com a quantidade de valores inválidos em cada coluna;
    Args:
        df (pandas.DataFrame): O dataframe contendo as colunas "Quantidade" e "Preço";
    Returns:
        pandas.DataFrame: Uma cópia do dataframe, sem alterações;
    '''
    df = df.copy()
    quantidade_valida = (df["Quantidade"] > 0) 
    preco_valido = (df["Preço"] > 0) 
    quantidade_invalida = df[~quantidade_valida]
    preco_invalido = df[~preco_valido]
    if len(quantidade_invalida) > 0:
        print(f"Atenção: {len(quantidade_invalida)} valores inválidos na coluna 'Quantidade':\n{quantidade_invalida}")
    if len(preco_invalido) > 0:
        print(f"Atenção: {len(preco_invalido)} valores inválidos na coluna 'Preço':\n{preco_invalido}")
    return df


def salvar_planilha(df, caminho):
    '''Salva o dataframe em um arquivo Excel, criando a pasta se ela não existir. Também formata datas, moeda e largura das colunas;
    Args:
        df (pandas.DataFrame): O dataframe a ser salvo;
        caminho (pathlib.Path): O caminho onde o arquivo será salvo;
    '''
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(caminho, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Vendas")
        aba = writer.sheets["Vendas"]
        for coluna in aba.columns:
            for celula in coluna[1:]:  # pula o cabeçalho
                if celula.is_date:
                    celula.number_format = "DD/MM/YYYY"
                elif coluna[0].value in ("Preço", "Total"):
                    celula.number_format = 'R$ #,##0.00'
            maior = max(len(str(celula.value)) for celula in coluna)
            aba.column_dimensions[coluna[0].column_letter].width = maior + 6
    print(f"\nPlanilha salva em: {caminho}")


if __name__ == "__main__":
    main()



