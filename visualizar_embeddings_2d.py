import pandas as pd
import numpy as np
import os
import webbrowser
import plotly.express as px
from sklearn.manifold import TSNE
from sklearn.decomposition import TruncatedSVD
from analises.analise_subjetivas.kmeans_clustering import (
    executar_pipeline_kmeans,
    vetorizar_e_gerar_embeddings
)

def gerar_grafico_dispersao_2d(file_path="ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx", output_html="dispersao_embeddings_2d.html"):
    if not os.path.exists(file_path):
        print(f"Erro: Arquivo '{file_path}' não encontrado.")
        return

    col_pergunta = "Em sua opinião, o que falta na nossa comunidade de fé?"
    print(f"1. Carregando planilha '{file_path}'...")
    df = pd.read_excel(file_path)

    print(f"2. Executando agrupamento K-Means nos Embeddings para '{col_pergunta}'...")
    res = executar_pipeline_kmeans(df, col_pergunta, k_max=20)
    if not res:
        print("Erro: Não foi possível processar os embeddings para a pergunta.")
        return

    df_clustered = res['df_clustered']
    textos = df_clustered[col_pergunta].tolist()

    print("3. Extraindo vetores de embeddings semânticos...")
    X_embeddings, X_tfidf, vectorizer, feature_names = vetorizar_e_gerar_embeddings(textos)

    print("4. Reduzindo dimensões dos embeddings para 2D via t-SNE (t-Distributed Stochastic Neighbor Embedding)...")
    # t-SNE projeta vetores de alta dimensão em um plano 2D preservando a proximidade semântica
    n_samples = X_embeddings.shape[0]
    perplexity = min(30, max(5, n_samples // 4))
    
    tsne = TSNE(n_components=2, perplexity=perplexity, random_state=42, init='pca', learning_rate='auto')
    coords_2d = tsne.fit_transform(X_embeddings)

    df_clustered['Dimensão 1 (t-SNE)'] = coords_2d[:, 0]
    df_clustered['Dimensão 2 (t-SNE)'] = coords_2d[:, 1]
    
    # Preparar texto formatado para o Hover no gráfico
    df_clustered['Texto Hover'] = df_clustered[col_pergunta].apply(lambda t: str(t)[:150] + ("..." if len(str(t)) > 150 else ""))

    print("5. Gerando gráfico interativo Plotly...")
    fig = px.scatter(
        df_clustered,
        x='Dimensão 1 (t-SNE)',
        y='Dimensão 2 (t-SNE)',
        color='Tópico K-Means (Embeddings)',
        hover_name='Texto Hover',
        hover_data={
            'Qual a sua comunidade?': True,
            'Dimensão 1 (t-SNE)': False,
            'Dimensão 2 (t-SNE)': False
        },
        title=f"Dispersão 2D Semântica das Respostas - '{col_pergunta}'",
        template='plotly_dark',
        height=850
    )

    fig.update_traces(marker=dict(size=9, opacity=0.85, line=dict(width=1, color='white')))
    fig.update_layout(
        legend_title_text='Tópicos K-Means Descobertos',
        font=dict(size=13),
        margin=dict(l=40, r=40, t=60, b=40)
    )

    print(f"6. Salvando arquivo HTML interativo em '{output_html}'...")
    fig.write_html(output_html)

    abs_path = os.path.abspath(output_html)
    print(f"✓ Sucesso! Gráfico gerado em: file://{abs_path}")
    
    # Abrir no navegador padrão
    try:
        webbrowser.open(f"file://{abs_path}")
    except Exception as e:
        print(f"Aviso: Não foi possível abrir o navegador automaticamente ({e}). Abra o arquivo {abs_path} manualmente.")

if __name__ == "__main__":
    gerar_grafico_dispersao_2d()
