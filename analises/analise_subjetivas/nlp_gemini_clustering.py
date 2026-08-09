import os
import json
import re
import time
import pandas as pd
import numpy as np
from dotenv import load_dotenv

# Carregar variáveis do arquivo .env
load_dotenv()

CACHE_FILE = "analises/analise_subjetivas/gemini_categories_cache.json"

# Mapeamento de Perguntas com STRICTAMENTE 10 CATEGORIAS TOTAL por coluna
PERGUNTAS_SUBJETIVAS = [
    {
        "orig_col": "O que mais lhe atrai na Igreja?",
        "new_col": "O que mais lhe atrai na Igreja? (Agrupado por IA)",
        "categorias": [
            "Missas e Homilia do Padre",
            "Comunhão e Fraternidade",
            "Acolhimento e Paz Espiritual",
            "Adoração ao Santíssimo",
            "Música e Cânticos",
            "Trabalho Pastoral e Servir",
            "Proximidade com Deus e Oração",
            "Caridade e Ação Social",
            "Outros Motivos / Tradição",
            "Sem resposta / Não informado"
        ]
    },
    {
        "orig_col": "Você tem alguma sugestão para que a Igreja seja mais acolhedores?",
        "new_col": "Sugestão de Acolhimento (Agrupado por IA)",
        "categorias": [
            "Pastoral da Acolhida na Entrada",
            "Momentos de Convivência e Cafés",
            "Atenção a Novos Fiéis e Visitantes",
            "Mais Empatia e Menos Julgamento",
            "Integração dos Jovens e Crianças",
            "Cuidado com Idosos e Doentes",
            "Comunicação Clara e Informação",
            "Eventos e Outras Sugestões",
            "Já é Muito Acolhedora / Elogios",
            "Sem resposta / Não informado"
        ]
    },
    {
        "orig_col": "Sugestão:",
        "new_col": "Sugestão: Serviço aos Pobres (Agrupado por IA)",
        "categorias": [
            "Doação de Cestas e Alimentos",
            "Apoio a Moradores de Rua e Carentes",
            "Atendimento de Saúde e Psicológico",
            "Cursos Profissionalizantes",
            "Visitações Domiciliares",
            "Divulgação e Engajamento",
            "Projetos e Centros Sociais",
            "Serviço Já Realizado com Sucesso",
            "Outras Ações Sociais",
            "Sem resposta / Não informado"
        ]
    },
    {
        "orig_col": "Em que impacta a igreja na sua experiência espiritual?",
        "new_col": "Impacto Espiritual (Agrupado por IA)",
        "categorias": [
            "Fortalecimento da Fé e Conexão",
            "Paz Interior e Conforto",
            "Conversão e Transformação Pessoal",
            "Sentimento de Pertencimento",
            "Aprendizado da Palavra",
            "Força para Superar Dificuldades",
            "Crescimento no Amor ao Próximo",
            "Impacto Totalmente Positivo",
            "Outros Impactos Espirituais",
            "Sem resposta / Não informado"
        ]
    },
    {
        "orig_col": "Há algum serviço que você gostaria de ver na programação da Igreja?",
        "new_col": "Serviço Desejado (Agrupado por IA)",
        "categorias": [
            "Grupo de Jovens e Retiros",
            "Adoração ao Santíssimo",
            "Atendimento e Confissão",
            "Mães que Oram pelos Filhos",
            "Espaço Kids e Crianças",
            "Estudos Bíblicos e Cursos",
            "Visitas Domiciliares",
            "Aulas de Canto, Música e Teatro",
            "Outros Serviços e Programações",
            "Sem resposta / Não informado"
        ]
    },
    {
        "orig_col": "Em sua opinião, o que falta na nossa comunidade de fé?",
        "new_col": "O que falta na Comunidade (Agrupado por IA)",
        "categorias": [
            "Espaço para a Juventude",
            "União e Fraternidade",
            "Acolhimento e Empatia",
            "Adoração e Oração",
            "Mais Voluntários nas Pastorais",
            "Comunicação e Divulgação",
            "Visitas a Enfermos e Idosos",
            "Ações Sociais aos Pobres",
            "Outras Necessidades Comunitárias",
            "Sem resposta / Não informado"
        ]
    },
    {
        "orig_col": "Alguma outra sugestão?",
        "new_col": "Outras Sugestões (Agrupado por IA)",
        "categorias": [
            "Iniciativas para Jovens",
            "Melhorias no Ministério de Música",
            "Infraestrutura, Som e Reformas",
            "Horários de Missas e Confissões",
            "Cursos, Formações e Palestras",
            "Atividades para Idosos e Famílias",
            "Comunicação e Redes Sociais",
            "Proximidade do Pároco",
            "Elogios e Outras Sugestões",
            "Sem resposta / Não informado"
        ]
    }
]

def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key.strip() == "":
        return None
    try:
        from google import genai
        return genai.Client(api_key=api_key.strip())
    except Exception as e:
        print(f"Erro ao inicializar cliente Gemini: {e}")
        return None

def carregar_cache():
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def salvar_cache(cache):
    os.makedirs(os.path.dirname(CACHE_FILE), exist_ok=True)
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)

