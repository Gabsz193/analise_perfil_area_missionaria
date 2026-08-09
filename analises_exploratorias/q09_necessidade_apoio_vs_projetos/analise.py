import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def run():
    df = pd.read_excel('../../ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx')
    apoio = 'Você sente necessidade de apoio em algum área?'
    proj = 'Você participaria de ...'
    
    df_valid = df.dropna(subset=[apoio, proj]).copy()
    
    df_valid[apoio] = df_valid[apoio].astype(str).str.split(';')
    df_valid[proj] = df_valid[proj].astype(str).str.split(';')
    
    df_exp = df_valid.explode(apoio).explode(proj)
    df_exp[apoio] = df_exp[apoio].str.strip()
    df_exp[proj] = df_exp[proj].str.strip()
    
    ct = pd.crosstab(df_exp[apoio].values, df_exp[proj].values, rownames=['Apoio'], colnames=['Projetos'])
    
    plt.figure(figsize=(12, 8))
    sns.heatmap(ct, annot=True, fmt='d', cmap='Blues')
    plt.title('Necessidade de Apoio vs Interesse em Atividades', fontsize=14, weight='bold')
    plt.xlabel('Atividades de Interesse')
    plt.ylabel('Área de Apoio Necessário')
    plt.xticks(rotation=45, ha='right')
    
    plt.tight_layout()
    plt.savefig('apoio_vs_projetos.png', dpi=300)
    plt.close()
    
    ct.to_csv('matriz_apoio_projetos.csv')
    print("Q09 executada.")

if __name__ == '__main__':
    run()
