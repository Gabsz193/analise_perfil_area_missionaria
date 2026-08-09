import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def run():
    df = pd.read_excel('../../ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx')
    freq = 'Com que frequência participa da missa?'
    
    df_domingo = df[df[freq] == 'Todos os domingos'].copy()
    
    sacramentos = ['Primeira Comunhão', 'Crisma', 'Matrimônio']
    df_sacr = df_domingo.dropna(subset=sacramentos).copy()
    
    df_sacr['Falta_Sacramento'] = df_sacr[sacramentos].apply(lambda x: 'Falta algum' if 'Não' in x.values else 'Completos', axis=1)
    
    plt.figure(figsize=(8, 6))
    ax = sns.countplot(data=df_sacr, x='Falta_Sacramento', palette='Set1')
    plt.title('Gargalo de Sacramentos entre Frequentes (Todos os Domingos)', fontsize=14, weight='bold')
    plt.xlabel('Status dos Sacramentos')
    plt.ylabel('Quantidade de Fiéis')
    
    for p in ax.patches:
        ax.annotate(f'{int(p.get_height())}', (p.get_x() + p.get_width() / 2., p.get_height()),
                    ha='center', va='bottom', fontsize=12, xytext=(0, 5), textcoords='offset points')
                    
    plt.tight_layout()
    plt.savefig('gargalo_sacramentos.png', dpi=300)
    plt.close()
    
    df_sacr.groupby(sacramentos).size().reset_index(name='Quantidade').to_csv('detalhes_sacramentos_domingueiros.csv', index=False)
    print("Q02 executada.")

if __name__ == '__main__':
    run()
