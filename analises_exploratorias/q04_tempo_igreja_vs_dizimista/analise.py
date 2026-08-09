import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def run():
    df = pd.read_excel('../../ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx')
    tempo = 'Há quanto tempo frequenta está igreja?'
    diz = 'Você é dizimista?'
    
    df_valid = df.dropna(subset=[tempo, diz]).copy()
    
    plt.figure(figsize=(10, 6))
    ax = sns.countplot(data=df_valid, y=tempo, hue=diz, palette='viridis', order=df_valid[tempo].value_counts().index)
    plt.title('Tempo de Frequência na Igreja vs Dizimista', fontsize=14, weight='bold')
    plt.xlabel('Quantidade')
    plt.ylabel('Tempo de Frequência')
    
    for p in ax.patches:
        w = p.get_width()
        if w > 0:
            ax.annotate(f'{int(w)}', (w, p.get_y() + p.get_height() / 2.),
                        ha='left', va='center', xytext=(5, 0), textcoords='offset points', fontsize=10)
                        
    plt.tight_layout()
    plt.savefig('tempo_vs_dizimo.png', dpi=300)
    plt.close()
    
    df_valid.groupby([tempo, diz]).size().reset_index(name='Quantidade').to_csv('resumo_tempo_dizimo.csv', index=False)
    print("Q04 executada.")

if __name__ == '__main__':
    run()
