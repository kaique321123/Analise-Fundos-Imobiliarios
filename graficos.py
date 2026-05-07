import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import os

def salvar_grafico_individual(ticker, df_mensal, previsao, data_corte, periodos_previsao, texto_pvp):
    os.makedirs("imagens", exist_ok=True)
    plt.figure(figsize=(10, 5))

    df_treino = df_mensal.loc[:data_corte]
    df_gabarito = df_mensal.loc[data_corte:] 

    # 1. Linhas
    plt.plot(df_treino.index, df_treino['Valor_Cota'], label='Histórico (Treino)', color='#002855', linewidth=2)
    
    if not df_gabarito.empty:
        plt.plot(df_gabarito.index, df_gabarito['Valor_Cota'], label='Realidade (Gabarito)', color='#008000', linewidth=2, marker='o')

    plt.plot(previsao.index, previsao, label=f'Previsão ({periodos_previsao} Meses)', color='#EC7000', linewidth=2, linestyle='--', marker='o')
    plt.axvline(pd.to_datetime(data_corte), color='red', linestyle=':', linewidth=2, label='Fim Treino / Início Previsão')

    # 2. Corta o visual para focar apenas do final de 2025 em diante
    data_zoom = '2025-10-01'
    plt.xlim(left=pd.to_datetime(data_zoom))
    
    # 3. Força o Eixo X a mostrar TODOS os meses um por um
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b/%y')) # Formata o texto. Ex: Nov/25
    plt.xticks(rotation=45) 

    # Estilização
    nome_fundo = ticker.replace('.SA', '')
    plt.title(f'Backtesting (Zoom): {nome_fundo}{texto_pvp}', fontsize=14, fontweight='bold')
    plt.ylabel('Valor da Cota (R$)')
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.legend(loc='lower left')

    plt.tight_layout()
    caminho_arquivo = f"imagens/{nome_fundo}.png"
    plt.savefig(caminho_arquivo, dpi=300)
    plt.close()