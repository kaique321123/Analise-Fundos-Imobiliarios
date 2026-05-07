import yfinance as yf
import pandas as pd

def remover_outliers(df, coluna='Valor_Cota', janela=6, multiplicador=2.5):
    df_limpo = df.copy()
    
    # 1. Calcula a Mediana e o Desvio Padrão móvel (olhando apenas para janela de 6 meses)
    # min_periods=1 garante que não dê erro nos primeiros meses do gráfico, já que não teria 6 meses anteriores para calcular a mediana/desvio
    mediana_movel = df_limpo[coluna].rolling(window=janela, center=True, min_periods=1).median()
    desvio_movel = df_limpo[coluna].rolling(window=janela, center=True, min_periods=1).std().fillna(0)
    
    # 2. Cria os "trilhos" de segurança (Mediana ± 2.5 vezes o Desvio Padrão), assim não corta muito os dados, apenas os picos mais absurdos
    limite_superior = mediana_movel + (desvio_movel * multiplicador)
    limite_inferior = mediana_movel - (desvio_movel * multiplicador)
    
    # 3. Mapeia quais meses saíram para fora dos trilhos de segurança
    condicao_outlier = (df_limpo[coluna] > limite_superior) | (df_limpo[coluna] < limite_inferior)
    
    # 4. "Corta" o pico e substitui pela mediana comportada daquele período
    df_limpo.loc[condicao_outlier, coluna] = mediana_movel[condicao_outlier]
    
    return df_limpo

def baixar_dados_mensais(ticker, data_inicio, data_fim):
    df_fii = yf.download(ticker, start=data_inicio, end=data_fim, progress=False)
    
    if df_fii.empty:
        return None

    # Entendendo o formato dos dados crus para conseguir lidar com possíveis variações entre fundos diferentes (ex: cabeçalho duplo, sumiço de coluna, etc)
    # print(f"\n--- RAIO-X DO FUNDO {ticker} ---")
    
    # print("1. Quais são as colunas que vieram?")
    # print(df_fii.columns)
    # print("\n2. Qual é o TIPO de cabeçalho (Normal ou MultiIndex)?")
    # print(type(df_fii.columns))
    # print("\n3. Como são as 5 primeiras linhas dos dados crus?")
    # print(df_fii.head())
    # print("-" * 40 + "\n")

    # Lida com o "cabeçalho duplo" (MultiIndex)
    if isinstance(df_fii.columns, pd.MultiIndex):
        df_fii.columns = df_fii.columns.droplevel(1)
        
    # Resolve o sumiço da coluna
    nome_coluna = 'Adj Close' if 'Adj Close' in df_fii.columns else 'Close'
    
    df_close = df_fii[[nome_coluna]].copy()
    df_close.columns = ['Valor_Cota']
    
    df_mensal = df_close.resample('MS').mean()
    df_mensal.ffill(inplace=True)
    df_mensal.dropna(inplace=True)
    
    df_mensal = remover_outliers(df_mensal)
    
    return df_mensal

def buscar_pvp(ticker):
    try:
        fundo_dados = yf.Ticker(ticker)
        pvp_atual = fundo_dados.info.get('priceToBook') 
        
        if pvp_atual is not None:
            return f" (P/VP Atual: {pvp_atual:.2f})"
        else:
            return " (P/VP Atual: Indisponível no YF)"
    except Exception:
        return ""