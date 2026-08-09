import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def run():
    df = pd.read_excel('../../ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx')
    comunidade = 'Qual a sua comunidade?'
    acolhimento = 'Você sente que a Igreja é acolhedora?'
    
    df_valid = df.dropna(subset=[comunidade, acolhimento]).copy()
    
    plt.figure(figsize=(10, 6))
    ax = sns.countplot(data=df_valid, x=comunidade, hue=acolhimento, palette='coolwarm')
    plt.title('Sentimento de Acolhimento por Comunidade', fontsize=14, weight='bold')
    plt.xlabel('Comunidade')
    plt.ylabel('Quantidade')
    
    for p in ax.patches:
        h = p.get_height()
        if h > 0:
            ax.annotate(f'{int(h)}', (p.get_x() + p.get_width() / 2., h),
                        ha='center', va='bottom', fontsize=11, xytext=(0, 5), textcoords='offset points')
                        
    plt.tight_layout()
    plt.savefig('acolhimento_por_comunidade.png', dpi=300)
    plt.close()
    
    df_valid.groupby([comunidade, acolhimento]).size().reset_index(name='Quantidade').to_csv('resumo_acolhimento_comunidade.csv', index=False)
    print("Q13 executada.")

if __name__ == '__main__':
    run()
