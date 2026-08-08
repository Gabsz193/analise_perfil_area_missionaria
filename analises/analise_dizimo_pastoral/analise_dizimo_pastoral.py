import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

def analisar_dizimo_e_pastoral():
    file_path = "ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx"
    if not os.path.exists(file_path):
        print(f"Erro: Arquivo {file_path} não encontrado!")
        return

    df = pd.read_excel(file_path)
    
    col_dizimista = 'Você é dizimista?'
    col_pastoral = 'Participa de algum grupo, pastoral ou movimento?'
    col_comunidade = 'Qual a sua comunidade?'
    
    df_sub = df.dropna(subset=[col_dizimista, col_pastoral]).copy()
    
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

    df_com = df_sub.dropna(subset=[col_comunidade]).copy()
    
    ct_counts = pd.crosstab(df_com[col_comunidade], df_com['Perfil_Engajamento'])
    ct_pct = pd.crosstab(df_com[col_comunidade], df_com['Perfil_Engajamento'], normalize='index') * 100
    
    cols_order = ['Dizimista & Em Pastoral', 'Dizimista Apenas', 'Em Pastoral Apenas (Não Dizimista)', 'Não Dizimista & Sem Pastoral']
    ct_counts = ct_counts[cols_order]
    ct_pct = ct_pct[cols_order]

    sns.set_theme(style="whitegrid")
    
    dir_out = "analises/analise_dizimo_pastoral"
    os.makedirs(dir_out, exist_ok=True)

    # -------------------------------------------------------------
    # GRÁFICO 1: Empilhado (%) com Rótulo de (Qtd | %)
    # -------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(13, 7.5))
    
    colors = {
        'Dizimista & Em Pastoral': '#2ca02c',
        'Dizimista Apenas': '#1f77b4',
        'Em Pastoral Apenas (Não Dizimista)': '#ff7f0e',
        'Não Dizimista & Sem Pastoral': '#d62728'
    }
    
    ct_pct.plot(
        kind='bar', stacked=True, color=[colors[c] for c in cols_order],
        ax=ax
    )
    
    plt.title('Perfil de Engajamento Pastoral e Dizimal por Comunidade (Quantidade e %)', fontsize=14, fontweight='bold', pad=20)
    plt.xlabel('Comunidade', fontsize=11, fontweight='bold')
    plt.ylabel('Percentual (%)', fontsize=11, fontweight='bold')
    plt.xticks(rotation=0, fontsize=10)
    plt.legend(title='Perfil de Engajamento', title_fontsize='10', bbox_to_anchor=(1.02, 1), loc='upper left')
    
    for i, col in enumerate(cols_order):
        for j, comunidade in enumerate(ct_pct.index):
            pct_val = ct_pct.loc[comunidade, col]
            count_val = ct_counts.loc[comunidade, col]
            
            if pct_val > 4:
                cum_bottom = ct_pct.iloc[j, :i].sum()
                y_pos = cum_bottom + (pct_val / 2.0)
                
                ax.text(j, y_pos, f'{count_val} p.\n({pct_val:.1f}%)', 
                        ha='center', va='center', color='white', fontweight='bold', fontsize=8.5)

    plt.tight_layout()
    graph_out1 = os.path.join(dir_out, "dizimistas_pastoral_por_comunidade.png")
    plt.savefig(graph_out1, dpi=300)
    plt.close()

    # -------------------------------------------------------------
    # GRÁFICO 2: Taxa de Dizimistas nos Agentes de Pastoral (Qtd e %)
    # -------------------------------------------------------------
    df_pastoral = df_com[df_com[col_pastoral] == 'Sim']
    pastoral_counts = df_pastoral.groupby([col_comunidade, col_dizimista]).size().unstack(fill_value=0)
    
    if 'Sim' in pastoral_counts.columns and 'Não' in pastoral_counts.columns:
        pastoral_counts['Total_Agentes'] = pastoral_counts['Sim'] + pastoral_counts['Não']
        pastoral_counts['Pct_Dizimistas'] = (pastoral_counts['Sim'] / pastoral_counts['Total_Agentes']) * 100
        
        df_plot_diz = pastoral_counts.reset_index()
        
        fig, ax = plt.subplots(figsize=(10, 6.5))
        
        sns.barplot(
            data=df_plot_diz,
            x=col_comunidade,
            y='Pct_Dizimistas',
            hue=col_comunidade,
            palette='Greens_d',
            ax=ax,
            legend=False
        )
        
        plt.title('Dizimistas ENTRE os Agentes de Pastoral (Quantidade e %)', fontsize=13, fontweight='bold', pad=15)
        plt.xlabel('Comunidade', fontsize=11, fontweight='bold')
        plt.ylabel('% de Agentes que são Dizimistas', fontsize=11, fontweight='bold')
        plt.ylim(0, 115)
        
        for idx, row in df_plot_diz.iterrows():
            sim_qtd = row['Sim']
            total_qtd = row['Total_Agentes']
            pct = row['Pct_Dizimistas']
            
            ax.annotate(f'{sim_qtd} de {total_qtd} agentes\n({pct:.1f}%)',
                        (idx, pct),
                        ha='center', va='bottom',
                        fontsize=10.5, fontweight='bold',
                        xytext=(0, 5),
                        textcoords='offset points')
                            
        plt.tight_layout()
        graph_out2 = os.path.join(dir_out, "taxa_dizimistas_nos_agentes_pastoral.png")
        plt.savefig(graph_out2, dpi=300)
        plt.close()

    csv_out = os.path.join(dir_out, "resumo_dizimistas_e_pastoral.csv")
    df_sub.to_csv(csv_out, index=False)

    print(f"✅ [analise_dizimo_pastoral] Gráfico 1 salvo em: {graph_out1}")
    print(f"✅ [analise_dizimo_pastoral] Gráfico 2 salvo em: {graph_out2}")
    print(f"✅ [analise_dizimo_pastoral] Tabela CSV salva em: {csv_out}")

if __name__ == "__main__":
    analisar_dizimo_e_pastoral()
