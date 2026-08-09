import pandas as pd
import numpy as np
import re
import os
import nltk

from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from kneed import KneeLocator

# Garantir carregamento das Stopwords oficiais em Português via NLTK
try:
    NLTK_STOPWORDS_PT = set(stopwords.words('portuguese'))
except Exception:
    nltk.download('stopwords', quiet=True)
    NLTK_STOPWORDS_PT = set(stopwords.words('portuguese'))

# Adicionar palavras de preenchimento e termos domínio-genéricos
DOMAIN_FILLER_WORDS = {
    'nada', 'nao', 'sim', 'tudo', 'bom', 'boa', 'otimo', 'otima', 'igreja', 'comunidade',
    'respondeu', 'informado', 'informou', 'resposta', 'comentario', 'sugestao', 'opinar',
    'opniao', 'sabe', 'sei', 'informa', 'declarar', 'momento', 'ordem', 'afirmar', 'certo',
    'perfeito', 'pra', 'mim', 'esta', 'observando', 'principio', 'nenhuma', 'nenhum',
    'acho', 'recente', 'consigo', 'avaliar', 'precisao', 'ver', 'ta', 'nda', 'pessoas',
    'falta', 'faltando', 'mais', 'muito', 'ter', 'fazer', 'ser', 'ver', 'forma', 'modo',
    'fieis', 'fiel', 'igrejas'
}

STOP_WORDS_PT = list(NLTK_STOPWORDS_PT.union(DOMAIN_FILLER_WORDS))

FILTER_GENERIC_PATTERNS = [
    r'^para mim esta ok$', r'^pra mim esta ok$', r'^para mim esta tudo ok$', r'^esta ok$', r'^ta ok$', r'^ok$', r'^ok\.$',
    r'^nao sei afirmar$', r'^nao sei$', r'^nao sei dizer$', r'^nao sei opinar$', r'^nao sei opnar$', r'^nao sei responder$', r'^sem opiniao$',
    r'^pra mim esta tudo certo$', r'^para mim esta tudo certo$', r'^ta tudo certo$', r'^tudo certo$', r'^tudo ok$', r'^tudo em ordem$', r'^tudo muito bom$', r'^tudo perfeito$', r'^tudo bem$',
    r'^estou observando$', r'^a principio nada$', r'^a principio nada\.$', r'^nenhuma$', r'^nenhum$',
    r'^acho que esta otimo$', r'^esta otimo$', r'^otimo$', r'^otima$',
    r'^eu recente nao consigo avaliar com precisao$', r'^recente nao consigo avaliar com precisao$', r'^nao consigo avaliar$', r'^recente$',
    r'^ao meu ver nada$', r'^ao meu ver nada\.$',
    r'^n/a$', r'^na$', r'^n a$', r'^n/d$', r'^nd$', r'^nil$', r'^none$', r'^null$', r'^nda$', r'^n d a$', r'^nada a declarar$', r'^por enquanto nada$',
    r'^nada a sugerir$', r'^sem comentarios$', r'^sem comentario$', r'^nada$', r'^nao informado$', r'^sem resposta$', r'^nao respondeu$', r'^nao$',
    r'.*primeira vez que participo.*', r'.*nao vejo algo que falta.*', r'.*acho que nao falta nada.*',
    r'.*dificil opinar.*', r'.*esta tudo correto.*', r'.*recem chegada.*', r'.*caminhando bem.*',
    r'.*nao tinha pagina 4.*', r'.*gosto de tudo na nossa igreja.*', r'.*sou de fora.*'
]

