import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def run():
    df = pd.read_excel('../../ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx')
    prog = 'Renda (Participa de algum programa social do Governo?)'
    ocup = 'Situação ocupacional'
    
    df_valid = df.dropna(subset=[prog, ocup]).copy()
    
    plt.figure(figsize=(10, 6))
    ax = sns.countplot(data=df_valid, y=ocup, hue=prog, palette='Set2')
    plt.title('Situação Ocupacional vs Participação em Programa Social', fontsize=14, weight='bold')
    plt.xlabel('Quantidade')
    plt.ylabel('Situação Ocupacional')
    
    for p in ax.patches:
        w = p.get_width()
        if w > 0:
            ax.annotate(f'{int(w)}', (w, p.get_y() + p.get_height() / 2.),
                        ha='left', va='center', xytext=(5, 0), textcoords='offset points', fontsize=10)
                        
    plt.tight_layout()
    plt.savefig('ocupacao_programas.png', dpi=300)
    plt.close()
    
    df_valid.groupby([ocup, prog]).size().reset_index(name='Quantidade').to_csv('resumo_ocupacao_programa.csv', index=False)
    print("Q06 executada.")

if __name__ == '__main__':
    run()
