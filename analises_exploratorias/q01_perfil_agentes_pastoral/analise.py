import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def run():
    df = pd.read_excel('../../ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx')
    col_pastoral = 'Participa de algum grupo, pastoral ou movimento?'
    cols_demog = ['Faixa etária', 'Escolaridade', 'Estado civil']
    
    df_valid = df.dropna(subset=[col_pastoral] + cols_demog)
    
    sns.set_theme(style="whitegrid")
    for col in cols_demog:
        plt.figure(figsize=(10, 6))
        ax = sns.countplot(data=df_valid, y=col, hue=col_pastoral, palette='Set2')
        plt.title(f'Perfil: {col} por Participação em Pastoral', fontsize=14, weight='bold')
        plt.xlabel('Quantidade')
        plt.ylabel(col)
        
        for p in ax.patches:
            w = p.get_width()
            if w > 0:
                ax.annotate(f'{int(w)}', (w, p.get_y() + p.get_height() / 2.),
                            ha='left', va='center', xytext=(5, 0), textcoords='offset points', fontsize=10)
        
        plt.tight_layout()
        plt.savefig(f'perfil_pastoral_{col.lower().replace(" ", "_")}.png', dpi=300)
        plt.close()
    
    # Gerar CSV
    resumo = df_valid.groupby([col_pastoral] + cols_demog).size().reset_index(name='Quantidade')
    resumo.to_csv('resumo_perfil_pastoral.csv', index=False)
    print("Q01 executada.")

if __name__ == '__main__':
    run()
