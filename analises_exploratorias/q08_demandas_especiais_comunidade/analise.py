import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def run():
    df = pd.read_excel('../../ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx')
    comunidade = 'Qual a sua comunidade?'
    fam = 'Em sua família existe...'
    
    df_valid = df.dropna(subset=[comunidade, fam]).copy()
    
    # Explode as respostas múltiplas
    df_valid[fam] = df_valid[fam].astype(str).str.split(';')
    df_exp = df_valid.explode(fam)
    df_exp[fam] = df_exp[fam].str.strip()
    
    # Filtrar apenas as categorias relevantes se houver muitas (opcional)
    # df_exp = df_exp[df_exp[fam] != 'Não possuímos casos acima listados']
    
    plt.figure(figsize=(12, 8))
    ax = sns.countplot(data=df_exp, y=fam, hue=comunidade, palette='Set1', order=df_exp[fam].value_counts().index)
    plt.title('Condições Familiares Especiais por Comunidade', fontsize=14, weight='bold')
    plt.xlabel('Ocorrências')
    plt.ylabel('Condição')
    
    for p in ax.patches:
        w = p.get_width()
        if w > 0:
            ax.annotate(f'{int(w)}', (w, p.get_y() + p.get_height() / 2.),
                        ha='left', va='center', xytext=(5, 0), textcoords='offset points', fontsize=9)
                        
    plt.tight_layout()
    plt.savefig('condicoes_familiares_comunidade.png', dpi=300)
    plt.close()
    
    df_exp.groupby([comunidade, fam]).size().reset_index(name='Quantidade').to_csv('resumo_demandas.csv', index=False)
    print("Q08 executada.")

if __name__ == '__main__':
    run()
