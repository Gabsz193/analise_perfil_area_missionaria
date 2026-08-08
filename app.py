import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# Configuração da Página
st.set_page_config(
    page_title="Dashboard Pastoral - Área Missionária Japiim 2",
    page_icon="⛪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilo Personalizado (CSS)
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .metric-card {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        border-left: 5px solid #1f77b4;
    }
    .stApp h1 {
        color: #1a252f;
    }
    </style>
""", unsafe_allow_html=True)

# Carregamento dos dados com Cache
@st.cache_data
def load_data():
    clean_file = "ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx"
    original_file = "ÁREA MISSIONÁRIA SAGRADA FAMÍLIAJAPIIM 2(1-364).xlsx"
    
    file_to_use = clean_file if os.path.exists(clean_file) else original_file
    df = pd.read_excel(file_to_use)
    return df, file_to_use

try:
    df, filename = load_data()
except Exception as e:
    st.error(f"Erro ao carregar o arquivo Excel: {e}")
    st.stop()

# Carregar data/hora da última atualização
ts_file = "analises/ultima_atualizacao.txt"
if os.path.exists(ts_file):
    with open(ts_file, "r", encoding="utf-8") as f:
        last_updated = f.read().strip()
else:
    last_updated = "08/08/2026 às 13:00"

# Cabeçalho Principal
st.title("⛪ Dashboard de Análise Perfil Pastoral & Social")
st.subheader("Área Missionária Sagrada Família — Japiim 2")
st.caption(f"Fonte dos dados: `{filename}` | Total de respostas: **{len(df)}** | 🕒 Última atualização das análises: **{last_updated}**")

# Sidebar - Filtros Globais
st.sidebar.header("🔍 Filtros de Visualização")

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

# Métricas Principais (Cards)
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("📋 Total de Fiéis Respondentes", len(df_filtered))

with col2:
    freq_domingo = (df_filtered['Com que frequência participa da missa?'] == 'Todos os domingos').sum()
    pct_domingo = (freq_domingo / len(df_filtered) * 100) if len(df_filtered) > 0 else 0
    st.metric("⛪ Missa aos Domingos", f"{freq_domingo} ({pct_domingo:.1f}%)")

with col3:
    nao_dizimista = (df_filtered['Você é dizimista?'] == 'Não').sum()
    pct_nao_diz = (nao_dizimista / len(df_filtered) * 100) if len(df_filtered) > 0 else 0
    st.metric("💸 Não Dizimistas", f"{nao_dizimista} ({pct_nao_diz:.1f}%)")

with col4:
    nao_pastoral = (df_filtered['Participa de algum grupo, pastoral ou movimento?'] == 'Não').sum()
    pct_nao_pastoral = (nao_pastoral / len(df_filtered) * 100) if len(df_filtered) > 0 else 0
    st.metric("🤝 Sem Engajamento Pastoral", f"{nao_pastoral} ({pct_nao_pastoral:.1f}%)")

st.markdown("---")

# Abas Temáticas
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "📊 Perfil Demográfico & Social", 
    "⛪ Vivência Pastoral & Sacramental", 
    "💳 Dizimistas & Agentes de Pastoral",
    "📌 Mapeamento de Pastorais Únicas",
    "🤝 Apoio & Necessidades da Família", 
    "🕒 Análise por Missa / Horário",
    "📄 Dados Brutos & Busca"
])

# --- ABA 1: PERFIL DEMOGRÁFICO E SOCIOECONÔMICO ---
with tab1:
    st.header("Perfil Demográfico e Socioeconômico")
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.subheader("Distribuição por Comunidade")
        df_com = df_filtered['Qual a sua comunidade?'].value_counts().reset_index()
        df_com.columns = ['Comunidade', 'Quantidade']
        fig_com = px.pie(df_com, names='Comunidade', values='Quantidade', hole=0.4,
                         color_discrete_sequence=px.colors.qualitative.Set3)
        st.plotly_chart(fig_com, use_container_width=True)

        st.subheader("Escolaridade")
        df_esc = df_filtered['Escolaridade'].value_counts().reset_index()
        df_esc.columns = ['Escolaridade', 'Quantidade']
        fig_esc = px.bar(df_esc, x='Quantidade', y='Escolaridade', orientation='h',
                         color='Quantidade', color_continuous_scale='Blues')
        st.plotly_chart(fig_esc, use_container_width=True)

    with col_b:
        st.subheader("Faixa Etária")
        df_idade = df_filtered['Faixa etária'].value_counts().reset_index()
        df_idade.columns = ['Faixa Etária', 'Quantidade']
        fig_idade = px.bar(df_idade, x='Faixa Etária', y='Quantidade',
                           color='Faixa Etária', color_discrete_sequence=px.colors.qualitative.Bold)
        st.plotly_chart(fig_idade, use_container_width=True)

        st.subheader("Renda Familiar (Salários Mínimos)")
        df_renda = df_filtered['Renda familiar (em salários mínimos)'].value_counts().reset_index()
        df_renda.columns = ['Renda', 'Quantidade']
        fig_renda = px.pie(df_renda, names='Renda', values='Quantidade',
                           color_discrete_sequence=px.colors.sequential.RdBu)
        st.plotly_chart(fig_renda, use_container_width=True)

# --- ABA 2: VIVÊNCIA PASTORAL E SACRAMENTAL ---
with tab2:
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
            st.plotly_chart(fig_sac, use_container_width=True)

        st.subheader("Acolhimento na Igreja")
        df_acolh = df_filtered['Você sente que a Igreja é acolhedora?'].value_counts().reset_index()
        df_acolh.columns = ['Resposta', 'Quantidade']
        fig_acolh = px.pie(df_acolh, names='Resposta', values='Quantidade',
                           color_discrete_sequence=['#2ca02c', '#ff7f0e', '#d62728'])
        st.plotly_chart(fig_acolh, use_container_width=True)

    with col_d:
        st.subheader("Frequência às Missas")
        df_freq = df_filtered['Com que frequência participa da missa?'].value_counts().reset_index()
        df_freq.columns = ['Frequência', 'Quantidade']
        fig_freq = px.bar(df_freq, x='Quantidade', y='Frequência', orientation='h',
                          color='Frequência', color_discrete_sequence=px.colors.qualitative.Pastel)
        st.plotly_chart(fig_freq, use_container_width=True)

        st.subheader("Contribuição do Dízimo")
        df_diz = df_filtered['Você é dizimista?'].value_counts().reset_index()
        df_diz.columns = ['Dizimista', 'Quantidade']
        fig_diz = px.pie(df_diz, names='Dizimista', values='Quantidade', hole=0.4,
                         color_discrete_sequence=['#1f77b4', '#aec7e8'])
        st.plotly_chart(fig_diz, use_container_width=True)

# --- ABA 3: DIZIMISTAS & AGENTES DE PASTORAL ---
with tab3:
    st.header("Análise Cruzada: Dizimistas vs. Agentes de Pastoral")
    st.write("Cruzamento de dados entre quem contribui com o dízimo e quem participa ativamente de grupos, pastorais ou movimentos.")
    
    img1 = "analises/analise_dizimo_pastoral/dizimistas_pastoral_por_comunidade.png"
    img2 = "analises/analise_dizimo_pastoral/taxa_dizimistas_nos_agentes_pastoral.png"
    
    col_g, col_h = st.columns(2)
    with col_g:
        if os.path.exists(img1):
            st.image(img1, caption="Distribuição do Perfil de Engajamento por Comunidade (%)", use_container_width=True)
    with col_h:
        if os.path.exists(img2):
            st.image(img2, caption="Taxa de Dizimistas entre quem JÁ É Agente de Pastoral (%)", use_container_width=True)

# --- ABA 4: MAPEAMENTO DE PASTORAIS ÚNICAS ---
with tab4:
    st.header("Mapeamento e Normalização de Pastorais Únicas")
    st.write("Processamento de texto livre das respostas para identificar e agrupar grupos, pastorais e movimentos únicos na Área Missionária.")
    
    img_pastorais = "analises/analise_pastorais_unicas/pastorais_unicas_identificadas.png"
    csv_pastorais = "analises/analise_pastorais_unicas/mapeamento_pastorais_unicas.csv"
    
    col_p1, col_p2 = st.columns([1.3, 1])
    with col_p1:
        if os.path.exists(img_pastorais):
            st.image(img_pastorais, caption="Ranking de Mencionamentos por Pastoral / Grupo", use_container_width=True)
    with col_p2:
        if os.path.exists(csv_pastorais):
            st.subheader("Tabela de Grupos Mapeados")
            df_p_csv = pd.read_csv(csv_pastorais)
            st.dataframe(df_p_csv, use_container_width=True)

# --- ABA 5: NECESSIDADES E APOIO À COMUNIDADE ---
with tab5:
    st.header("Necessidades, Demandas e Formação Familiar")
    
    col_e, col_f = st.columns(2)
    
    with col_e:
        st.subheader("Áreas de Apoio Mais Solicitadas")
        if 'Você sente necessidade de apoio em algum área?' in df_filtered.columns:
            df_apoio = df_filtered['Você sente necessidade de apoio em algum área?'].value_counts().head(10).reset_index()
            df_apoio.columns = ['Área de Apoio', 'Famílias']
            fig_apoio = px.bar(df_apoio, x='Famílias', y='Área de Apoio', orientation='h',
                               color='Famílias', color_continuous_scale='Purples')
            st.plotly_chart(fig_apoio, use_container_width=True)

        st.subheader("Condições Especiais nas Famílias")
        if 'Em sua família existe...' in df_filtered.columns:
            df_cond = df_filtered['Em sua família existe...'].value_counts().head(10).reset_index()
            df_cond.columns = ['Condição Familiar', 'Ocorrências']
            fig_cond = px.bar(df_cond, x='Ocorrências', y='Condição Familiar', orientation='h',
                              color='Ocorrências', color_continuous_scale='Oranges')
            st.plotly_chart(fig_cond, use_container_width=True)

    with col_f:
        st.subheader("Interesse em Atividades e Projetos")
        if 'Você participaria de ...' in df_filtered.columns:
            df_part = df_filtered['Você participaria de ...'].value_counts().head(10).reset_index()
            df_part.columns = ['Atividade', 'Interessados']
            fig_part = px.bar(df_part, x='Interessados', y='Atividade', orientation='h',
                              color='Interessados', color_continuous_scale='Teal')
            st.plotly_chart(fig_part, use_container_width=True)

# --- ABA 6: ANÁLISE POR MISSA E CLUSTERS DE HORÁRIO ---
with tab6:
    st.header("Contribuições por Comunidade e por Missa (Clusters por Horário)")
    st.write("Agrupamento das respostas baseando-se no horário do envio dos formulários durante os horários das missas de cada comunidade.")
    
    img_path = "analises/analise_missas/contribuicao_por_comunidade_missa.png"
    csv_missas_path = "analises/analise_missas/resumo_contribuicao_por_missa.csv"
    
    if os.path.exists(img_path):
        st.image(img_path, use_container_width=True)
    
    if os.path.exists(csv_missas_path):
        st.subheader("Resumo Detalhado dos Clusters de Missas")
        df_missas_csv = pd.read_csv(csv_missas_path)
        st.dataframe(df_missas_csv, use_container_width=True)

# --- ABA 7: TABELA INTERATIVA ---
with tab7:
    st.header("Visualização e Busca de Dados Brutos")
    st.write("Filtre e pesquise os dados diretamente na tabela abaixo:")
    
    search_term = st.text_input("🔍 Pesquisar qualquer termo na tabela (ex: Japiim, Pós-graduação, Catequese...):")
    
    df_display = df_filtered.copy()
    if search_term:
        mask = df_display.astype(str).apply(lambda row: row.str.contains(search_term, case=False, na=False)).any(axis=1)
        df_display = df_display[mask]
    
    st.dataframe(df_display, use_container_width=True)
    
    # Download dos dados filtrados em CSV
    csv_data = df_display.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Baixar Dados Filtrados (CSV)",
        data=csv_data,
        file_name="dados_area_missionaria_filtrados.csv",
        mime="text/csv"
    )
