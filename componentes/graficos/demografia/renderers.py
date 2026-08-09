import streamlit as st
import pandas as pd
import plotly.express as px

def render_demographics_charts(df_filtered: pd.DataFrame):
    st.header("Perfil Demográfico e Socioeconômico")
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.subheader("Distribuição por Comunidade")
        df_com = df_filtered['Qual a sua comunidade?'].value_counts().reset_index()
        df_com.columns = ['Comunidade', 'Quantidade']
        fig_com = px.pie(df_com, names='Comunidade', values='Quantidade', hole=0.4,
                         color_discrete_sequence=px.colors.qualitative.Set3)
        st.plotly_chart(fig_com, width='stretch')

        st.subheader("Escolaridade")
        df_esc = df_filtered['Escolaridade'].value_counts().reset_index()
        df_esc.columns = ['Escolaridade', 'Quantidade']
        fig_esc = px.bar(df_esc, x='Quantidade', y='Escolaridade', orientation='h',
                         color='Quantidade', color_continuous_scale='Blues')
        st.plotly_chart(fig_esc, width='stretch')

    with col_b:
        st.subheader("Faixa Etária")
        df_idade = df_filtered['Faixa etária'].value_counts().reset_index()
        df_idade.columns = ['Faixa Etária', 'Quantidade']
        fig_idade = px.bar(df_idade, x='Faixa Etária', y='Quantidade',
                           color='Faixa Etária', color_discrete_sequence=px.colors.qualitative.Bold)
        st.plotly_chart(fig_idade, width='stretch')

        st.subheader("Renda Familiar (Salários Mínimos)")
        df_renda = df_filtered['Renda familiar (em salários mínimos)'].value_counts().reset_index()
        df_renda.columns = ['Renda', 'Quantidade']
        fig_renda = px.pie(df_renda, names='Renda', values='Quantidade',
                           color_discrete_sequence=px.colors.sequential.RdBu)
        st.plotly_chart(fig_renda, width='stretch')
