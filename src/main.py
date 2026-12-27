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
planilha = raiz_projeto / "data" / "vendas_baguncadas.xlsx" # caminho da planilha de vendas baguncadas;
planilha_limpa = raiz_projeto / "data" / "saida" / "vendas_limpas.xlsx" # caminho da planilha de vendas limpas, que será criada na pasta saida;

def main():
    print("\nIniciando o organizador de relatórios Excel...")
    df = pd.read_excel(planilha) # lê a planilha de vendas bagunçadas;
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
    df["Produto"] = df["Produto"].map(capitalizar) #Aplica a função capitalizar em cada valor da coluna;
    df["Categoria"] = df["Categoria"].map(padronizar_categoria) #Aplica a função padronizar_categoria em cada valor da coluna;
    return df

def limpar_precos(df):

    '''Limpa os preços das colunas 'Preço' removendo os símbolos de moeda e convertendo para o tipo numérico;
    Args:
        df (pandas.DataFrame): O dataframe contendo a coluna 'Preço';
    Returns:
        pandas.DataFrame: O dataframe com os preços limpos;
    '''
    df = df.copy()
    df["Preço"] = df["Preço"].astype(str) # transforma a coluna 'Preço' em uma string;
    df["Preço"] = df["Preço"].str.replace(r"R?\$", "", regex=True).str.strip()
    tem_virgula = df["Preço"].str.contains(",", regex=False) # devolve uma Series (coluna) de True se contém vírgula e False se não 
    df.loc[tem_virgula, "Preço"] = df.loc[tem_virgula, "Preço"].str.replace(".", "", regex=False) # Nas linhas que tem vírgula, na coluna preço, coloque os valore atuais sem pontos
    df["Preço"] = df["Preço"].str.replace(",", ".", regex=False)
    df["Preço"] = pd.to_numeric(df["Preço"], errors="coerce") # Converte a coluna 'Preço' para o tipo numérico, tratando valores inválidos como NaN;
    return df

def padronizar_datas(df):
    
    '''Converte a coluna 'Data' de texto para o tipo datetime, aceitando formatos mistos (ex: 03/02/2026 e 05/11/26);
    As datas são interpretadas como dia/mês/ano e valores inválidos são convertidos para NaT;
    Args:
        df (pandas.DataFrame): O dataframe contendo a coluna 'Data';
    Returns:
        pandas.DataFrame: O dataframe com a coluna 'Data' convertida para datetime;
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
    df["UF"] = df["Vendedor"].str.extract(r"\((\w{2})\)", expand=False).str.upper() # Procura 2 letras entre parênteses em um item de "Vendedor" e devolve-as em maiúsculas sem eles
    df["Vendedor"] = df["Vendedor"].str.replace(r"\s*\(.*?\)", "", regex=True).map(capitalizar) # O "replace" troca strings compatíveis com o padrão (qualquer coisa entre parênteses, isto é, a UF) por texto vazio, apagando-as. O "map" aplica a função capitalizar em todos os valores.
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
    df["Categoria"] = df["Categoria"].fillna(df["Produto"].map(PRODUTOS_CATEGORIAS)) # df["Produto"].map(...) cria uma coluna com a categoria que cada produto deveria ter; o fillna(...) usa essa coluna somente nas linhas onde Categoria está vazia.
    df["Vendedor"] = df["Vendedor"].fillna("Não informado") # Preenche as linhas onde "Vendedor" está vazio como "Não informado"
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
    if not isinstance(texto, str): # Verifica se o valor não é texto (ex: NaN, que é um float);
        return texto # Devolve o valor como veio, evitando erro ao tentar usar métodos de texto nele;
    palavras = texto.split() # Quebra o texto em uma lista de palavras; o split() sem argumento também descarta os espaços sobrando;
    resultado = [] # Cria uma lista vazia para guardar as palavras já formatadas;
    for i, palavra in enumerate(palavras): # Percorre as palavras; o enumerate entrega o índice (i) junto com a palavra;
        if palavra.lower() in PREPOSICOES and i > 0: # Se a palavra, em minúsculas, é uma preposição e não é a primeira do texto;
            resultado.append(palavra.lower()) # Guarda a palavra em minúsculas;
        else: # Caso contrário (palavra comum ou primeira palavra do texto);
            resultado.append(palavra.capitalize()) # Guarda a palavra com a inicial maiúscula e o resto em minúsculas;
    return " ".join(resultado) # Junta as palavras da lista em um único texto, separadas por um espaço;




def remover_acentos(texto):
      if not isinstance(texto, str): # Verifica se o valor não é texto (ex: NaN, que é um float);
            return texto # Devolve o valor como veio, evitando erro ao tentar usar métodos de texto nele;
      texto_sem_acentos = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii") #Primeiro separa letras dos acentos ("ô" vira "o^"), depois descarta o que não é ASCII (os acentos) e por fim transforma ASCII em texto de novo
      return texto_sem_acentos


def calcular_total(df):
    '''Cria a coluna "Total" com o resultado da multiplicação entre as colunas "Quantidade" e "Preço";
    Args:
        df (pandas.DataFrame): O dataframe contendo as colunas "Quantidade" e "Preço";
    Returns:
        pandas.DataFrame: O dataframe com a nova coluna "Total";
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
    if not isinstance(texto, str): # Verifica se o valor não é texto (ex: NaN, que é um float);
        return texto # Devolve o valor como veio, evitando erro ao tentar usar métodos de texto nele;
    chave = remover_acentos(texto).strip().lower() # A palavra sem acento, sem espaços e em minúsculo;
    return CATEGORIAS.get(chave, capitalizar(texto)) # Retorna o valor da chave no dicionário; o segundo argumento é um "valor de reserva", usado quando a chave não existe no dicionário, então uma categoria não casdastrada sai formatada


def remover_duplicatas(df):
    '''Remove linhas idênticas em todas as colunas.'''
    df = df.copy()
    antes = len(df) # quantidade de linhas da planilha antes de remover duplicatas
    df = df.drop_duplicates().reset_index(drop=True) # remove duplicatas e reseta o índice para que fique sequencial, sem manter o índice antigo como coluna;
    print(f"Duplicatas removidas: {antes - len(df)}") # subtrai a quantidade de linhas da planilha depois de remover duplicatas da quantidade antes de remover duplicatas, mostrando quantas linhas foram removidas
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
    '''Salva o dataframe em um arquivo Excel, criando a pasta se ela não existir.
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


#TODO:
#(opcional) Formatar o arquivo final com openpyxl: largura das colunas, moeda e data;
#(opcional) Criar branch em inglês

