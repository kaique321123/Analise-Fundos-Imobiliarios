# Analisador e Previsor de FIIs com Holt-Winters

Este projeto é uma ferramenta em Python para análise quantitativa e previsão de preços de Fundos de Investimento Imobiliário (FIIs). Ele utiliza dados históricos do Yahoo Finance e aplica modelos estatísticos de Séries Temporais (Holt-Winters / Holt Linear) para prever o comportamento futuro das cotas, permitindo a validação da precisão através de técnicas de **Backtesting**.

## Funcionalidades Principais

* **Extração Automatizada:** Consome dados diretamente do Yahoo Finance (`yfinance`), ajustando automaticamente eventos corporativos através do uso do preço ajustado (`Adj Close`).
* **Filtro de Outliers (Lupa Deslizante):** Algoritmo de janela móvel (*Rolling Window*) que suaviza picos anômalos que poderiam distorcer a previsão.
* **Amnésia Seletiva (Corte de Histórico):** Foca no comportamento recente (Selic alta) ignorando períodos irrelevantes.
* **Ajuste Fino de Sazonalidade:** Configuração individual para ligar/desligar sazonalidade conforme o tipo de FII.
* **Backtesting Visual com Zoom:** Gráficos com separação visual entre Treino (Azul), Previsão (Laranja) e Gabarito Real (Verde).

---

## Arquitetura do Projeto

O código foi modularizado seguindo as melhores práticas de Engenharia de Software, dividido em 4 arquivos principais para facilitar a manutenção:

1. **`dados.py`**: O motor de extração. Baixa os dados da nuvem, resolve os problemas de múltiplos cabeçalhos (`MultiIndex`) da biblioteca, limpa meses vazios, aplica o filtro de segurança contra outliers e busca o P/VP atual do ativo.
2. **`previsao.py`**: O cérebro estatístico. Usa a biblioteca `statsmodels` para treinar o algoritmo de Suavização Exponencial. Calcula os erros reais de predição cruzando os DataFrames e devolve o status final.
3. **`graficos.py`**: O estúdio visual. Usa `matplotlib` para desenhar o gráfico, demarcar as datas de corte, aplicar o zoom nos meses recentes, formatar o eixo temporal (X) e salvar a imagem final na pasta `/imagens`.
4. **`main.py`**: O gerente do projeto. É o arquivo a ser executado. Nele, você configura a lista de fundos em estudo, as datas da janela de análise e faz os ajustes manuais finos (Alpha, Beta, Data de Início Específica e Sazonalidade) para cada FII específico.

---

## Resultados e Performance (Backtesting)

O modelo foi validado utilizando o período de **Março/2026 e Abril/2026** como "gabarito". Os resultados demonstraram que a calibração manual por tipo de ativo é fundamental:

* **Fundos de Tijolo (Logística/Híbridos):** Ativos como **BTLG11** e **GGRC11** apresentaram erros extremamente baixos (**< 0.5%**). Isso ocorre porque, ao isolar o ruído macroeconômico pré-2022, o modelo de Holt-Winters com sazonalidade captou com precisão a tendência de recuperação desses ativos.
* **Fundos de Papel/Recebíveis:** O **KNCR11** obteve um dos melhores desempenhos (**0.41% de erro**), mostrando que o modelo é altamente eficaz para ativos com baixa volatilidade e tendência linear clara.
* **Calibração de Ativos Específicos:** Fundos como **GARE11** e **CPTS11** exigiram a desativação da sazonalidade (Holt Linear). Sem essa trava, o modelo "alucinava" padrões inexistentes, mas após o ajuste, a assertividade melhorou significativamente.

### Visualização dos Resultados
Abaixo, exemplos de gráficos gerados pelo sistema com zoom focado na janela de validação:

| BTLG11 (Alta Precisão) | GARE11 (Tendência Linear) |
|:---:|:---:|
| ![BTLG11](imagens/BTLG11.png) | ![GARE11](imagens/GARE11.png) |

| KNCR11 (Estabilidade) | TRXF11 (Recuperação) |
|:---:|:---:|
| ![KNCR11](imagens/KNCR11.png) | ![TRXF11](imagens/TRXF11.png) |

## ⚠️ Sobre o aviso: "(P/VP Atual: Indisponível no YF)"

O sistema utiliza *Web Scraping* para buscar o P/VP. Como o Yahoo Finance é uma plataforma global, os dados fundamentalistas de FIIs brasileiros (.SA) podem apresentar instabilidades. O código possui travas de segurança para que, caso o dado falhe, a análise de preços e a geração de gráficos **não sejam interrompidas**.
