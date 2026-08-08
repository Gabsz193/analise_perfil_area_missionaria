import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from rapidfuzz import process, fuzz
import re
import os

def analisar_pastorais_com_fuzzy():
    file_path = "ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx"
    if not os.path.exists(file_path):
        print(f"Erro: Arquivo {file_path} não encontrado!")
        return

    df = pd.read_excel(file_path)
    col_pastoral_txt = 'Se sim, qual?'
    col_comunidade = 'Qual a sua comunidade?'

    if col_pastoral_txt not in df.columns:
        print(f"Coluna {col_pastoral_txt} não encontrada.")
        return

    respostas_validas = df.dropna(subset=[col_pastoral_txt]).copy()

    PASTORAIS_PADRAO = {
        'Catequese': ['catequese', 'catequista', 'crisma', 'catequese infantil', 'catequese e musica'],
        'Ministros da Eucaristia / MESC': ['ministro da eucaristia', 'ministros', 'minsitro', 'ministro comunhão', 'sagrada comunhão', 'pastoral dos ministros'],
        'Liturgia': ['liturgia', 'leitores'],
        'Ação Social / 5 Pães e 2 Peixinhos / Cáritas': ['5 paes', 'cinco paes', '5 paes e 2 peixes', '5 paes e 2 peixinhos', 'caritas', 'cáritas', 'acao social', 'coleta'],
        'Pastoral Familiar / Movimento de Casais': ['pastoral familiar', 'pastoral familia', 'ens', 'equipe de nossa senhora', 'encontro de casais', 'casias', 'família'],
        'Ministério de Música / Canto': ['musica', 'música', 'canto', 'coral', 'grupo musical', 'grupo de canto', 'ministério'],
        'Coroinhas': ['coroinha', 'coroinhas', 'pastoral dos coroinhas'],
        'Grupo / Núcleo de Oração': ['grupo de oração', 'grupo de oracao', 'núcleo', 'sagrado coração'],
        'Pastoral do Dízimo': ['pastoral do dízimo', 'dízimo', 'dizimo'],
        'Pastoral da Juventude / Movimentos de Jovens': ['pastoral da juventude', 'ejns', 'shalom', 'jovens'],
        'Terço dos Homens': ['terço dos homens', 'terco dos homens'],
        'Pastoral do Surdo': ['pastoral do surdo', 'surdo'],
        'Grupos Missionários / Missionários': ['missionaria', 'missionario', 'missionarios', 'missao'],
        'Movimento Cultural / Folclórico': ['floclorico', 'folclorico', 'dança', 'cultura'],
        'PASCOM (Pastoral da Comunicação)': ['pascom', 'comunicação'],
        'Grupo Esperança Viva (GEV)': ['gev', 'esperança viva', 'grupo esperanca viva'],
        'Pastoral da Saúde': ['pastoral da saúde', 'saúde', 'saude'],
        'Grupo de Artesanato': ['artesanato', 'criação do artesanato']
    }

    def normalize_str(s):
        s = str(s).lower()
        s = re.sub(r'[ãáâà]', 'a', s)
        s = re.sub(r'[éêè]', 'e', s)
        s = re.sub(r'[íîì]', 'i', s)
        s = re.sub(r'[õóôò]', 'o', s)
        s = re.sub(r'[úûù]', 'u', s)
        s = re.sub(r'[ç]', 'c', s)
        return s.strip()

    def extrator_fuzzy_pastorais(texto):
        if pd.isna(texto):
            return []
        
        raw_norm = normalize_str(texto)
        if any(neg in raw_norm for neg in ['nao', 'nenhum', 'nenhuma', 'nao participo', 'gostaria']):
            return []

        grupos_encontrados = set()
        sub_frases = re.split(r'[,e&]+', raw_norm)

        for frase in sub_frases:
            frase = frase.strip()
            if not frase or len(frase) < 2:
                continue

            best_match_category = None
            highest_score = 0

            for categoria, sinonimos in PASTORAIS_PADRAO.items():
                for sin in sinonimos:
                    sin_norm = normalize_str(sin)
                    
                    if sin_norm in frase:
                        best_match_category = categoria
                        highest_score = 100
                        break
                    
                    score_partial = fuzz.partial_ratio(sin_norm, frase)
                    score_sort = fuzz.token_sort_ratio(sin_norm, frase)
                    max_score = max(score_partial, score_sort)

                    if max_score > highest_score and max_score >= 75:
                        highest_score = max_score
                        best_match_category = categoria

                if highest_score == 100:
                    break

            if best_match_category:
                grupos_encontrados.add(best_match_category)

        return list(grupos_encontrados)

    lista_desdobrada = []
    for idx, row in respostas_validas.iterrows():
        comunidade = row[col_comunidade]
        pastorais = extrator_fuzzy_pastorais(row[col_pastoral_txt])
        for p in pastorais:
            lista_desdobrada.append({
                'Comunidade': comunidade,
                'Pastoral_Padronizada': p,
                'Resposta_Original': row[col_pastoral_txt]
            })

    df_pastorais = pd.DataFrame(lista_desdobrada)

    qtd_unicos = df_pastorais['Pastoral_Padronizada'].nunique()
    ranking = df_pastorais['Pastoral_Padronizada'].value_counts().reset_index()
    ranking.columns = ['Pastoral / Grupo', 'Quantidade de Mencionamentos']
    ranking['Percentual (%)'] = (ranking['Quantidade de Mencionamentos'] / len(respostas_validas) * 100).round(1)

    sns.set_theme(style="whitegrid")
    plt.figure(figsize=(13, 8.5))
    
    ax = sns.barplot(
        data=ranking,
        x='Quantidade de Mencionamentos',
        y='Pastoral / Grupo',
        hue='Pastoral / Grupo',
        palette='viridis',
        legend=False
    )
    
    plt.title(f'Mapeamento Completo de Pastorais e Movimentos ({qtd_unicos} Grupos Únicos Identificados)', fontsize=14, fontweight='bold', pad=20)
    plt.xlabel('Quantidade de Fiéis Participantes', fontsize=11, fontweight='bold')
    plt.ylabel('Pastoral / Grupo / Movimento', fontsize=11, fontweight='bold')
    
    for p in ax.patches:
        width = p.get_width()
        if not np.isnan(width) and width > 0:
            ax.annotate(f'{int(width)} fiéis',
                        (width, p.get_y() + p.get_height() / 2.),
                        ha='left', va='center',
                        fontsize=10, fontweight='bold',
                        xytext=(5, 0),
                        textcoords='offset points')

    plt.tight_layout()
    
    dir_out = "analises/analise_pastorais_unicas"
    os.makedirs(dir_out, exist_ok=True)
    
    graph_out = os.path.join(dir_out, "pastorais_unicas_identificadas.png")
    csv_out = os.path.join(dir_out, "mapeamento_pastorais_unicas.csv")
    
    plt.savefig(graph_out, dpi=300)
    plt.close()
    
    ranking.to_csv(csv_out, index=False)
    
    print(f"✅ [analise_pastorais_unicas] Gráfico salvo em: {graph_out}")
    print(f"✅ [analise_pastorais_unicas] Tabela CSV salva em: {csv_out}")

if __name__ == "__main__":
    analisar_pastorais_com_fuzzy()
