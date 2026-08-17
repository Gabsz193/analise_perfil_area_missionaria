import pandas as pd
import numpy as np
import re
import os
from rapidfuzz import fuzz

file_input1 = "ÁREA MISSIONÁRIA SAGRADA FAMÍLIA JAPIIM AUTOMATICO.xlsx"
file_input2 = "ÁREA MISSIONÁRIA SAGRADA FAMÍLIA JAPIIM MANUAL.xlsx"
file_output = "ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx"

PASTORAIS_PADRAO = {
    'Catequese': ['catequese', 'catequista', 'crisma', 'catequese infantil'],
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

def padronizar_texto_pastoral(val):
    if pd.isna(val):
        return np.nan
    
    raw_norm = normalize_str(val)
    if any(neg in raw_norm for neg in ['nao', 'nenhum', 'nenhuma', 'nao participo', 'gostaria']):
        return np.nan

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

    if grupos_encontrados:
        return "; ".join(sorted(list(grupos_encontrados)))
    return val

def clean_text(val):
    if pd.isna(val):
        return np.nan
    val = str(val).replace('\xa0', ' ').strip()
    val = val.rstrip(';').strip()
    val = re.sub(r'\s+', ' ', val)
    return val

def clean_excel():
    if not os.path.exists(file_input1) or not os.path.exists(file_input2):
        print(f"Erro: Arquivos de entrada não encontrados.")
        return

    print("=== HIGIENIZANDO E CONCATENANDO DATASETS DE RESPOSTAS ===")
    
    df1 = pd.read_excel(file_input1)
    df2 = pd.read_excel(file_input2)

    # 1. Limpar nomes das colunas em ambos os datasets
    df1.columns = [clean_text(col) for col in df1.columns]
    df2.columns = [clean_text(col) for col in df2.columns]

    # Adicionar origem do preenchimento: Fiel (Formulário Digital) vs Agente (Pesquisa em Papel)
    df1['Tipo de Preenchimento'] = 'Fiel'
    df2['Tipo de Preenchimento'] = 'Agente'

    # Padronizar nomes das colunas de horário de início e conclusão
    if 'Hora de início' in df1.columns and 'Start time' not in df1.columns:
        df1['Start time'] = df1['Hora de início']
    if 'Hora de conclusão' in df1.columns and 'Completion time' not in df1.columns:
        df1['Completion time'] = df1['Hora de conclusão']

    # 2. Na Planilha 2: Transferir 'Data de Preenchimento:' para 'Start time' e 'Completion time'
    if 'Data de Preenchimento:' in df2.columns:
        df2['Start time'] = df2['Data de Preenchimento:']
        df2['Completion time'] = df2['Data de Preenchimento:']
        df2.drop(columns=['Data de Preenchimento:'], inplace=True)
    elif 'Hora de início' in df2.columns and 'Start time' not in df2.columns:
        df2['Start time'] = df2['Hora de início']
        df2['Completion time'] = df2['Hora de conclusão']

    # 3. Concatenar os dois datasets
    df = pd.concat([df1, df2], ignore_index=True)

    if 'Hora de início' in df.columns and 'Start time' in df.columns:
        df['Hora de início'] = df['Hora de início'].fillna(df['Start time'])

    # 4. Remover respostas totalmente vazias (onde não houve preenchimento de perguntas)
    cols_formulario = [c for c in df.columns if c not in ['ID', 'Start time', 'Completion time', 'Hora de início', 'Hora de conclusão', 'Email', 'Name', 'Last modified time', 'Tipo de Preenchimento']]
    mask_totalmente_vazio = df[cols_formulario].isna().all(axis=1)
    qtd_removidos = mask_totalmente_vazio.sum()
    if qtd_removidos > 0:
        print(f"Removidas {qtd_removidos} respostas totalmente vazias/em branco.")
        df = df[~mask_totalmente_vazio].copy()

    # 5. Tratar desalinhamento de colunas (Faixa etária / Comunidade)
    faixas_etarias_conhecidas = [
        '0 a 6 anos', '7 a 17 anos', '18 a 29 anos', '30 a 49 anos', 
        '50 a 60 anos', '61 a 70 anos', 'Acima de 71 anos', 'Acima de 71'
    ]

    if 'Qual a sua comunidade?' in df.columns and 'Faixa etária' in df.columns:
        mask_troca = df['Qual a sua comunidade?'].astype(str).str.strip().isin(faixas_etarias_conhecidas)
        df.loc[mask_troca & df['Faixa etária'].isna(), 'Faixa etária'] = df.loc[mask_troca, 'Qual a sua comunidade?']
        df.loc[mask_troca, 'Qual a sua comunidade?'] = np.nan

    # 6. Regra de inferência de comunidade por horário (Primeiro dia da pesquisa - 01/08/2026 e anteriores)
    if 'Start time' in df.columns and 'Qual a sua comunidade?' in df.columns:
        df['Start time_dt'] = pd.to_datetime(df['Start time'])
        mask_sem_comunidade = df['Qual a sua comunidade?'].isna() & (df['Start time_dt'] <= '2026-08-01 23:59:59')
        
        mask_sagrada = mask_sem_comunidade & (
            (df['Start time_dt'] < '2026-08-01 00:00:00') | 
            ((df['Start time_dt'].dt.date == pd.to_datetime('2026-08-01').date()) & (df['Start time_dt'].dt.hour < 19))
        )
        df.loc[mask_sagrada, 'Qual a sua comunidade?'] = 'Sagrada Família'
        
        mask_jesus = mask_sem_comunidade & (
            (df['Start time_dt'].dt.date == pd.to_datetime('2026-08-01').date()) & (df['Start time_dt'].dt.hour >= 19)
        )
        df.loc[mask_jesus, 'Qual a sua comunidade?'] = 'Jesus Luz dos Povos'
        
        df.drop(columns=['Start time_dt'], inplace=True)

    # 7. Limpeza geral de células de texto
    for col in df.columns:
        if col not in ['Start time', 'Completion time', 'Last modified time']:
            df[col] = df[col].astype(str).apply(lambda x: clean_text(x) if x != 'nan' and x != 'None' else np.nan)

    # 8. Padronização específica de Faixa Etária
    if 'Faixa etária' in df.columns:
        def normaliza_faixa(val):
            if pd.isna(val):
                return val
            val_str = str(val).strip().lower()
            if '71' in val_str or '75' in val_str or '77' in val_str or '78' in val_str or '80' in val_str or '86' in val_str or 'acima' in val_str:
                return 'Acima de 71 anos'
            if '30 a 49' in val_str:
                return '30 a 49 anos'
            if '50 a 60' in val_str:
                return '50 a 60 anos'
            if '18 a 29' in val_str:
                return '18 a 29 anos'
            if '61 a 70' in val_str:
                return '61 a 70 anos'
            if '7 a 17' in val_str:
                return '7 a 17 anos'
            if '0 a 6' in val_str:
                return '0 a 6 anos'
            return val
        
        df['Faixa etária'] = df['Faixa etária'].apply(normaliza_faixa)

    # 9. Padronização do Texto Livre das Pastorais
    if 'Se sim, qual?' in df.columns:
        df['Se sim, qual?'] = df['Se sim, qual?'].apply(padronizar_texto_pastoral)

    # 10. Resolução de Inconsistências Pastoral
    col_sim_nao = 'Participa de algum grupo, pastoral ou movimento?'
    col_qual = 'Se sim, qual?'
    
    if col_sim_nao in df.columns and col_qual in df.columns:
        mask_gev = df[col_qual].astype(str).str.strip().str.lower().str.contains('esperança viva|esperanca viva|gev', na=False)
        df.loc[mask_gev, col_sim_nao] = 'Sim'
        df.loc[mask_gev, col_qual] = 'Grupo Esperança Viva (GEV)'
        
        mask_sim_nulo = (df[col_sim_nao] == 'Sim') & (df[col_qual].isna() | (df[col_qual].astype(str).str.strip() == ''))
        df.loc[mask_sim_nulo, col_sim_nao] = 'Não'
        df.loc[mask_sim_nulo, col_qual] = np.nan
        
        mask_nao_com_texto = (df[col_sim_nao] == 'Não') & df[col_qual].notna() & (~mask_gev)
        df.loc[mask_nao_com_texto, col_sim_nao] = 'Não'
        df.loc[mask_nao_com_texto, col_qual] = np.nan

    # 11. Padronização de Bairros
    if 'Bairro ou região onde mora?' in df.columns:
        def padronizar_bairro(val):
            if pd.isna(val): return np.nan
            import unicodedata
            text = str(val).strip().upper()
            text = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('utf-8')
            
            if not text or text == 'NAN' or 'NAO RESP' in text or 'NAO INF' in text:
                return 'Não Informado'
                
            if 'JAP' in text:
                if '1' in text or ' I' in text or text.endswith(' I'): return 'Japiim 1'
                if '2' in text or 'II' in text or 'LL' in text or '3' in text: return 'Japiim 2'
                return 'Japiim'
            
            if 'NOVA REP' in text: return 'Nova República'
            if 'MIRANDA' in text: return 'Eliza Miranda'
            if '2000' in text: return 'Manaus 2000'
            if '10' in text or 'DEZ' in text: return 'Parque 10'
            if 'INDUS' in text or text == 'DISTRITO': return 'Distrito Industrial'
            if 'ALEIXO' in text: return 'Aleixo / Novo Aleixo'
            if 'FLORES' in text: return 'Flores'
            if 'MAUAZ' in text or 'JARDIM MAUA' in text: return 'Mauazinho'
            if 'PETR' in text: return 'Petrópolis'
            
            # Capitalize properly any other neighborhood
            return text.title()
            
        df['Bairro ou região onde mora?'] = df['Bairro ou região onde mora?'].apply(padronizar_bairro)

    # 12. Agrupamento Subjetivo por IA Gemini (Máximo de 10 grupos por coluna)
    try:
        from analises.analise_subjetivas.nlp_gemini_clustering import aplicar_agrupamento_gemini
        df = aplicar_agrupamento_gemini(df)
    except Exception as e:
        print(f"Erro ao aplicar agrupamento Gemini: {e}")

    # 13. Salvar aba limpa concatenada
    writer = pd.ExcelWriter(file_output, engine='openpyxl')
    df.to_excel(writer, sheet_name='Sheet1', index=False)
    writer.close()
    
    print(f"Planilha limpa e concatenada gerada com sucesso: {file_output} ({len(df)} respostas totais)")

if __name__ == "__main__":
    clean_excel()
