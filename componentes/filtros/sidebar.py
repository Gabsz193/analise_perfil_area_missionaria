import streamlit as st
import pandas as pd

def render_sidebar_filters(df: pd.DataFrame):
    st.sidebar.header("Filtros de Visualização")
    
    # Filtro por Comunidade
    comunidades = ["Todas"] + sorted([c for c in df['Qual a sua comunidade?'].dropna().unique() if isinstance(c, str)])
    selected_comunidade = st.sidebar.selectbox("Filtrar por Comunidade:", comunidades)
    
    # Filtro por Origem do Preenchimento (Fiel vs Agente)
    tipos_preenchimento = ["Todos", "Fiel (Digital)", "Agente (Papel)"]
    selected_tipo = st.sidebar.selectbox("Filtrar por Origem da Resposta:", tipos_preenchimento)
    
    # Aplicar filtros
    df_filtered = df.copy()
    if selected_comunidade != "Todas":
        df_filtered = df_filtered[df_filtered['Qual a sua comunidade?'] == selected_comunidade]
    
    if selected_tipo == "Fiel (Digital)":
        df_filtered = df_filtered[df_filtered['Tipo de Preenchimento'] == 'Fiel']
    elif selected_tipo == "Agente (Papel)":
        df_filtered = df_filtered[df_filtered['Tipo de Preenchimento'] == 'Agente']
        
    return df_filtered, selected_comunidade, selected_tipo
