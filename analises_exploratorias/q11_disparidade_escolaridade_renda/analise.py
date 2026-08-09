import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def run():
    df = pd.read_excel('../../ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx')
    comunidade = 'Qual a sua comunidade?'
    renda = 'Renda familiar (em salários mínimos)'
    escolaridade = 'Escolaridade'
    
    df_valid = df.dropna(subset=[comunidade, renda, escolaridade]).copy()
    
    ordem_renda = [
        '1 salário mínimo',
        '2 a 3 salários mínimos',
        '4 a 5 salários mínimos',
        'Acima desses valores'
    ]
    
    plt.figure(figsize=(10, 6))
    ax = sns.countplot(data=df_valid, y=renda, hue=comunidade, palette='Set2', order=[r for r in ordem_renda if r in df_valid[renda].unique()])
    plt.title('Disparidade de Renda Familiar por Comunidade', fontsize=14, weight='bold')
    plt.xlabel('Quantidade')
    plt.ylabel('Renda Familiar')
    
    for p in ax.patches:
        w = p.get_width()
        if w > 0:
            ax.annotate(f'{int(w)}', (w, p.get_y() + p.get_height() / 2.),
                        ha='left', va='center', xytext=(5, 0), textcoords='offset points', fontsize=9)
    plt.tight_layout()
    plt.savefig('renda_comunidade.png', dpi=300)
    plt.close()
    
    plt.figure(figsize=(10, 6))
    ax2 = sns.countplot(data=df_valid, y=escolaridade, hue=comunidade, palette='Set3')
    plt.title('Nível de Escolaridade por Comunidade', fontsize=14, weight='bold')
    plt.xlabel('Quantidade')
    plt.ylabel('Escolaridade')
    
    for p in ax2.patches:
        w = p.get_width()
        if w > 0:
            ax2.annotate(f'{int(w)}', (w, p.get_y() + p.get_height() / 2.),
                        ha='left', va='center', xytext=(5, 0), textcoords='offset points', fontsize=9)
    plt.tight_layout()
    plt.savefig('escolaridade_comunidade.png', dpi=300)
    plt.close()
    
    df_valid.groupby([comunidade, renda, escolaridade]).size().reset_index(name='Quantidade').to_csv('resumo_disparidade.csv', index=False)
    print("Q11 executada.")

if __name__ == '__main__':
    run()
