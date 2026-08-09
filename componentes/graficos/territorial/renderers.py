import streamlit as st
import pandas as pd
import pydeck as pdk
import plotly.express as px
import numpy as np
import json
import os

def render_territorial_view(df_filtered: pd.DataFrame = None):
    st.header("Mapa de Calor Territorial")
    st.write("Visualização geográfica interativa. Passe o mouse sobre os pontos do mapa para visualizar o bairro, comunidade e quantidade de respostas.")
    
    col_bairro = 'Bairro ou região onde mora?'
    col_comunidade = 'Qual a sua comunidade?'
    
    if df_filtered is None or df_filtered.empty or col_bairro not in df_filtered.columns:
        st.info("Nenhum dado disponível para o mapa de calor.")
        return

    # Dicionário de Coordenadas Geolocalizadas com Alta Precisão (OpenStreetMap Nominatim)
    coord_file = "analises/analise_territorial/bairros_coordenadas_precisas.json"
    if os.path.exists(coord_file):
        with open(coord_file, "r", encoding="utf-8") as f:
            coord_map = json.load(f)
    else:
        coord_map = {
            "Adrianopolis": [-3.1017, -60.00897],
            "Aleixo / Novo Aleixo": [-3.08726, -59.99006],
            "Alvorada": [-3.07585, -60.04913],
            "Chapada": [-3.08983, -60.02714],
            "Cidade Nova": [-3.02993, -59.99259],
            "Colonia Oliveira Machado": [-3.14971, -59.99975],
            "Compensa": [-3.10521, -60.05369],
            "Coroado": [-3.09014, -59.97344],
            "Crespo": [-3.13387, -59.98975],
            "Distrito Industrial": [-3.10583, -59.94524],
            "Eliza Miranda": [-3.10796, -59.96761],
            "Flores": [-3.07281, -60.02122],
            "Japiim": [-3.1132, -59.98724],
            "Japiim 1": [-3.1132, -59.98724],
            "Japiim 2": [-3.11245, -59.97621],
            "Manaus 2000": [-3.12, -59.98],
            "Mauazinho": [-3.12089, -59.93952],
            "Nossa Senhora Das Gracas": [-3.10423, -60.02003],
            "Nova Cidade": [-3.00266, -59.97639],
            "Nova República": [-3.10479, -59.96549],
            "Parque 10": [-3.07196, -60.00748],
            "Petrópolis": [-3.11189, -59.99479],
            "Planalto": [-3.06531, -60.05721],
            "Ponta Negra": [-3.0509, -60.0962],
            "Raiz": [-3.12679, -59.99803],
            "Sao Jorge": [-3.09893, -60.04169],
            "Sao Lazaro": [-3.14039, -59.99395],
            "Taruma": [-3.02466, -60.05132],
            "Vieiralves": [-3.06651, -60.01276],
            "Zona Sul": [-3.11899, -60.00313]
        }
    
    bairros_counts = df_filtered[df_filtered[col_bairro] != 'Não Informado'][col_bairro].value_counts().reset_index()
    bairros_counts.columns = ['Bairro', 'Quantidade']
    
    bairros_counts['lat'] = bairros_counts['Bairro'].map(lambda x: coord_map.get(x, (None, None))[0] if x in coord_map else None)
    bairros_counts['lon'] = bairros_counts['Bairro'].map(lambda x: coord_map.get(x, (None, None))[1] if x in coord_map else None)
    bairros_coords = bairros_counts.dropna(subset=['lat', 'lon'])
    
    if not bairros_coords.empty:
        # Camada 1: Heatmap (mancha de calor contínua)
        pontos_mapa = []
        for _, row in bairros_coords.iterrows():
            for _ in range(int(row['Quantidade'])):
                lat_jitter = np.random.normal(0, 0.0012)
                lon_jitter = np.random.normal(0, 0.0012)
                pontos_mapa.append({
                    'lat': row['lat'] + lat_jitter,
                    'lon': row['lon'] + lon_jitter,
                    'weight': 1
                })
        df_mapa = pd.DataFrame(pontos_mapa)
        
        heatmap_layer = pdk.Layer(
            "HeatmapLayer",
            data=df_mapa,
            opacity=0.75,
            get_position=["lon", "lat"],
            get_weight="weight",
            radiusPixels=50
        )
        
        # Camada 2: Scatterplot (Pontos interativos com Tooltip no Hover)
        df_tooltip = df_filtered[df_filtered[col_bairro] != 'Não Informado'].groupby([col_bairro, col_comunidade]).size().reset_index(name='Quantidade')
        df_tooltip['lat'] = df_tooltip[col_bairro].map(lambda x: coord_map.get(x, (None, None))[0] if x in coord_map else None)
        df_tooltip['lon'] = df_tooltip[col_bairro].map(lambda x: coord_map.get(x, (None, None))[1] if x in coord_map else None)
        df_tooltip = df_tooltip.dropna(subset=['lat', 'lon'])
        
        # Nomes amigáveis das colunas para exibir na caixa de tooltip
        df_tooltip['Bairro_Nome'] = df_tooltip[col_bairro]
        df_tooltip['Comunidade_Nome'] = df_tooltip[col_comunidade]

        scatter_layer = pdk.Layer(
            "ScatterplotLayer",
            data=df_tooltip,
            get_position=["lon", "lat"],
            get_color="[255, 127, 14, 220]",
            get_radius=220,
            radius_min_pixels=6,
            radius_max_pixels=25,
            pickable=True,
            auto_highlight=True
        )

        tooltip_config = {
            "html": "<b>Bairro:</b> {Bairro_Nome}<br/><b>Comunidade:</b> {Comunidade_Nome}<br/><b>Total de Fiéis:</b> {Quantidade}",
            "style": {
                "backgroundColor": "#1a252f",
                "color": "#ffffff",
                "fontSize": "13px",
                "padding": "10px",
                "borderRadius": "8px",
                "boxShadow": "0 4px 6px rgba(0,0,0,0.3)"
            }
        }
        
        # Ponto central aproximado do Japiim/Zona Sul de Manaus
        view_state = pdk.ViewState(
            latitude=-3.113,
            longitude=-59.980,
            zoom=13,
            pitch=45
        )
        
        st.pydeck_chart(pdk.Deck(
            map_style=None,
            initial_view_state=view_state,
            layers=[heatmap_layer, scatter_layer],
            tooltip=tooltip_config
        ))
        
        col_b1, col_b2 = st.columns([1, 2])
        with col_b1:
            st.subheader("Bairros Geocodificados")
            st.dataframe(bairros_coords[['Bairro', 'Quantidade']], width='stretch')
        with col_b2:
            st.subheader("Distribuição por Comunidade")
            if col_comunidade in df_filtered.columns:
                df_valid_b = df_filtered.dropna(subset=[col_bairro, col_comunidade])
                df_valid_b = df_valid_b[df_valid_b[col_bairro] != 'Não Informado']
                top_bairros = df_valid_b[col_bairro].value_counts().nlargest(10).index
                df_b_top = df_valid_b[df_valid_b[col_bairro].isin(top_bairros)]
                
                df_b_group = df_b_top.groupby([col_bairro, col_comunidade]).size().reset_index(name='Quantidade')
                
                fig_b = px.bar(
                    df_b_group,
                    x='Quantidade',
                    y=col_bairro,
                    color=col_comunidade,
                    orientation='h',
                    text='Quantidade',
                    color_discrete_sequence=px.colors.qualitative.Set1
                )
                fig_b.update_layout(yaxis=dict(autorange="reversed"))
                fig_b.update_traces(textposition='outside')
                st.plotly_chart(fig_b, width='stretch')
