import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def run():
    df = pd.read_excel('../../ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx')
    tipo_preenchimento = 'Tipo de Preenchimento'
    idade = 'Faixa etária'
    escolaridade = 'Escolaridade'
    
    df_valid = df.dropna(subset=[tipo_preenchimento, idade, escolaridade]).copy()
    
    plt.figure(figsize=(10, 6))
    ax = sns.countplot(data=df_valid, y=idade, hue=tipo_preenchimento, palette='Set2')
    plt.title('Perfil Etário: Preenchimento Digital (Fiel) vs Papel (Agente)', fontsize=14, weight='bold')
    plt.xlabel('Quantidade')
    plt.ylabel('Faixa Etária')
    
    for p in ax.patches:
        w = p.get_width()
        if w > 0:
            ax.annotate(f'{int(w)}', (w, p.get_y() + p.get_height() / 2.),
                        ha='left', va='center', xytext=(5, 0), textcoords='offset points', fontsize=10)
    plt.tight_layout()
    plt.savefig('fiel_vs_agente_idade.png', dpi=300)
    plt.close()
    
    plt.figure(figsize=(10, 6))
    ax2 = sns.countplot(data=df_valid, y=escolaridade, hue=tipo_preenchimento, palette='Set3')
    plt.title('Escolaridade: Preenchimento Digital (Fiel) vs Papel (Agente)', fontsize=14, weight='bold')
    plt.xlabel('Quantidade')
    plt.ylabel('Escolaridade')
    
    for p in ax2.patches:
        w = p.get_width()
        if w > 0:
            ax2.annotate(f'{int(w)}', (w, p.get_y() + p.get_height() / 2.),
                        ha='left', va='center', xytext=(5, 0), textcoords='offset points', fontsize=10)
    plt.tight_layout()
    plt.savefig('fiel_vs_agente_escolaridade.png', dpi=300)
    plt.close()
    
    df_valid.groupby([tipo_preenchimento, idade, escolaridade]).size().reset_index(name='Quantidade').to_csv('resumo_fiel_vs_agente.csv', index=False)
    print("Q14 executada.")

if __name__ == '__main__':
    run()
