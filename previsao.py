import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

def fazer_previsao(df_mensal, data_corte, periodos_previsao, alpha=None, beta=None, data_corte_inicio=None, usar_sazonalidade=True):
    
    if data_corte_inicio:
        df_treino = df_mensal.loc[data_corte_inicio:data_corte]
    else:
        df_treino = df_mensal.loc[:data_corte]

    try:
        modelo_hw = ExponentialSmoothing(
            df_treino['Valor_Cota'], 
            trend='add',
            seasonal='add' if usar_sazonalidade else None,
            seasonal_periods=12
        )
        
        if alpha is not None:
            modelo_treinado = modelo_hw.fit(
                smoothing_level=alpha,
                smoothing_trend=beta if beta is not None else 0.1,
                smoothing_seasonal=0.1,
                optimized=False
            )
        else:
            modelo_treinado = modelo_hw.fit()
            
        previsao = modelo_treinado.forecast(periodos_previsao)
        
        # CÁLCULO DO ERRO DE PREVISÃO
        # Junta a previsão e a realidade lado a lado, cruzando pelas datas dos meses
        df_comparacao = pd.DataFrame({'Previsao': previsao}).join(df_mensal['Valor_Cota'], how='inner')
        
        if not df_comparacao.empty:
            # Calcula a diferença absoluta em R$
            erro_reais = (df_comparacao['Previsao'] - df_comparacao['Valor_Cota']).abs().mean()
            # Calcula a diferença em Porcentagem
            erro_perc = ((df_comparacao['Previsao'] - df_comparacao['Valor_Cota']).abs() / df_comparacao['Valor_Cota']).mean() * 100
            
            # Formata a mensagem de sucesso com os erros
            status = f"Erro Médio: R$ {erro_reais:.2f} ({erro_perc:.2f}%)"
        else:
            status = "Sem dados reais futuros para validar"
            
        return previsao, status
        
    except Exception as e:
        return None, str(e)