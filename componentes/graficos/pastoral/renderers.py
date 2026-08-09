import streamlit as st
import pandas as pd
import plotly.express as px

def render_pastoral_charts(df_filtered: pd.DataFrame):
    st.header("Vivência Pastoral e Sacramental")
    
    col_c, col_d = st.columns(2)
    
    with col_c:
        st.subheader("Recebimento dos Sacramentos")
        sacramentos_cols = ['Vivência sacramental - Batismo', 'Primeira Comunhão', 'Crisma', 'Matrimônio']
        sac_data = []
        for sac in sacramentos_cols:
            if sac in df_filtered.columns:
                sim_count = (df_filtered[sac] == 'Sim').sum()
                sac_data.append({'Sacramento': sac.replace('Vivência sacramental - ', ''), 'Sim': sim_count, 'Total': len(df_filtered)})
        
        df_sac = pd.DataFrame(sac_data)
        if not df_sac.empty:
            df_sac['% Concluído'] = (df_sac['Sim'] / df_sac['Total'] * 100).round(1)
            fig_sac = px.bar(df_sac, x='Sacramento', y='% Concluído', text='% Concluído',
                             color='% Concluído', color_continuous_scale='Greens')
            fig_sac.update_traces(texttemplate='%{text}%', textposition='outside')
            st.plotly_chart(fig_sac, width='stretch')

        st.subheader("Acolhimento na Igreja")
        if 'Você sente que a Igreja é acolhedora?' in df_filtered.columns:
            df_acolh = df_filtered['Você sente que a Igreja é acolhedora?'].fillna('Não Informado').value_counts().reset_index()
            df_acolh.columns = ['Resposta', 'Quantidade']
            fig_acolh = px.pie(df_acolh, names='Resposta', values='Quantidade',
                               color_discrete_map={'Sim': '#2ca02c', 'Mais ou menos': '#ff7f0e', 'Não': '#d62728', 'Não Informado': '#d3d3d3'})
            st.plotly_chart(fig_acolh, width='stretch')

    with col_d:
        st.subheader("Frequência às Missas")
        if 'Com que frequência participa da missa?' in df_filtered.columns:
            df_freq = df_filtered['Com que frequência participa da missa?'].fillna('Não Informado').value_counts().reset_index()
            df_freq.columns = ['Frequência', 'Quantidade']
            fig_freq = px.bar(df_freq, x='Quantidade', y='Frequência', orientation='h',
                              color='Frequência', color_discrete_sequence=px.colors.qualitative.Pastel)
            st.plotly_chart(fig_freq, width='stretch')

        st.subheader("Contribuição do Dízimo")
        if 'Você é dizimista?' in df_filtered.columns:
            df_diz = df_filtered['Você é dizimista?'].fillna('Não Informado').value_counts().reset_index()
            df_diz.columns = ['Dizimista', 'Quantidade']
            fig_diz = px.pie(df_diz, names='Dizimista', values='Quantidade', hole=0.4,
                             color_discrete_map={'Sim': '#1f77b4', 'Não': '#aec7e8', 'Não Informado': '#d3d3d3'})
            st.plotly_chart(fig_diz, width='stretch')