def normalizar_texto_ml(text):
    if pd.isna(text):
        return ""
    s = str(text).lower().strip()
    s = re.sub(r'[ãáâà]', 'a', s)
    s = re.sub(r'[éêè]', 'e', s)
    s = re.sub(r'[íîì]', 'i', s)
    s = re.sub(r'[õóôò]', 'o', s)
    s = re.sub(r'[úûù]', 'u', s)
    s = re.sub(r'[ç]', 'c', s)
    s = re.sub(r'[^a-z0-9\s/]', ' ', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip()

def eh_texto_generico(text_clean):
    if not text_clean or len(text_clean) <= 3:
        return True
    for pat in FILTER_GENERIC_PATTERNS:
        if re.search(pat, text_clean):
            return True
            
    if re.search(r'\b(nda|n d a|nao|nada|nenhuma|nenhum)\b', text_clean):
        words = text_clean.split()
        if len(words) <= 3 and any(w in ['nao', 'nda', 'nada', 'nenhuma', 'nenhum', 'sem', 'tenho', 'sei'] for w in words):
            return True

    generic_subphrases = [
        'para mim esta ok', 'pra mim esta ok', 'pra mim esta tudo certo', 'ta tudo certo',
        'nao sei afirmar', 'nao sei opnar', 'nao sei opinar', 'estou observando',
        'a principio nada', 'acho que esta otimo', 'nao consigo avaliar', 'ao meu ver nada',
        'tudo em ordem', 'tudo ok', 'tudo certo', 'sem comentarios', 'nenhuma', 'nenhum',
        'primeira vez que participo', 'nao vejo algo que falta', 'acho que nao falta nada',
        'dificil opinar', 'esta tudo correto', 'recem chegada', 'caminhando bem',
        'nao tinha pagina 4', 'gosto de tudo na nossa igreja', 'sou de fora'
    ]
    if any(phrase in text_clean for phrase in generic_subphrases):
        return True
    return False

def vetorizar_e_gerar_embeddings(textos_lista, min_df=1, max_df=0.5):
    textos_limpos = [normalizar_texto_ml(t) for t in textos_lista]
    
    # 1. Matriz de TF-IDF com Sublinear Scaling e Stopwords Oficiais do NLTK em Português
    vectorizer = TfidfVectorizer(
        stop_words=STOP_WORDS_PT,
        ngram_range=(1, 2),
        min_df=min_df,
        max_df=max_df,
        sublinear_tf=True
    )
    X_tfidf = vectorizer.fit_transform(textos_limpos)
    feature_names = np.array(vectorizer.get_feature_names_out())

    # 2. Redução Semântica Densa (Latent Semantic Analysis via TruncatedSVD)
    n_samples, n_features = X_tfidf.shape
    if n_features > 5 and n_samples > 5:
        n_comp = min(20, n_features - 1, n_samples - 1)
        svd = TruncatedSVD(n_components=n_comp, random_state=42)
        X_dense = svd.fit_transform(X_tfidf)
        X_embeddings = normalize(X_dense, norm='l2')
    else:
        X_embeddings = normalize(X_tfidf.toarray(), norm='l2')
    
    return X_embeddings, X_tfidf, vectorizer, feature_names

def calcular_curva_joelho(X_embeddings, k_min=2, k_max=20):
    n_samples = X_embeddings.shape[0]
    k_max_adj = min(k_max, max(2, n_samples - 1))
    
    k_values = list(range(k_min, k_max_adj + 1))
    inertias = []
    silhouette_scores = []
    
    if len(k_values) < 2:
        return {
            'k_values': [2],
            'inertias': [0.0],
            'silhouette_scores': [0.0],
            'optimal_k': 2
        }

    for k in k_values:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=20)
        labels = kmeans.fit_predict(X_embeddings)
        
        inertias.append(float(kmeans.inertia_))
        
        if n_samples > k and len(np.unique(labels)) > 1:
            try:
                score = silhouette_score(X_embeddings, labels)
                silhouette_scores.append(round(float(score), 3))
            except Exception:
                silhouette_scores.append(0.0)
        else:
            silhouette_scores.append(0.0)

    try:
        kl = KneeLocator(k_values, inertias, curve="convex", direction="decreasing")
        optimal_k = kl.knee
        if optimal_k is None:
            best_idx = np.argmax(silhouette_scores)
            optimal_k = k_values[best_idx]
    except Exception:
        optimal_k = k_values[0]

    return {
        'k_values': k_values,
        'inertias': inertias,
        'silhouette_scores': silhouette_scores,
        'optimal_k': int(optimal_k)
    }

