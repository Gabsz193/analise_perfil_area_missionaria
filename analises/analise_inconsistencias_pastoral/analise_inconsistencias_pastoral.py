import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os

def analisar_inconsistencias_pastoral():
    file_path = "ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx"
    if not os.path.exists(file_path):
        print(f"Erro: Arquivo {file_path} não encontrado!")
        return

    df = pd.read_excel(file_path)
    
    col_sim_nao = 'Participa de algum grupo, pastoral ou movimento?'
    col_qual = 'Se sim, qual?'
    col_comunidade = 'Qual a sua comunidade?'

    df[col_sim_nao] = df[col_sim_nao].astype(str).str.strip()

    mask_sim = df[col_sim_nao] == 'Sim'
    negativas_txt = ['', 'nan', 'none', 'não', 'nao', 'nenhum', 'nenhuma', 'não participo']
    
    invalido_sim_vazio = df[mask_sim & (df[col_qual].isna() | df[col_qual].astype(str).str.strip().str.lower().isin(negativas_txt))].copy()
    invalido_sim_vazio['Tipo_Inconsistencia'] = 'Marcou SIM, mas deixou o texto em BRANCO/NULO'

    mask_nao = df[col_sim_nao] == 'Não'
    invalido_nao_preenchido = df[mask_nao & df[col_qual].notna() & (~df[col_qual].astype(str).str.strip().str.lower().isin(negativas_txt))].copy()
    invalido_nao_preenchido['Tipo_Inconsistencia'] = 'Marcou NÃO, mas PREENCHEU nome de pastoral no texto'

    df_inconsistentes = pd.concat([invalido_sim_vazio, invalido_nao_preenchido]).reset_index(drop=True)
    total_invalidos = len(df_inconsistentes)

    resumo_tipo = df_inconsistentes['Tipo_Inconsistencia'].value_counts().reset_index()
    resumo_tipo.columns = ['Tipo de Inconsistência', 'Quantidade de Pessoas']

    cols_view = [col_comunidade, col_sim_nao, col_qual, 'Tipo_Inconsistencia']
    cols_existentes = [c for c in cols_view if c in df_inconsistentes.columns]
    
    dir_out = "analises/analise_inconsistencias_pastoral"
    os.makedirs(dir_out, exist_ok=True)
    
    graph_out = os.path.join(dir_out, "inconsistencias_pastoral.png")
    csv_out = os.path.join(dir_out, "resumo_inconsistencias_pastoral.csv")
    
    df_inconsistentes[cols_existentes].to_csv(csv_out, index=False)
    
    print(f"✅ [analise_inconsistencias_pastoral] Tabela CSV salva em: {csv_out}")

if __name__ == "__main__":
    analisar_inconsistencias_pastoral()
