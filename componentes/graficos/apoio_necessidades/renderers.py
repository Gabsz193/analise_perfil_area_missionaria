import streamlit as st
import pandas as pd
import plotly.express as px

def render_apoio_charts(df_filtered: pd.DataFrame):
    st.header("Necessidades, Demandas e Formação Familiar")
    
    col_e, col_f = st.columns(2)
    
    with col_e:
        st.subheader("Áreas de Apoio Mais Solicitadas")
        if 'Você sente necessidade de apoio em algum área?' in df_filtered.columns:
            df_apoio = df_filtered['Você sente necessidade de apoio em algum área?'].value_counts().head(10).reset_index()
            df_apoio.columns = ['Área de Apoio', 'Famílias']
            fig_apoio = px.bar(df_apoio, x='Famílias', y='Área de Apoio', orientation='h',
                               color='Famílias', color_continuous_scale='Purples')
            st.plotly_chart(fig_apoio, width='stretch')

        st.subheader("Condições Especiais nas Famílias")
        if 'Em sua família existe...' in df_filtered.columns:
            df_cond = df_filtered['Em sua família existe...'].value_counts().head(10).reset_index()
            df_cond.columns = ['Condição Familiar', 'Ocorrências']
            fig_cond = px.bar(df_cond, x='Ocorrências', y='Condição Familiar', orientation='h',
                              color='Ocorrências', color_continuous_scale='Oranges')
            st.plotly_chart(fig_cond, width='stretch')

    with col_f:
        st.subheader("Interesse em Atividades e Projetos")
        if 'Você participaria de ...' in df_filtered.columns:
            df_part = df_filtered['Você participaria de ...'].value_counts().head(10).reset_index()
            df_part.columns = ['Atividade', 'Interessados']
            fig_part = px.bar(df_part, x='Interessados', y='Atividade', orientation='h',
                              color='Interessados', color_continuous_scale='Teal')
            st.plotly_chart(fig_part, width='stretch')
