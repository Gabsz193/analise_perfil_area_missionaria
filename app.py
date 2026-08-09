import streamlit as st
import os

from data_loader import load_data, get_last_updated
from componentes.filtros import render_sidebar_filters
from componentes.cards import render_kpi_cards

import paginas.demografico as pag_demografico
import paginas.vivencia_pastoral as pag_vivencia_pastoral
import paginas.dizimo_engajamento as pag_dizimo_engajamento
import paginas.pastorais_unicas as pag_pastorais_unicas
import paginas.apoio_familia as pag_apoio_familia
import paginas.missas_horarios as pag_missas_horarios
import paginas.mapa_territorial as pag_mapa_territorial
import paginas.respostas_subjetivas as pag_respostas_subjetivas
import paginas.respostas_kmeans as pag_respostas_kmeans
import paginas.dados_brutos as pag_dados_brutos

# 1. Configuração da Página
st.set_page_config(
    page_title="Dashboard Pastoral - Área Missionária Japiim 2",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Estilo Personalizado (CSS)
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
    </style>
""", unsafe_allow_html=True)

# 3. Carregamento dos Dados com Cache
try:
    df, filename = load_data()
    last_updated = get_last_updated()
except Exception as e:
    st.error(f"Erro ao carregar os dados: {e}")
    st.stop()

# 4. Cabeçalho Principal
st.title("Dashboard de Análise Perfil Pastoral & Social")
st.subheader("Área Missionária Sagrada Família — Japiim 2")
st.caption(f"Fonte dos dados: `{filename}` | Total de respostas: **{len(df)}** | Última atualização das análises: **{last_updated}**")

# 5. Sidebar - Filtros Globais
df_filtered, selected_comunidade, selected_tipo = render_sidebar_filters(df)

# 6. Métricas Principais (Cards KPIs)
render_kpi_cards(df_filtered)

st.markdown("---")

# 7. Abas Temáticas (Roteador de Páginas)
tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9, tab10 = st.tabs([
    "Perfil Demográfico & Social", 
    "Vivência Pastoral & Sacramental", 
    "Dizimistas & Agentes de Pastoral",
    "Mapeamento de Pastorais Únicas",
    "Apoio & Necessidades da Família", 
    "Análise por Missa / Horário",
    "Mapa Territorial",
    "Análises Qualitativas (IA)",
    "Clustering K-Means (Embeddings)",
    "Dados Brutos & Busca"
])

with tab1:
    pag_demografico.render_page(df_filtered)

with tab2:
    pag_vivencia_pastoral.render_page(df_filtered)

with tab3:
    pag_dizimo_engajamento.render_page(df_filtered)

with tab4:
    pag_pastorais_unicas.render_page(df_filtered)

with tab5:
    pag_apoio_familia.render_page(df_filtered)

with tab6:
    pag_missas_horarios.render_page(df_filtered)

with tab7:
    pag_mapa_territorial.render_page(df_filtered)

with tab8:
    pag_respostas_subjetivas.render_page(df_filtered)

with tab9:
    pag_respostas_kmeans.render_page(df_filtered)

with tab10:
    pag_dados_brutos.render_page(df_filtered)
