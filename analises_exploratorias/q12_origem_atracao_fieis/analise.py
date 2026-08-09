import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def run():
    df = pd.read_excel('../../ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx')
    comunidade = 'Qual a sua comunidade?'
    como_conheceu = 'Como conheceu nossa Igreja?'
    
    df_valid = df.dropna(subset=[comunidade, como_conheceu]).copy()
    
    plt.figure(figsize=(10, 6))
    ax = sns.countplot(data=df_valid, y=como_conheceu, hue=comunidade, palette='Set1', order=df_valid[como_conheceu].value_counts().index)
    plt.title('Como os Fiéis Conheceram a Igreja (Por Comunidade)', fontsize=14, weight='bold')
    plt.xlabel('Quantidade')
    plt.ylabel('Forma de Conhecimento')
    
    for p in ax.patches:
        w = p.get_width()
        if w > 0:
            ax.annotate(f'{int(w)}', (w, p.get_y() + p.get_height() / 2.),
                        ha='left', va='center', xytext=(5, 0), textcoords='offset points', fontsize=9)
                        
    plt.tight_layout()
    plt.savefig('origem_fieis.png', dpi=300)
    plt.close()
    
    df_valid.groupby([comunidade, como_conheceu]).size().reset_index(name='Quantidade').to_csv('resumo_origem_fieis.csv', index=False)
    print("Q12 executada.")

if __name__ == '__main__':
    run()
