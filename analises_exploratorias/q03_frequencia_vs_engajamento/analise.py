import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def run():
    df = pd.read_excel('../../ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx')
    freq = 'Com que frequência participa da missa?'
    diz = 'Você é dizimista?'
    pas = 'Participa de algum grupo, pastoral ou movimento?'
    
    df_valid = df.dropna(subset=[freq, diz, pas]).copy()
    
    df_valid['Engajamento'] = df_valid.apply(
        lambda x: 'Engajado (Dizimista ou Pastoral)' if (x[diz] == 'Sim' or x[pas] == 'Sim') 
        else 'Apenas Frequenta', axis=1
    )
    
    plt.figure(figsize=(10, 6))
    ax = sns.countplot(data=df_valid, y=freq, hue='Engajamento', palette='pastel', order=df_valid[freq].value_counts().index)
    plt.title('Nível de Engajamento por Frequência nas Missas', fontsize=14, weight='bold')
    plt.xlabel('Quantidade')
    plt.ylabel('Frequência')
    
    for p in ax.patches:
        w = p.get_width()
        if w > 0:
            ax.annotate(f'{int(w)}', (w, p.get_y() + p.get_height() / 2.),
                        ha='left', va='center', xytext=(5, 0), textcoords='offset points', fontsize=10)
                        
    plt.tight_layout()
    plt.savefig('frequencia_vs_engajamento.png', dpi=300)
    plt.close()
    
    df_valid.groupby([freq, diz, pas, 'Engajamento']).size().reset_index(name='Quantidade').to_csv('resumo_engajamento.csv', index=False)
    print("Q03 executada.")

if __name__ == '__main__':
    run()