def categorizar_com_gemini(col_nome, lista_textos, categorias_permitidas, client):
    if not lista_textos or client is None:
        return {}

    prompt = f"""
Você é um especialista sociopastoral realizando análise qualitativa de dados.
Sua tarefa é analisar as respostas de texto livre dos fiéis para a pergunta:
"{col_nome}"

REGRAS RÍGIDAS DE CLASSIFICAÇÃO:
1. Você DEVE atribuir a cada resposta EXATAMENTE UMA das seguintes 10 categorias permitidas:
{json.dumps(categorias_permitidas, ensure_ascii=False, indent=2)}

2. Respostas vazias, genéricas ("nada", "não", "nda", "ok", "não sei") ou sem conteúdo relevante devem ser classificadas como "Sem resposta / Não informado".
3. Retorne um objeto JSON com a chave "mapeamento", onde cada chave é o texto original e o valor é a categoria escolhida da lista acima.

FORMATO ESPERADO:
{{
  "mapeamento": {{
    "texto original 1": "Nome de Uma Categoria da Lista",
    "texto original 2": "Nome de Uma Categoria da Lista"
  }}
}}

TEXTOS A CLASSIFICAR:
{json.dumps(lista_textos, ensure_ascii=False, indent=2)}
"""

    models_to_try = ["gemini-2.5-flash", "gemini-2.0-flash"]

    for model_name in models_to_try:
        try:
            from google.genai import types
            print(f"  -> Enviando {len(lista_textos)} textos de '{col_nome}' via [{model_name}]...")
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.1
                )
            )
            
            data = json.loads(response.text)
            if isinstance(data, dict):
                if "mapeamento" in data and isinstance(data["mapeamento"], dict):
                    return data["mapeamento"]
                return data
        except Exception as e:
            print(f"  Aviso Gemini ({model_name}): {e}")
            break
        
    return {}

def aplicar_agrupamento_gemini(df: pd.DataFrame) -> pd.DataFrame:
    df_out = df.copy()
    client = get_gemini_client()
    cache = carregar_cache()

    print("\n=== EXECUTANDO AGRUPAMENTO QUALITATIVO VIA GEMINI (EXATAMENTE MÁXIMO 10 GRUPOS POR PERGUNTA) ===")

    for item in PERGUNTAS_SUBJETIVAS:
        orig_col = item["orig_col"]
        new_col = item["new_col"]
        categorias_permitidas = item["categorias"]

        if orig_col not in df_out.columns:
            continue

        textos_unicos = [str(x).strip() for x in df_out[orig_col].dropna().unique() if str(x).strip()]
        
        col_cache = cache.get(orig_col, {})
        textos_pendentes = [t for t in textos_unicos if t not in col_cache]

        if textos_pendentes and client:
            batch_size = 50
            for i in range(0, len(textos_pendentes), batch_size):
                lote = textos_pendentes[i:i+batch_size]
                mapeamento_lote = categorizar_com_gemini(orig_col, lote, categorias_permitidas, client)
                if mapeamento_lote:
                    col_cache.update(mapeamento_lote)
                    cache[orig_col] = col_cache
                    salvar_cache(cache)

        def resolver_categoria(val):
            if pd.isna(val):
                return "Sem resposta / Não informado"
            val_str = str(val).strip()
            if not val_str or val_str.lower() in ['nan', 'none', 'nada', 'nao', 'nda', 'n/a', '.']:
                return "Sem resposta / Não informado"
            res = col_cache.get(val_str)
            if res in categorias_permitidas:
                return res
            # Fallback para função de NLP com exatamente a lista de 10 categorias
            from analises.analise_subjetivas.nlp_clustering import (
                categorizar_o_que_atrai, categorizar_sugestao_acolhimento,
                categorizar_servico_pobres, categorizar_impacto_espiritual,
                categorizar_servico_desejado, categorizar_o_que_falta,
                categorizar_outras_sugestoes
            )
            fallback_funcs = {
                "O que mais lhe atrai na Igreja?": categorizar_o_que_atrai,
                "Você tem alguma sugestão para que a Igreja seja mais acolhedores?": categorizar_sugestao_acolhimento,
                "Sugestão:": categorizar_servico_pobres,
                "Em que impacta a igreja na sua experiência espiritual?": categorizar_impacto_espiritual,
                "Há algum serviço que você gostaria de ver na programação da Igreja?": categorizar_servico_desejado,
                "Em sua opinião, o que falta na nossa comunidade de fé?": categorizar_o_que_falta,
                "Alguma outra sugestão?": categorizar_outras_sugestoes
            }
            if orig_col in fallback_funcs:
                return fallback_funcs[orig_col](val_str)
            return "Sem resposta / Não informado"

        df_out[new_col] = df_out[orig_col].apply(resolver_categoria)
        print(f"✓ '{new_col}': {len(df_out[new_col].unique())} grupos (máximo estrito de 10) atribuídos com sucesso.")

    return df_out

if __name__ == "__main__":
    file_path = "ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx"
    if os.path.exists(file_path):
        df_test = pd.read_excel(file_path)
        df_res = aplicar_agrupamento_gemini(df_test)
