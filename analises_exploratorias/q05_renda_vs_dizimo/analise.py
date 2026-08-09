import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def run():
    df = pd.read_excel('../../ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx')
    renda = 'Renda familiar (em salários mínimos)'
    diz = 'Você é dizimista?'
    
    df_valid = df.dropna(subset=[renda, diz]).copy()
    
    # Ajustar ordem da renda se possível
    ordem_renda = [
        '1 salário mínimo',
        '2 a 3 salários mínimos',
        '4 a 5 salários mínimos',
        'Acima desses valores'
    ]
    
    plt.figure(figsize=(10, 6))
    ax = sns.countplot(data=df_valid, y=renda, hue=diz, palette='magma', order=[r for r in ordem_renda if r in df_valid[renda].unique()])
    plt.title('Faixa de Renda Familiar vs Dizimista', fontsize=14, weight='bold')
    plt.xlabel('Quantidade')
    plt.ylabel('Renda Familiar')
    
    for p in ax.patches:
        w = p.get_width()
        if w > 0:
            ax.annotate(f'{int(w)}', (w, p.get_y() + p.get_height() / 2.),
                        ha='left', va='center', xytext=(5, 0), textcoords='offset points', fontsize=10)
                        
    plt.tight_layout()
    plt.savefig('renda_vs_dizimo.png', dpi=300)
    plt.close()
    
    df_valid.groupby([renda, diz]).size().reset_index(name='Quantidade').to_csv('resumo_renda_dizimo.csv', index=False)
    print("Q05 executada.")

if __name__ == '__main__':
    run()
