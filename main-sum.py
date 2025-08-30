# -*- coding: utf-8 -*-

# =============================================================================
# PASSO 1: IMPORTAR AS BIBLIOTECAS NECESSÁRIAS
# =============================================================================
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt

print("Bibliotecas importadas com sucesso!")

# =============================================================================
# PASSO 2: LER, LIMPAR E PROCESSAR OS DADOS DO ARQUIVO CSV
# =============================================================================
print("\nLendo e processando dados do arquivo CSV...")
try:
    df_obitos = pd.read_csv(
        './data/sim_cnv_obt10ba120442177_30_59_65.csv',
        sep=';',
        encoding='latin1'
    )

    nome_coluna_original = df_obitos.columns[0]
    df_obitos.rename(columns={nome_coluna_original: 'municipio_info'}, inplace=True)
    
    df_obitos = df_obitos[df_obitos['municipio_info'].str.contains('IGNORADO') == False]
    df_obitos['cod_municipio'] = df_obitos['municipio_info'].str.extract(r'(\d+)').astype(int)
    df_obitos['Total'] = df_obitos['Total'].replace('-', '0').astype(int)
    
    df_final_obitos = df_obitos[['cod_municipio', 'Total']].copy()

    print(f"Sucesso! Foram carregados dados de {len(df_final_obitos)} municípios.")

except FileNotFoundError:
    print("Erro: O arquivo 'sim_cnv_obt10ba120442177_30_59_65.csv' não foi encontrado.")
    exit()
except Exception as e:
    print(f"Ocorreu um erro inesperado durante o processamento do CSV: {e}")
    exit()

# =============================================================================
# PASSO 3: OBTER E PREPARAR OS DADOS GEOGRÁFICOS DO FICHEIRO LOCAL
# =============================================================================
# Documentação:
# CORREÇÃO: Lemos o mapa do ficheiro local 'bahia_municipios.json'.
# A coluna com o código do município neste ficheiro é a 'id'.
# Convertemos essa coluna para um código de 6 dígitos (inteiro) para ser
# compatível com os dados do CSV, removendo o último dígito.

print("\nA carregar e a preparar o mapa local da Bahia...")
try:
    mapa_bahia = gpd.read_file("./data/bahia_municipios.json")
    
    # ** Ponto crucial da correção **
    # Usamos a coluna 'id' do GeoJSON e a convertemos para o padrão de 6 dígitos
    mapa_bahia['cod_municipio'] = mapa_bahia['id'].str[:-1].astype(int)
    
    print("Mapa carregado e preparado com sucesso!")
except Exception as e:
    print(f"Erro ao ler o ficheiro do mapa 'bahia_municipios.json'.")
    print(f"Verifica se o ficheiro está na mesma pasta que o script. Detalhe do erro: {e}")
    exit()

# =============================================================================
# PASSO 4: UNIR OS DADOS DE ÓBITOS COM O MAPA
# =============================================================================
print("\nA unir os dados de mortalidade com as informações geográficas...")
mapa_com_dados = mapa_bahia.merge(
    df_final_obitos,
    on='cod_municipio', 
    how='left'
)
mapa_com_dados['Total'] = mapa_com_dados['Total'].fillna(0)
print("Dados unidos com sucesso!")

# =============================================================================
# PASSO 5: CRIAR E EXIBIR O MAPA COROPLÉTICO
# =============================================================================
print("\nA gerar o mapa coroplético...")
fig, ax = plt.subplots(1, 1, figsize=(12, 12))

mapa_com_dados.plot(
    column='Total',
    cmap='YlOrRd',
    linewidth=0.5,
    ax=ax,
    edgecolor='0.8',
    legend=True,
    legend_kwds={
        'label': "Número Total de Óbitos (2010-2022)",
        'orientation': "horizontal",
        'shrink': 0.6
    }
)

ax.axis('off')
ax.set_title(
    'Intensidade de Óbitos por Diabetes na Bahia (Total 2010-2022)',
    fontdict={'fontsize': '16', 'fontweight': 'bold'}
)

plt.savefig("mapa_mortalidade_diabetes_bahia.png", dpi=300, bbox_inches='tight')
plt.show()

print("\nMapa gerado e salvo como 'mapa_mortalidade_diabetes_bahia.png'. Programa finalizado!")