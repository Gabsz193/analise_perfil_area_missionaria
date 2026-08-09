import streamlit as st
import pandas as pd
import plotly.express as px

def render_dizimo_agentes_view(df_filtered: pd.DataFrame = None):
    st.header("Análise Cruzada: Dizimistas vs. Agentes de Pastoral")
    st.write("Cruzamento de dados em tempo real entre quem contribui com o dízimo e quem participa ativamente de grupos, pastorais ou movimentos.")
    
    if df_filtered is None or df_filtered.empty:
        st.info("Nenhum dado disponível para os filtros selecionados.")
        return

    col_dizimista = 'Você é dizimista?'
    col_pastoral = 'Participa de algum grupo, pastoral ou movimento?'
    col_comunidade = 'Qual a sua comunidade?'

    if not all(col in df_filtered.columns for col in [col_dizimista, col_pastoral, col_comunidade]):
        st.warning("Colunas necessárias para esta análise não foram encontradas.")
        return

    df_sub = df_filtered.dropna(subset=[col_dizimista, col_pastoral, col_comunidade]).copy()
    
    def categorizar_perfil(row):
        diz = str(row[col_dizimista]).strip()
        pas = str(row[col_pastoral]).strip()
        if diz == 'Sim' and pas == 'Sim':
            return 'Dizimista & Em Pastoral'
        elif diz == 'Sim' and pas == 'Não':
            return 'Dizimista Apenas'
        elif diz == 'Não' and pas == 'Sim':
            return 'Em Pastoral Apenas (Não Dizimista)'
        else:
            return 'Não Dizimista & Sem Pastoral'

    df_sub['Perfil_Engajamento'] = df_sub.apply(categorizar_perfil, axis=1)
    
    col_g, col_h = st.columns(2)
    
    with col_g:
        st.subheader("Perfil de Engajamento por Comunidade")
        df_group = df_sub.groupby([col_comunidade, 'Perfil_Engajamento']).size().reset_index(name='Quantidade')
        
        color_map = {
            'Dizimista & Em Pastoral': '#2ca02c',
            'Dizimista Apenas': '#1f77b4',
            'Em Pastoral Apenas (Não Dizimista)': '#ff7f0e',
            'Não Dizimista & Sem Pastoral': '#d62728'
        }
        
        fig1 = px.bar(
            df_group,
            x=col_comunidade,
            y='Quantidade',
            color='Perfil_Engajamento',
            color_discrete_map=color_map,
            barmode='stack',
            text='Quantidade'
        )
        fig1.update_traces(textposition='inside')
        st.plotly_chart(fig1, width='stretch')

    with col_h:
        st.subheader("Taxa de Dizimistas entre os Agentes de Pastoral")
        df_agentes = df_sub[df_sub[col_pastoral] == 'Sim']
        
        if not df_agentes.empty:
            df_tx = df_agentes.groupby(col_comunidade)[col_dizimista].apply(
                lambda s: (s == 'Sim').mean() * 100
            ).reset_index(name='% Dizimistas')
            
            df_tx_counts = df_agentes.groupby(col_comunidade).agg(
                Total=('Tipo de Preenchimento', 'count'),
                Dizimistas=(col_dizimista, lambda s: (s == 'Sim').sum())
            ).reset_index()
            
            df_merged = pd.merge(df_tx, df_tx_counts, on=col_comunidade)
            df_merged['Texto'] = df_merged.apply(lambda r: f"{r['Dizimistas']} de {r['Total']} ({r['% Dizimistas']:.1f}%)", axis=1)
            
            fig2 = px.bar(
                df_merged,
                x=col_comunidade,
                y='% Dizimistas',
                color=col_comunidade,
                text='Texto',
                color_discrete_sequence=px.colors.qualitative.Dark2
            )
            fig2.update_traces(textposition='outside')
            fig2.update_layout(yaxis_range=[0, 115])
            st.plotly_chart(fig2, width='stretch')
        else:
            st.info("Nenhum agente de pastoral encontrado com os filtros atuais.")
