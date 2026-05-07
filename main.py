# Arquivo: main.py
import warnings
from dados import remover_outliers, baixar_dados_mensais, buscar_pvp
from previsao import fazer_previsao
from graficos import salvar_grafico_individual

warnings.filterwarnings("ignore")

tickers = ['TRXF11.SA', 'BTLG11.SA', 'KNCR11.SA', 'GARE11.SA', 'CPTS11.SA', 'RZTR11.SA', 'GGRC11.SA'] 
data_inicio = '2020-01-01'
data_fim = '2026-05-01'         
data_corte = '2026-02-28'       
periodos_previsao = 6           

ajustes_manuais = {
    # Para os fundos que tiveram um comportamento mais "doido" no passado, fizemos alguns ajustes manuais para tentar melhorar a qualidade da previsão.
    'GARE11.SA': (None, None, '2023-01-01', False), 
    'CPTS11.SA': (None, None, '2022-01-01', False),
    
    'BTLG11.SA': (None, None, '2022-06-01', True),
    'GGRC11.SA': (None, None, '2022-06-01', True)
}

# Dicionário para guardar o que aconteceu com cada fundo
relatorio = {}

for ticker in tickers:
    # Dados
    df_mensal = baixar_dados_mensais(ticker, data_inicio, data_fim)
    if df_mensal is None:
        relatorio[ticker] = "O Yahoo Finance não retornou nenhum dado (Código errado ou sem dados no período)."
        continue
        
    texto_pvp = buscar_pvp(ticker)

    # Previsão
    if ticker in ajustes_manuais:
        a, b, data_inicio_especifica, sazonal = ajustes_manuais[ticker]
        previsao, status = fazer_previsao(
            df_mensal, 
            data_corte, 
            periodos_previsao, 
            alpha=a, 
            beta=b, 
            data_corte_inicio=data_inicio_especifica, 
            usar_sazonalidade=sazonal
        )
    else:
        previsao, status = fazer_previsao(df_mensal, data_corte, periodos_previsao)

    # Se a previsão falhou, anota o erro e pula
    if previsao is None:
        relatorio[ticker] = f"Erro Matemático: {status}"
        continue

    salvar_grafico_individual(ticker, df_mensal, previsao, data_corte, periodos_previsao, texto_pvp)
    
    relatorio[ticker] = status

print("\n=== RELATÓRIO FINAL ===")
for ticker, status in relatorio.items():
    print(f"{ticker} - {status}")
