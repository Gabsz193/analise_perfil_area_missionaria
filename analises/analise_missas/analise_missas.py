import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

def analisar_respostas_por_missa():
    file_path = "ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx"
    if not os.path.exists(file_path):
        print(f"Erro: Arquivo {file_path} não encontrado!")
        return

    df = pd.read_excel(file_path)
    
    df['Start_time_dt'] = pd.to_datetime(df['Start time'])
    df['Data'] = df['Start_time_dt'].dt.date
    df_valid = df.dropna(subset=['Qual a sua comunidade?', 'Start_time_dt']).copy()
    
    clusters_finais = []
    
    for (comunidade, data_coleta), group in df_valid.groupby(['Qual a sua comunidade?', 'Data']):
        group = group.sort_values('Start_time_dt').reset_index(drop=True)
        
        clusters = []
        current_cluster = []
        cluster_start = None
        
        for idx, row in group.iterrows():
            t = row['Start_time_dt']
            if cluster_start is None:
                cluster_start = t
                current_cluster.append(row)
            else:
                if (t - cluster_start).total_seconds() <= 150 * 60:
                    current_cluster.append(row)
                else:
                    clusters.append(pd.DataFrame(current_cluster))
                    cluster_start = t
                    current_cluster = [row]
        if current_cluster:
            clusters.append(pd.DataFrame(current_cluster))
            
        changed = True
        while changed and len(clusters) > 1:
            changed = False
            for i in range(len(clusters)):
                if len(clusters[i]) < 10:
                    best_neighbor = None
                    min_diff = float('inf')
                    mean_t = clusters[i]['Start_time_dt'].mean()
                    
                    for j in range(len(clusters)):
                        if i == j:
                            continue
                        neighbor_mean_t = clusters[j]['Start_time_dt'].mean()
                        diff = abs((mean_t - neighbor_mean_t).total_seconds())
                        if diff < min_diff:
                            min_diff = diff
                            best_neighbor = j
                            
                    if best_neighbor is not None:
                        clusters[best_neighbor] = pd.concat([clusters[best_neighbor], clusters[i]]).sort_values('Start_time_dt').reset_index(drop=True)
                        clusters.pop(i)
                        changed = True
                        break
                        
        for c_df in clusters:
            inicio = c_df['Start_time_dt'].min()
            fim = c_df['Start_time_dt'].max()
            qtd = len(c_df)
            
            hora_str = inicio.strftime('%H:%M')
            data_str = inicio.strftime('%d/%m')
            
            if hora_str < '12:00':
                turno = 'Manhã'
            elif hora_str < '18:00':
                turno = 'Tarde'
            else:
                turno = 'Noite'
                
            label_missa = f"{comunidade}\n{data_str} ({turno} ~{hora_str})"
            
            clusters_finais.append({
                'Comunidade': comunidade,
                'Missa': label_missa,
                'Data': data_str,
                'Data_Hora_Inicio': inicio,
                'Data_Hora_Fim': fim,
                'Respostas': qtd
            })

    df_missas = pd.DataFrame(clusters_finais)
    df_missas_relevantes = df_missas[df_missas['Respostas'] >= 10].sort_values('Data_Hora_Inicio').reset_index(drop=True)

    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(12, 6))
    
    palette = {
        'Sagrada Família': '#1f77b4',
        'Virgem da Piedade': '#2ca02c',
        'São João Paulo II': '#ff7f0e',
        'Jesus Luz dos Povos': '#d62728',
        'Núcleo Sagrado Coração de Jesus': '#e6ab02'
    }
    
    ax = sns.barplot(
        data=df_missas_relevantes,
        x='Missa',
        y='Respostas',
        hue='Comunidade',
        palette=palette,
        dodge=False
    )
    
    plt.title('Contribuições para a Pesquisa por Missa Consolidadas (Grupos com ao menos 10 pessoas)', fontsize=14, fontweight='bold', pad=20)
    plt.xlabel('Comunidade, Data e Horário Aproximado da Missa', fontsize=11, fontweight='bold')
    plt.ylabel('Quantidade de Respondentes', fontsize=11, fontweight='bold')
    plt.xticks(rotation=25, ha='right', fontsize=10)
    plt.legend(title='Comunidade', title_fontsize='11', fontsize='10')
    
    for p in ax.patches:
        height = p.get_height()
        if not np.isnan(height) and height > 0:
            ax.annotate(f'{int(height)}',
                        (p.get_x() + p.get_width() / 2., height),
                        ha='center', va='bottom',
                        fontsize=12, fontweight='bold',
                        xytext=(0, 5),
                        textcoords='offset points')

    plt.tight_layout()
    
    # Pasta própria da análise: analises/analise_missas
    dir_out = "analises/analise_missas"
    os.makedirs(dir_out, exist_ok=True)
    
    output_graph = os.path.join(dir_out, "contribuicao_por_comunidade_missa.png")
    output_csv = os.path.join(dir_out, "resumo_contribuicao_por_missa.csv")
    
    plt.savefig(output_graph, dpi=300)
    plt.close()
    
    df_missas.to_csv(output_csv, index=False)
    
    print(f"[analise_missas] Gráfico salvo em: {output_graph}")
    print(f"[analise_missas] Tabela salva em: {output_csv}")

if __name__ == "__main__":
    analisar_respostas_por_missa()
