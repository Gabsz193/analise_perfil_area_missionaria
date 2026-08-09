import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def run():
    df = pd.read_excel('../../ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx')
    comunidade = 'Qual a sua comunidade?'
    alagacao = 'Moradia, sofre com alagação?'
    construcao = 'Moradia (Tipo de construção)'
    
    df_valid = df.dropna(subset=[comunidade, alagacao, construcao]).copy()
    
    plt.figure(figsize=(10, 6))
    ax = sns.countplot(data=df_valid, x=comunidade, hue=alagacao, palette='Reds')
    plt.title('Vulnerabilidade: Sofre com Alagação por Comunidade', fontsize=14, weight='bold')
    plt.xlabel('Comunidade')
    plt.ylabel('Quantidade')
    
    for p in ax.patches:
        h = p.get_height()
        if h > 0:
            ax.annotate(f'{int(h)}', (p.get_x() + p.get_width() / 2., h),
                        ha='center', va='bottom', fontsize=11, xytext=(0, 5), textcoords='offset points')
                        
    plt.tight_layout()
    plt.savefig('alagacao_comunidade.png', dpi=300)
    plt.close()
    
    plt.figure(figsize=(10, 6))
    ax2 = sns.countplot(data=df_valid, y=construcao, hue=comunidade, palette='Set3')
    plt.title('Tipo de Construção da Moradia por Comunidade', fontsize=14, weight='bold')
    plt.xlabel('Quantidade')
    plt.ylabel('Tipo de Construção')
    
    for p in ax2.patches:
        w = p.get_width()
        if w > 0:
            ax2.annotate(f'{int(w)}', (w, p.get_y() + p.get_height() / 2.),
                        ha='left', va='center', xytext=(5, 0), textcoords='offset points', fontsize=9)
    plt.tight_layout()
    plt.savefig('construcao_comunidade.png', dpi=300)
    plt.close()
    
    df_valid.groupby([comunidade, alagacao, construcao]).size().reset_index(name='Quantidade').to_csv('resumo_moradia.csv', index=False)
    print("Q10 executada.")

if __name__ == '__main__':
    run()
