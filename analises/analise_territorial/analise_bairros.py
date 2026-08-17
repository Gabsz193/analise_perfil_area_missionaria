import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import json

def gerar_analise_bairros():
    print("\n--- INICIANDO ANÁLISE TERRITORIAL (BAIRROS) ---")
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.dirname(os.path.dirname(script_dir))
    
    file_path = os.path.join(root_dir, "ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx")
    if not os.path.exists(file_path):
        file_path = "ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx"
    
    if not os.path.exists(file_path):
        print(f"Erro: Arquivo {file_path} não encontrado.")
        return
        
    df = pd.read_excel(file_path)
    
    col_bairro = 'Bairro ou região onde mora?'
    col_comunidade = 'Qual a sua comunidade?'
    
    if col_bairro not in df.columns or col_comunidade not in df.columns:
        print("Colunas necessárias não encontradas.")
        return
        
    df_valid = df.dropna(subset=[col_bairro, col_comunidade]).copy()
    
    # Pegar os top bairros
    top_bairros = df_valid[col_bairro].value_counts().nlargest(10).index
    df_plot = df_valid[df_valid[col_bairro].isin(top_bairros)]
    
    plt.figure(figsize=(12, 8))
    sns.set_theme(style="whitegrid")
    
    # Gráfico de contagem (Bairros x Comunidade)
    ax = sns.countplot(
        data=df_plot, 
        y=col_bairro, 
        hue=col_comunidade, 
        palette='Set1',
        order=top_bairros
    )
    
    plt.title('Distribuição de Bairros por Comunidade (Top 10)', fontsize=16, weight='bold')
    plt.xlabel('Quantidade de Fiéis', fontsize=12)
    plt.ylabel('Bairro ou Região', fontsize=12)
    
    # Adicionar anotações de valores
    for p in ax.patches:
        w = p.get_width()
        if w > 0:
            ax.annotate(f'{int(w)}', (w, p.get_y() + p.get_height() / 2.),
                        ha='left', va='center', xytext=(5, 0), textcoords='offset points', fontsize=10)
                        
    plt.tight_layout()
    graph_out = os.path.join(script_dir, 'bairros_por_comunidade.png')
    plt.savefig(graph_out, dpi=300)
    plt.close()
    
    print(f"[analise_bairros] Gráfico de Bairros salvo em: {graph_out}")
    
    # Gerar a tabela completa (todos os bairros)
    resumo = df_valid.groupby([col_bairro, col_comunidade]).size().reset_index(name='Quantidade')
    resumo_pivot = resumo.pivot(index=col_bairro, columns=col_comunidade, values='Quantidade').fillna(0).astype(int)
    resumo_pivot['Total'] = resumo_pivot.sum(axis=1)
    resumo_pivot = resumo_pivot.sort_values('Total', ascending=False)
    
    csv_out = os.path.join(script_dir, 'resumo_bairros_por_comunidade.csv')
    resumo_pivot.to_csv(csv_out)
    print(f"[analise_bairros] Tabela CSV de Bairros salva em: {csv_out}")
    
    # --- Mapeamento de Coordenadas Geográficas de Alta Precisão (OpenStreetMap / Nominatim) ---
    coord_json = os.path.join(script_dir, "bairros_coordenadas_precisas.json")
    if os.path.exists(coord_json):
        with open(coord_json, "r", encoding="utf-8") as f:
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
    
    # Calcular coordenadas apenas para locais conhecidos
    bairros_coords = df_valid[df_valid[col_bairro] != 'Não Informado'].groupby(col_bairro).size().reset_index(name='Quantidade')
    bairros_coords['lat'] = bairros_coords[col_bairro].map(lambda x: coord_map.get(x, (None, None))[0] if x in coord_map else None)
    bairros_coords['lon'] = bairros_coords[col_bairro].map(lambda x: coord_map.get(x, (None, None))[1] if x in coord_map else None)
    
    # Remover bairros sem coordenadas mapeadas
    bairros_coords = bairros_coords.dropna(subset=['lat', 'lon'])
    
    pontos_mapa = []
    for _, row in bairros_coords.iterrows():
        import numpy as np
        for _ in range(int(row['Quantidade'])):
            lat_jitter = np.random.normal(0, 0.0012)
            lon_jitter = np.random.normal(0, 0.0012)
            pontos_mapa.append({
                'Bairro': row[col_bairro],
                'lat': row['lat'] + lat_jitter,
                'lon': row['lon'] + lon_jitter
            })
            
    df_mapa = pd.DataFrame(pontos_mapa)
    csv_calor = os.path.join(script_dir, 'coordenadas_calor.csv')
    df_mapa.to_csv(csv_calor, index=False)
    print(f"[analise_bairros] Tabela de coordenadas salvas com sucesso em: {csv_calor}")
    
if __name__ == "__main__":
    gerar_analise_bairros()
