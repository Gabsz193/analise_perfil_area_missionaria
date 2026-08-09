import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.manifold import TSNE
from analises.analise_subjetivas.kmeans_clustering import (
    executar_pipeline_kmeans,
    vetorizar_e_gerar_embeddings
)

def render_kmeans_view(df_filtered: pd.DataFrame = None):
    st.header("Clustering Científico K-Means (Text Embeddings & Técnica do Joelho)")
    st.write("Agrupamento não supervisionado via Vetores TF-IDF Embeddings e busca automática do número ideal de tópicos ($K^*$) pela **Técnica do Joelho (Elbow Method)**, sem travamento rígido de categorias.")
    
    if df_filtered is None or df_filtered.empty:
        st.info("Nenhum dado disponível para o clustering K-Means.")
        return

    perguntas_opcoes = [
        "Em sua opinião, o que falta na nossa comunidade de fé?",
        "O que mais lhe atrai na Igreja?",
        "Você tem alguma sugestão para que a Igreja seja mais acolhedores?",
        "Sugestão:",
        "Em que impacta a igreja na sua experiência espiritual?",
        "Há algum serviço que você gostaria de ver na programação da Igreja?",
        "Alguma outra sugestão?"
    ]

    col_p1, col_p2, col_p3 = st.columns([2, 1, 1])

    with col_p1:
        pergunta_selecionada = st.selectbox(
            "Selecione a Pergunta Subjetiva:",
            options=perguntas_opcoes,
            index=0
        )

    with col_p2:
        max_k_slider = st.slider(
            "Busca Máxima do Joelho (K Max):",
            min_value=5,
            max_value=25,
            value=20,
            help="Define o limite superior de clusters avaliados pela Técnica do Joelho."
        )

    with col_p3:
        usar_k_manual = st.checkbox("Forçar K Manual", value=False)
        if usar_k_manual:
            k_manual_input = st.number_input("Número de Tópicos (K):", min_value=2, max_value=25, value=12)
        else:
            k_manual_input = None

    if pergunta_selecionada not in df_filtered.columns:
        st.warning(f"A coluna '{pergunta_selecionada}' não foi encontrada nos dados.")
        return

    # Executar pipeline de ML K-Means
    with st.spinner("Vetorizando respostas e calculando a curva do joelho (Elbow Method)..."):
        res_ml = executar_pipeline_kmeans(
            df_filtered, 
            pergunta_selecionada, 
            k_max=max_k_slider, 
            k_manual=k_manual_input
        )

    if not res_ml:
        st.warning("Poucas respostas textuais válidas para executar o algoritmo K-Means nesta pergunta.")
        return

    df_clustered = res_ml['df_clustered'].copy()
    res_joelho = res_ml['res_joelho']
    k_usado = res_ml['k_usado']
    optimal_k = res_joelho['optimal_k']
    k_vals = res_joelho['k_values']
    inertias = res_joelho['inertias']
    sil_scores = res_joelho['silhouette_scores']

    # 1. Métricas da Modelagem ML
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    with col_m1:
        if usar_k_manual:
            st.metric("Tópicos Gerados (Manual)", f"K = {k_usado}")
        else:
            st.metric("K Ideal (Técnica do Joelho)", f"K* = {k_usado}")
    with col_m2:
        idx_opt = k_vals.index(k_usado) if k_usado in k_vals else 0
        sil_opt = sil_scores[idx_opt] if idx_opt < len(sil_scores) else 0.0
        st.metric("Silhouette Score", f"{sil_opt:.3f}")
    with col_m3:
        ine_opt = inertias[idx_opt] if idx_opt < len(inertias) else 0.0
        st.metric("Inércia WCSS", f"{ine_opt:.1f}")
    with col_m4:
        st.metric("Respostas Clustered", res_ml['total_respostas'])

    st.markdown("---")

    col_top_name = 'Tópico K-Means (Embeddings)'
    col_comunidade = 'Qual a sua comunidade?'

    # 2. Mapa de Dispersão 2D Semântico (t-SNE Embeddings)
    st.subheader("Mapa de Dispersão 2D Semântico dos Clusters (t-SNE Embeddings)")
    st.caption("Passe o cursor do mouse sobre qualquer ponto para visualizar a resposta textual completa do fiel e a sua comunidade.")

    with st.spinner("Calculando projeção 2D via t-SNE..."):
        textos = df_clustered[pergunta_selecionada].tolist()
        X_embeddings, _, _, _ = vetorizar_e_gerar_embeddings(textos)
        
        n_samples = X_embeddings.shape[0]
        perplexity = min(30, max(5, n_samples // 4))
        
        tsne = TSNE(n_components=2, perplexity=perplexity, random_state=42, init='pca', learning_rate='auto')
        coords_2d = tsne.fit_transform(X_embeddings)
        
        df_clustered['Dimensão 1 (t-SNE)'] = coords_2d[:, 0]
        df_clustered['Dimensão 2 (t-SNE)'] = coords_2d[:, 1]
        df_clustered['Texto Hover'] = df_clustered[pergunta_selecionada].apply(lambda t: str(t)[:150] + ("..." if len(str(t)) > 150 else ""))

    fig_2d = px.scatter(
        df_clustered,
        x='Dimensão 1 (t-SNE)',
        y='Dimensão 2 (t-SNE)',
        color=col_top_name,
        hover_name='Texto Hover',
        hover_data={
            col_comunidade: True if col_comunidade in df_clustered.columns else False,
            'Dimensão 1 (t-SNE)': False,
            'Dimensão 2 (t-SNE)': False
        },
        height=650
    )
    fig_2d.update_traces(marker=dict(size=10, opacity=0.85, line=dict(width=1, color='white')))
    fig_2d.update_layout(
        legend_title_text='Tópicos K-Means Descobertos',
        xaxis_title="Dimensão 1 (t-SNE)",
        yaxis_title="Dimensão 2 (t-SNE)"
    )
    st.plotly_chart(fig_2d, width='stretch')

    st.markdown("---")

    # 3. Gráfico da Técnica do Joelho (Elbow Curve) e Silhouette
    col_g1, col_g2 = st.columns([1, 1])
    
    with col_g1:
        st.subheader(f"Gráfico da Técnica do Joelho (K de 2 a {max_k_slider})")
        st.caption("Identificação do número ideal de tópicos granulares que minimizam o agrupamento genérico.")
        
        fig_elbow = go.Figure()
        fig_elbow.add_trace(go.Scatter(
            x=k_vals,
            y=inertias,
            mode='lines+markers',
            name='Inércia (WCSS)',
            line=dict(color='#1f77b4', width=3),
            marker=dict(size=8, color='#1f77b4')
        ))
        
        if k_usado in k_vals:
            fig_elbow.add_trace(go.Scatter(
                x=[k_usado],
                y=[ine_opt],
                mode='markers',
                name=f'K Selecionado ({k_usado})',
                marker=dict(size=16, color='#d62728', symbol='star')
            ))
            fig_elbow.add_vline(x=k_usado, line_dash="dash", line_color="#d62728")

        fig_elbow.update_layout(
            xaxis_title="Número de Clusters (K)",
            yaxis_title="Soma dos Quadrados Intra-Cluster (WCSS)",
            xaxis=dict(tickmode='linear', tick0=2, dtick=2),
            height=380,
            showlegend=True
        )
        st.plotly_chart(fig_elbow, width='stretch')

    with col_g2:
        st.subheader("Qualidade de Separação (Silhouette Score)")
        st.caption("Valores mais altos indicam grupos mais distintos e bem separados.")
        
        fig_sil = go.Figure()
        fig_sil.add_trace(go.Scatter(
            x=k_vals,
            y=sil_scores,
            mode='lines+markers',
            name='Silhouette Score',
            line=dict(color='#2ca02c', width=3),
            marker=dict(size=8, color='#2ca02c')
        ))
        if k_usado in k_vals:
            fig_sil.add_vline(x=k_usado, line_dash="dash", line_color="#d62728")

        fig_sil.update_layout(
            xaxis_title="Número de Clusters (K)",
            yaxis_title="Silhouette Score",
            xaxis=dict(tickmode='linear', tick0=2, dtick=2),
            height=380
        )
        st.plotly_chart(fig_sil, width='stretch')

    st.markdown("---")

    # 4. Gráfico de Distribuição dos Tópicos Granulares
    st.subheader(f"Distribuição dos {k_usado} Tópicos K-Means Descobertos")
    
    counts_topicos = df_clustered[col_top_name].value_counts().reset_index()
    counts_topicos.columns = ['Tópico Descoberto (K-Means)', 'Quantidade de Respostas']
    counts_topicos['% do Total'] = (counts_topicos['Quantidade de Respostas'] / len(df_clustered) * 100).round(1)

    chart_height = max(420, k_usado * 35)

    fig_top = px.bar(
        counts_topicos,
        x='Quantidade de Respostas',
        y='Tópico Descoberto (K-Means)',
        orientation='h',
        text=counts_topicos['% do Total'].apply(lambda p: f"{p:.1f}%"),
        color='Quantidade de Respostas',
        color_continuous_scale='Viridis',
        labels={'Quantidade de Respostas': 'Quantidade de Respostas', 'Tópico Descoberto (K-Means)': 'Tópico K-Means'}
    )
    fig_top.update_layout(yaxis=dict(autorange="reversed"), height=chart_height)
    fig_top.update_traces(textposition='outside')
    st.plotly_chart(fig_top, width='stretch')

    # 5. Distribuição dos Tópicos por Comunidade
    if col_comunidade in df_clustered.columns:
        st.subheader("Distribuição dos Tópicos por Comunidade")
        
        df_top_com = df_clustered.groupby([col_top_name, col_comunidade]).size().reset_index(name='Quantidade')
        
        fig_top_com = px.bar(
            df_top_com,
            x='Quantidade',
            y=col_top_name,
            color=col_comunidade,
            orientation='h',
            barmode='stack',
            color_discrete_sequence=px.colors.qualitative.Set1,
            labels={'Quantidade': 'Quantidade de Respostas', col_top_name: 'Tópico K-Means', col_comunidade: 'Comunidade'}
        )
        fig_top_com.update_layout(yaxis=dict(autorange="reversed"), height=chart_height)
        st.plotly_chart(fig_top_com, width='stretch')

    st.markdown("---")

    # 6. Tabela Interativa de Inspeção dos Tópicos K-Means
    st.subheader("Inspeção de Respostas Textuais por Tópico K-Means")
    
    topicos_lista = sorted(df_clustered[col_top_name].unique())
    topico_filtro = st.selectbox(
        "Filtrar por Tópico K-Means:",
        options=["Todos os Tópicos"] + topicos_lista
    )

    df_tabela = df_clustered.copy()
    if topico_filtro != "Todos os Tópicos":
        df_tabela = df_tabela[df_tabela[col_top_name] == topico_filtro]

    cols_exibir = ['ID', 'Qual a sua comunidade?', 'Cluster_ID', col_top_name, pergunta_selecionada]
    cols_existentes = [c for c in cols_exibir if c in df_tabela.columns]

    st.dataframe(
        df_tabela[cols_existentes].rename(columns={
            col_top_name: 'Tópico K-Means Atribuído',
            pergunta_selecionada: 'Resposta Original em Texto Livre'
        }),
        width='stretch',
        height=400
    )
