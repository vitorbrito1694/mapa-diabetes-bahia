# -*- coding: utf-8 -*-

# =============================================================================
# PASSO 1: IMPORTAR AS BIBLIOTECAS NECESSÁRIAS
# =============================================================================
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt

print("Bibliotecas importadas com sucesso!")

# =============================================================================
# PASSO 2: CARREGAR OS DADOS (ÓBITOS, POPULAÇÃO E MAPA)
# =============================================================================
print("\nCarregando arquivos de dados...")
try:
    # Carrega os dados de óbitos já pivotados
    df_obitos = pd.read_csv('./data/obitos_bahia.csv')
    
    # Carrega os dados de população
    df_pop = pd.read_csv('./data/populacao-bahia.csv')

    # Carrega o mapa dos municípios da Bahia
    mapa_bahia = gpd.read_file("./data/bahia_municipios.json")
    
    print("Arquivos carregados com sucesso!")

except FileNotFoundError as e:
    print(f"Erro: Arquivo não encontrado. Verifique se o nome está correto: {e.filename}")
    exit()

# =============================================================================
# PASSO 3: LIMPAR E PREPARAR OS DADOS
# =============================================================================
def preparar_dados(df, coluna_valor):
    """Função para limpar e preparar os dataframes de óbitos e população."""
    df.rename(columns={df.columns[0]: 'municipio_info'}, inplace=True)
    df = df[df['municipio_info'].str.contains('IGNORADO') == False].copy()
    df['cod_municipio'] = df['municipio_info'].str.extract(r'(\d+)').astype(int)
    df[coluna_valor] = pd.to_numeric(df[coluna_valor], errors='coerce').fillna(0).astype(int)
    df['Ano'] = df['Ano'].astype(int)
    return df[['cod_municipio', 'Ano', coluna_valor]]

print("\nPreparando dados de óbitos e população...")
df_obitos_prep = preparar_dados(df_obitos, 'Óbitos')
df_pop_prep = preparar_dados(df_pop, 'População')

# =============================================================================
# PASSO 4: UNIR DADOS DE ÓBITOS E POPULAÇÃO
# =============================================================================
print("\nUnindo dados de óbitos e população por município e ano...")
df_completo = pd.merge(df_obitos_prep, df_pop_prep, on=['cod_municipio', 'Ano'], how='inner')

# =============================================================================
# PASSO 5: CALCULAR A TAXA DE MORTALIDADE AGREGADA
# =============================================================================
print("\nCalculando a taxa de mortalidade agregada por 100 mil habitantes...")
df_agregado = df_completo.groupby('cod_municipio').agg(
    total_obitos=('Óbitos', 'sum'),
    total_populacao=('População', 'sum')
).reset_index()

df_agregado['taxa_mortalidade'] = 0.0 
df_agregado.loc[df_agregado['total_populacao'] > 0, 'taxa_mortalidade'] = \
    (df_agregado['total_obitos'] / df_agregado['total_populacao']) * 100000

# =============================================================================
# PASSO 6: UNIR TAXA COM O MAPA
# =============================================================================
print("\nUnindo dados da taxa de mortalidade com o mapa...")
mapa_bahia['cod_municipio'] = mapa_bahia['id'].str[:-1].astype(int)
mapa_com_taxa = mapa_bahia.merge(
    df_agregado[['cod_municipio', 'taxa_mortalidade']],
    on='cod_municipio',
    how='left'
)
mapa_com_taxa['taxa_mortalidade'] = mapa_com_taxa['taxa_mortalidade'].fillna(0)

# =============================================================================
# PASSO 7: CRIAR E EXIBIR O MAPA DE TAXA DE MORTALIDADE
# =============================================================================
print("\nA gerar o mapa coroplético...")
fig, ax = plt.subplots(1, 1, figsize=(12, 12))

mapa_com_taxa.plot(
    column='taxa_mortalidade',
    cmap='Reds',
    linewidth=0.5,
    ax=ax,
    edgecolor='0.8',
    legend=True,
    legend_kwds={
        'label': "Taxa de Mortalidade por 100 mil Habitantes",
        'orientation': "horizontal",
        'shrink': 0.6
    }
)

ax.axis('off')
ax.set_title(
    'Taxa de Mortalidade por Diabetes na Bahia (2010-2022)',
    fontdict={'fontsize': '16', 'fontweight': 'bold'}
)

plt.savefig("mapa_taxa_mortalidade_bahia.png", dpi=300, bbox_inches='tight')
plt.show()

# =============================================================================
# NOVO PASSO 8: EXPORTAR O DATAFRAME FINAL PARA CSV
# =============================================================================
# Documentação:
# Selecionamos as colunas de interesse (excluindo a geometria) e usamos a função
# .to_csv() para guardar os dados.
# 'index=False' evita que o índice do dataframe seja escrito no ficheiro.
# 'sep=';'' define o ponto e vírgula como separador, que é bom para abrir em Excel.
# 'encoding='utf-8-sig'' garante a compatibilidade com acentos.

print("\nExportando os dados finais para o ficheiro 'dados_finais_taxa_mortalidade.csv'...")

# Cria um dataframe para exportação sem a coluna de geometria
df_para_exportar = mapa_com_taxa.drop(columns='geometry')

# Adiciona o nome do município ao dataframe para facilitar a identificação
df_para_exportar = df_para_exportar.rename(columns={'name': 'nome_municipio'})

# Seleciona e reordena as colunas para o ficheiro final
colunas_finais = ['cod_municipio', 'nome_municipio', 'taxa_mortalidade']
df_para_exportar = df_para_exportar[colunas_finais]

# Salva o ficheiro
df_para_exportar.to_csv('dados_finais_taxa_mortalidade.csv', index=False, sep=';', encoding='utf-8-sig')

print("\nExportação concluída com sucesso!")
print("Programa finalizado!")