def treinar_kmeans_otimizado(X_embeddings, optimal_k):
    kmeans = KMeans(n_clusters=optimal_k, random_state=42, n_init=30)
    labels = kmeans.fit_predict(X_embeddings)
    return kmeans, labels

def extrair_palavras_chave_topicos(X_tfidf, labels, feature_names, top_n=4):
    topicos_dict = {}
    unique_labels = sorted(np.unique(labels))
    
    for c_id in unique_labels:
        cluster_docs = X_tfidf[labels == c_id]
        if cluster_docs.shape[0] > 0:
            mean_tfidf = np.asarray(cluster_docs.mean(axis=0)).ravel()
            top_indices = mean_tfidf.argsort()[:-top_n-1:-1]
            words = [feature_names[i] for i in top_indices if mean_tfidf[i] > 0 and feature_names[i] not in STOP_WORDS_PT]
            if words:
                label = f"Tópico {c_id + 1}: " + " / ".join(words).title()
            else:
                label = f"Tópico {c_id + 1}: Vivência Pastoral Geral"
        else:
            label = f"Tópico {c_id + 1}"
            
        topicos_dict[c_id] = label
        
    return topicos_dict

def executar_pipeline_kmeans(df, col_texto, k_max=20, k_manual=None):
    df_valid = df.dropna(subset=[col_texto]).copy()
    df_valid['Texto_Clean'] = df_valid[col_texto].apply(normalizar_texto_ml)
    
    df_valid = df_valid[~df_valid['Texto_Clean'].apply(eh_texto_generico)]
    
    if len(df_valid) < 5:
        return None
        
    textos = df_valid[col_texto].tolist()
    X_embeddings, X_tfidf, vectorizer, feature_names = vetorizar_e_gerar_embeddings(textos)
    
    # Técnica do Joelho nos Embeddings L2
    res_joelho = calcular_curva_joelho(X_embeddings, k_min=2, k_max=k_max)
    
    if k_manual is not None and k_manual >= 2:
        optimal_k = min(int(k_manual), len(df_valid) - 1)
    else:
        optimal_k = res_joelho['optimal_k']
    
    # Fit K-Means
    kmeans_model, labels = treinar_kmeans_otimizado(X_embeddings, optimal_k)
    topicos_map = extrair_palavras_chave_topicos(X_tfidf, labels, feature_names)
    
    df_valid['Cluster_ID'] = labels
    df_valid['Tópico K-Means (Embeddings)'] = df_valid['Cluster_ID'].map(topicos_map)
    
    return {
        'df_clustered': df_valid,
        'res_joelho': res_joelho,
        'kmeans_model': kmeans_model,
        'topicos_map': topicos_map,
        'total_respostas': len(df_valid),
        'k_usado': optimal_k
    }

if __name__ == "__main__":
    file_path = "ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx"
    if os.path.exists(file_path):
        df_test = pd.read_excel(file_path)
        col = "Em sua opinião, o que falta na nossa comunidade de fé?"
        res = executar_pipeline_kmeans(df_test, col, k_max=20)
        if res:
            print(f"Execução K-Means NLTK Stopwords para '{col}':")
            print(f" - Total de respostas válidas: {res['total_respostas']}")
            print(f" - K Usado: {res['k_usado']}")
            print(f" - Tópicos gerados e percentuais:")
            counts = res['df_clustered']['Tópico K-Means (Embeddings)'].value_counts()
            for label, cnt in counts.items():
                pct = cnt / len(res['df_clustered']) * 100
                print(f"    * {label}: {cnt} ({pct:.1f}%)")
