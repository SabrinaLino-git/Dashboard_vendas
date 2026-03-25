import pandas as pd
import numpy as np
import streamlit as slt
import plotly.express as px

COR_PRINCIPAL = '#5e17eb'
PALETA_ROXO = [
    '#5e17eb',
    '#7c3aed',
    '#a855f2',
    '#c4b5fd',
    '#e9d5ff'
]

@slt.cache_data
def carregar_dados(caminho_arquivo):
    df = pd.read_csv(caminho_arquivo)

    
    df['Receita_Total'] = pd.to_numeric(df['Receita_Total'], errors='coerce')
    df['Quantidade'] = pd.to_numeric(df['Quantidade'], errors='coerce')

    # tratar possíveis NaN
    df['Receita_Total'] = df['Receita_Total'].fillna(0)
    df['Quantidade'] = df['Quantidade'].fillna(0)

    df['Data'] = pd.to_datetime(df['Data'])
    df['Ano'] = df['Data'].dt.year
    df['Mes_num'] = df['Data'].dt.month

    meses_pt = {
        1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril',
        5: 'Maio', 6: 'Junho', 7: 'Julho', 8: 'Agosto', 9: 'Setembro',
        10: 'Outubro', 11: 'Novembro', 12: 'Dezembro'
    }

    df['Mês'] = df['Mes_num'].map(meses_pt)
    df['Ano_Mês'] = df['Data'].dt.to_period('M').astype(str)

    return df


df = carregar_dados('datasets/vendas_dashboard_python.xlsx - Sheet1.csv')

# CONFIG
slt.set_page_config(
    page_title='Dashboard de vendas - Python',
    layout='wide'
)

slt.title('Dashboard de vendas')
slt.caption('Criando em Python + Streamlit um dash que lê direto do CSV')
slt.caption('Inspirado em um vídeo educacional do canal Dominando Python')
slt.markdown('---')

# SIDEBAR
slt.sidebar.header('Filtros')

vendedores = slt.sidebar.multiselect(
    'Vendedor:',
    options=sorted(df['Vendedor'].unique()),
    default=sorted(df['Vendedor'].unique())
)

categorias = slt.sidebar.multiselect(
    'Categoria:',
    options=sorted(df['Categoria'].unique()),
    default=sorted(df['Categoria'].unique())
)

canais = slt.sidebar.multiselect(
    'Canal:',
    options=sorted(df['Canal'].unique()),
    default=sorted(df['Canal'].unique())
)

regioes = slt.sidebar.multiselect(
    'Região:',
    options=sorted(df['Região'].unique()),
    default=sorted(df['Região'].unique())
)

df_filtrado = df[
    (df['Vendedor'].isin(vendedores)) &
    (df['Categoria'].isin(categorias)) &
    (df['Canal'].isin(canais)) &
    (df['Região'].isin(regioes))
]

if df_filtrado.empty:
    slt.warning("Nenhum dado encontrado, ajuste o filtro")
    slt.stop()

# MÉTRICAS
receita_total = df_filtrado['Receita_Total'].sum()
qtd_total = df_filtrado['Quantidade'].sum()


ticket_medio = (receita_total / qtd_total) if qtd_total > 0 else 0

receita_txt = f'R$ {receita_total:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
ticket_txt = f'R$ {ticket_medio:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')

col1, col2, col3 = slt.columns(3)

with col1:
    slt.metric('Receita Total', receita_txt)

with col2:
    slt.metric('Quantidade vendida', int(qtd_total))

with col3:
    slt.metric('Ticket Médio', ticket_txt)

slt.markdown('---')

# GRÁFICOS
col_linha, col_pizza = slt.columns(2)

with col_linha:
    slt.subheader('Receita total por mês')

    receita_mes = df_filtrado.groupby('Ano_Mês')['Receita_Total'].sum().reset_index()
    receita_mes = receita_mes.sort_values('Ano_Mês')

    fig_linha = px.line(
        receita_mes,
        x='Ano_Mês',
        y='Receita_Total',
        markers=True,
        labels={'Ano_Mês': 'Ano-Mês', 'Receita_Total': 'Receita (R$)'},
        title="",
        color_discrete_sequence=[COR_PRINCIPAL],
        height=320
    )

    
    fig_linha.update_traces(line=dict(width=3), marker=dict(size=7))

    
    slt.plotly_chart(fig_linha, use_container_width=True)

with col_pizza:
    slt.subheader('Participação por canal de vendas')

    receita_canal = df_filtrado.groupby('Canal')['Receita_Total'].sum().reset_index()

    fig_pizza = px.pie(
        receita_canal,
        names='Canal',
        values='Receita_Total',
        title='',
        color='Canal',
        color_discrete_sequence=PALETA_ROXO,
        height=320
    )

    fig_pizza.update_traces(textposition='inside', textinfo='percent+label')
    slt.plotly_chart(fig_pizza, use_container_width=True)

col_cat, col_prod = slt.columns(2)

with col_cat:
    slt.subheader('Receita gerada por produtos')

    receita_categoria = df_filtrado.groupby('Produto')['Receita_Total'].sum().reset_index()

    fig_barras_cat = px.bar(
        receita_categoria,
        x='Produto',
        y='Receita_Total',
        text_auto='.2s',
        title='',
        color='Produto',
        color_discrete_sequence=PALETA_ROXO,
        height=320
    )

    slt.plotly_chart(fig_barras_cat, use_container_width=True)

with col_prod:
    slt.subheader('Top 5 vendedores por receita')

    receita_produto = (
        df_filtrado.groupby('Vendedor')['Receita_Total']
        .sum()
        .reset_index()
        .sort_values('Receita_Total', ascending=False)
        .head(5)
    )

    fig_barras_prod = px.bar(
        receita_produto,
        x='Receita_Total',
        y='Vendedor',
        orientation='h',
        text_auto='.2s',
        title='',
        color='Vendedor',
        color_discrete_sequence=PALETA_ROXO,
        height=320
    )

    slt.plotly_chart(fig_barras_prod, use_container_width=True)    

with slt.expander('Acesso a tabela de vendas'):
    slt.dataframe(df_filtrado.sort_values('Data'), use_container_width=True)