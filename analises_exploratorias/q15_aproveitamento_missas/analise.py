import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def run():
    df = pd.read_excel('../../ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx')
    horario = 'Qual o horário da missa que você participa?'
    comunidade = 'Qual a sua comunidade?'
    
    # Esta pergunta só existe no formulário de papel, logo filtramos os não nulos
    df_valid = df.dropna(subset=[horario, comunidade]).copy()
    
    if len(df_valid) == 0:
        print("Q15 sem dados suficientes.")
        return

    plt.figure(figsize=(10, 6))
    ax = sns.countplot(data=df_valid, x=horario, hue=comunidade, palette='Set1', order=df_valid[horario].value_counts().index)
    plt.title('Aproveitamento de Coleta (Papel) por Horário de Missa', fontsize=14, weight='bold')
    plt.xlabel('Horário Informado da Missa')
    plt.ylabel('Quantidade')
    
    for p in ax.patches:
        h = p.get_height()
        if h > 0:
            ax.annotate(f'{int(h)}', (p.get_x() + p.get_width() / 2., h),
                        ha='center', va='bottom', fontsize=11, xytext=(0, 5), textcoords='offset points')
                        
    plt.tight_layout()
    plt.savefig('coleta_por_horario_papel.png', dpi=300)
    plt.close()
    
    df_valid.groupby([comunidade, horario]).size().reset_index(name='Quantidade').to_csv('resumo_coleta_papel.csv', index=False)
    print("Q15 executada.")

if __name__ == '__main__':
    run()
