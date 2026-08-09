import streamlit as st
import pandas as pd
import plotly.express as px
import os

def render_pastorais_unicas_view(df_filtered: pd.DataFrame = None):
    st.header("Mapeamento e Normalização de Pastorais Únicas")
    st.write("Processamento dinâmico em tempo real das respostas para identificar e agrupar grupos, pastorais e movimentos únicos na Área Missionária.")
    
    col_p1, col_p2 = st.columns([1.3, 1])
    
    col_qual = 'Se sim, qual?'
    
    # Gerar gráfico Plotly dinâmico a partir do df_filtered
    df_pastorais = None
    if df_filtered is not None and col_qual in df_filtered.columns:
        valid_series = df_filtered[col_qual].dropna().astype(str)
        groups = []
        for val in valid_series:
            for g in val.split(';'):
                g_clean = g.strip()
                if g_clean:
                    groups.append(g_clean)
                    
        if groups:
            counts = pd.Series(groups).value_counts().reset_index()
            counts.columns = ['Pastoral / Grupo', 'Quantidade']
            df_pastorais = counts
            
    with col_p1:
        if df_pastorais is not None and not df_pastorais.empty:
            fig = px.bar(
                df_pastorais.head(15),
                x='Quantidade',
                y='Pastoral / Grupo',
                orientation='h',
                color='Quantidade',
                color_continuous_scale='Blues',
                text='Quantidade'
            )
            fig.update_layout(yaxis=dict(autorange="reversed"))
            fig.update_traces(textposition='outside')
            st.plotly_chart(fig, width='stretch')
        else:
            st.info("Nenhuma pastoral cadastrada para os filtros selecionados.")
            
    with col_p2:
        csv_pastorais = "analises/analise_pastorais_unicas/mapeamento_pastorais_unicas.csv"
        if df_pastorais is not None and not df_pastorais.empty:
            st.subheader("Tabela de Grupos Mapeados")
            st.dataframe(df_pastorais, width='stretch')
        elif os.path.exists(csv_pastorais):
            st.subheader("Tabela de Grupos Mapeados")
            df_p_csv = pd.read_csv(csv_pastorais)
            st.dataframe(df_p_csv, width='stretch')
