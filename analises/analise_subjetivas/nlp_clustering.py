import pandas as pd
import numpy as np
import re
import os

GENERIC_FILLER_EXPRESSIONS = [
    'nada', 'nao', 'no', 'nda', 'n d a', 'nao sei', 'nao informado', 'sem resposta', 'sem sugestao',
    'nenhuma', 'nenhum', '.', 'ok', 'tudo bom', 'tudo otimo', 'esta bom',
    'nao respondeu', 'nao tenho', 'por enquanto nao', 'ao meu ver nada',
    'para mim esta ok', 'pra mim esta ok', 'para mim esta tudo ok', 'esta ok', 'ta ok', 'ok.',
    'nao sei afirmar', 'nao sei dizer', 'nao sei opinar', 'nao sei opnar', 'nao sei responder', 'sem opiniao',
    'tudo ok', 'tudo em ordem', 'tudo certo', 'tudo muito bom', 'tudo perfeito', 'tudo bem',
    'n/a', 'na', 'n a', 'n/d', 'nd', 'nil', 'none', 'null', 'nada a declarar', 'por enquanto nada',
    'nada a sugerir', 'sem comentarios', 'sem comentario', 'esta otimo', 'esta perfeito',
    'pra mim esta tudo certo', 'para mim esta tudo certo', 'ta tudo certo', 'estou observando',
    'a principio nada', 'acho que esta otimo', 'eu recente nao consigo avaliar com precisao',
    'recente nao consigo avaliar', 'nao consigo avaliar', 'nao sei avaliar', 'otimo', 'otima',
    'primeira vez que participo', 'nao vejo algo que falta', 'acho que nao falta nada',
    'dificil opinar', 'esta tudo correto', 'recem chegada', 'caminhando bem',
    'nao tinha pagina 4', 'gosto de tudo na nossa igreja', 'sou de fora'
]

def normalize_text(text):
    if pd.isna(text):
        return ""
    s = str(text).lower().strip()
    s = re.sub(r'[ãáâà]', 'a', s)
    s = re.sub(r'[éêè]', 'e', s)
    s = re.sub(r'[íîì]', 'i', s)
    s = re.sub(r'[õóôò]', 'o', s)
    s = re.sub(r'[úûù]', 'u', s)
    s = re.sub(r'[ç]', 'c', s)
    s = re.sub(r'[^a-z0-9\s/]', ' ', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip()

def is_generic_empty(norm_text):
    if not norm_text or len(norm_text) <= 3:
        return True
    if norm_text in GENERIC_FILLER_EXPRESSIONS:
        return True
    
    if re.search(r'\b(nda|n d a|nao|nada|nenhuma|nenhum)\b', norm_text):
        words = norm_text.split()
        if len(words) <= 3 and any(w in ['nao', 'nda', 'nada', 'nenhuma', 'nenhum', 'sem', 'tenho', 'sei'] for w in words):
            return True

    patterns = [
        'tudo ok', 'tudo certo', 'tudo em ordem', 'tudo otimo', 'esta otimo', 'acho que esta otimo',
        'para mim esta ok', 'pra mim esta ok', 'pra mim esta tudo certo', 'ta tudo certo',
        'nao sei', 'nao sei opnar', 'nao sei opinar', 'nao sei afirmar', 'nao consigo avaliar',
        'estou observando', 'a principio nada', 'ao meu ver nada', 'sem comentarios', 'por enquanto nada',
        'nenhuma', 'nenhum'
    ]
    
    if any(p in norm_text for p in patterns):
        return True
    return False

# -------------------------------------------------------------------
# 1. O que mais lhe atrai na Igreja? (Strictly 10 Categories Max)
# -------------------------------------------------------------------
def categorizar_o_que_atrai(val):
    norm = normalize_text(val)
    if is_generic_empty(norm):
        return "Sem resposta / Não informado"
    
    if any(k in norm for k in ['padre', 'homilia', 'sermão', 'palavra', 'pregação', 'celebracao', 'missa', 'liturgia']):
        return "Missas e Homilia do Padre"
    if any(k in norm for k in ['uniao', 'comunhao', 'fraternidade', 'amizade', 'irmãos', 'irmaos', 'juntos', 'comunidade']):
        return "Comunhão e Fraternidade"
    if any(k in norm for k in ['acolhimento', 'acolhida', 'acolhedor', 'paz', 'tranquilidade', 'bem estar', 'harmonia']):
        return "Acolhimento e Paz Espiritual"
    if any(k in norm for k in ['santissimo', 'adoracao', 'sacramento', 'eucaristia', 'hostia']):
        return "Adoração ao Santíssimo"
    if any(k in norm for k in ['musica', 'canto', 'louvor', 'coral', 'músicas', 'cantos']):
        return "Música e Cânticos"
    if any(k in norm for k in ['pastoral', 'grupo', 'trabalho', 'servico', 'servir', 'ajudar', 'voluntario', 'projetos']):
        return "Trabalho Pastoral e Servir"
    if any(k in norm for k in ['deus', 'oracao', 'fe', 'espiritual', 'espiritualidade', 'jesus', 'cristo']):
        return "Proximidade com Deus e Oração"
    if any(k in norm for k in ['pobres', 'caridade', 'acao social', 'necessitados', 'ajuda']):
        return "Caridade e Ação Social"
    
    return "Outros Motivos / Tradição"

# -------------------------------------------------------------------
# 2. Sugestão para Acolhimento (Strictly 10 Categories Max)
# -------------------------------------------------------------------
def categorizar_sugestao_acolhimento(val):
    norm = normalize_text(val)
    if is_generic_empty(norm):
        return "Sem resposta / Não informado"
    
    if any(k in norm for k in ['porta', 'recepção', 'recepcao', 'equipe', 'acolhida', 'pastoral da acolhida', 'saudar']):
        return "Pastoral da Acolhida na Entrada"
    if any(k in norm for k in ['cafe', 'confraternização', 'confraternizacao', 'roda', 'conversar', 'socializar', 'encontro']):
        return "Momentos de Convivência e Cafés"
    if any(k in norm for k in ['novo', 'visitante', 'chegam', 'primeira vez', 'apresentar']):
        return "Atenção a Novos Fiéis e Visitantes"
    if any(k in norm for k in ['empatia', 'compaixao', 'julgar', 'julgamento', 'amor', 'respeito', 'carinho']):
        return "Mais Empatia e Menos Julgamento"
    if any(k in norm for k in ['jovem', 'jovens', 'crianca', 'criancas', 'infantil', 'juventude']):
        return "Integração dos Jovens e Crianças"
    if any(k in norm for k in ['idoso', 'idosos', 'doente', 'doentes', 'visita']):
        return "Cuidado com Idosos e Doentes"
    if any(k in norm for k in ['comunicacao', 'divulgação', 'divulgacao', 'horario', 'whatsapp', 'aviso']):
        return "Comunicação Clara e Informação"
    if any(k in norm for k in ['ja e', 'parabens', 'excelente', 'continuar']):
        return "Já é Muito Acolhedora / Elogios"
    
    return "Eventos e Outras Sugestões"

# -------------------------------------------------------------------
# 3. Sugestão: Serviço aos Pobres (Strictly 10 Categories Max)
# -------------------------------------------------------------------
def categorizar_servico_pobres(val):
    norm = normalize_text(val)
    if is_generic_empty(norm):
        return "Sem resposta / Não informado"
    
    if any(k in norm for k in ['cesta', 'alimento', 'comida', 'sopao', 'sopão', 'doacao', 'doacoes', 'mantimentos']):
        return "Doação de Cestas e Alimentos"
    if any(k in norm for k in ['rua', 'morador', 'desabrigo', 'necessitado', 'carente', 'moradores']):
        return "Apoio a Moradores de Rua e Carentes"
    if any(k in norm for k in ['saude', 'medico', 'remedio', 'psicologo', 'exame', 'medicina']):
        return "Atendimento de Saúde e Psicológico"
    if any(k in norm for k in ['curso', 'profissional', 'capacitacao', 'oficina', 'emprego', 'trabalho']):
        return "Cursos Profissionalizantes"
    if any(k in norm for k in ['visita', 'casas', 'residencia', 'idoso', 'doente', 'familias']):
        return "Visitações Domiciliares"
    if any(k in norm for k in ['divulgar', 'divulgacao', 'chamar', 'engajar', 'ajudar mais', 'participe']):
        return "Divulgação e Engajamento"
    if any(k in norm for k in ['parceria', 'projeto', 'centro social', 'associação', 'associacao']):
        return "Projetos e Centros Sociais"
    if any(k in norm for k in ['ja faz', 'continua', 'parabens']):
        return "Serviço Já Realizado com Sucesso"
    
    return "Outras Ações Sociais"

# -------------------------------------------------------------------
# 4. Impacto Espiritual (Strictly 10 Categories Max)
# -------------------------------------------------------------------
def categorizar_impacto_espiritual(val):
    norm = normalize_text(val)
    if is_generic_empty(norm):
        return "Sem resposta / Não informado"
    
    if any(k in norm for k in ['fe', 'fé', 'deus', 'fortalecimento', 'crescimento', 'proximo de deus']):
        return "Fortalecimento da Fé e Conexão"
    if any(k in norm for k in ['paz', 'calma', 'alivio', 'ansiedade', 'conforto', 'tranquilidade', 'refugio']):
        return "Paz Interior e Conforto"
    if any(k in norm for k in ['mudanca', 'mudar', 'conversao', 'transformacao', 'melhor pessoa', 'evoluir']):
        return "Conversão e Transformação Pessoal"
    if any(k in norm for k in ['familia', 'pertencimento', 'casa', 'acolhido', 'segunda casa']):
        return "Sentimento de Pertencimento"
    if any(k in norm for k in ['palavra', 'aprendizado', 'ensinamento', 'estudo', 'conhecimento', 'sabedoria']):
        return "Aprendizado da Palavra"
    if any(k in norm for k in ['força', 'forca', 'superar', 'problemas', 'dificuldade', 'sustento', 'suporte']):
        return "Força para Superar Dificuldades"
    if any(k in norm for k in ['amor', 'caridade', 'proximo', 'perdao', 'humildade']):
        return "Crescimento no Amor ao Próximo"
    if any(k in norm for k in ['100%', 'total', 'positivo', 'fundamental', 'essencial', 'grande']):
        return "Impacto Totalmente Positivo"
    
    return "Outros Impactos Espirituais"

# -------------------------------------------------------------------
# 5. Serviço Desejado na Programação (Strictly 10 Categories Max)
# -------------------------------------------------------------------
def categorizar_servico_desejado(val):
    norm = normalize_text(val)
    if is_generic_empty(norm):
        return "Sem resposta / Não informado"
    
    if any(k in norm for k in ['jovem', 'jovens', 'juventude', 'terco jovem', 'retiro jovem', 'gincana']):
        return "Grupo de Jovens e Retiros"
    if any(k in norm for k in ['adoracao', 'santissimo', 'vigilia', 'exposicao']):
        return "Adoração ao Santíssimo"
    if any(k in norm for k in ['confissao', 'confissões', 'confessar', 'penitencia']):
        return "Atendimento e Confissão"
    if any(k in norm for k in ['maes', 'mães', 'mulheres', 'clube de maes', 'filhos']):
        return "Mães que Oram pelos Filhos"
    if any(k in norm for k in ['crianca', 'criancas', 'infantil', 'kids', 'escolinha']):
        return "Espaço Kids e Crianças"
    if any(k in norm for k in ['estudo', 'biblia', 'biblico', 'curso', 'formacao', 'palestra']):
        return "Estudos Bíblicos e Cursos"
    if any(k in norm for k in ['visita', 'idoso', 'enfermo', 'doente', 'casa']):
        return "Visitas Domiciliares"
    if any(k in norm for k in ['canto', 'musica', 'violao', 'teatro', 'instrumento', 'coral']):
        return "Aulas de Canto, Música e Teatro"
    
    return "Outros Serviços e Programações"

# -------------------------------------------------------------------
# 6. O que falta na Comunidade de Fé (Strictly 10 Categories Max)
# -------------------------------------------------------------------
def categorizar_o_que_falta(val):
    norm = normalize_text(val)
    if is_generic_empty(norm):
        return "Sem resposta / Não informado"
    
    if any(k in norm for k in ['jovem', 'jovens', 'juventude', 'adolescente', 'terco jovem']):
        return "Espaço para a Juventude"
    if any(k in norm for k in ['uniao', 'união', 'fraternidade', 'comunhao', 'dialogo', 'entrosamento']):
        return "União e Fraternidade"
    if any(k in norm for k in ['acolhimento', 'acolhida', 'empatia', 'compaixao', 'amor', 'respeito', 'fofoca']):
        return "Acolhimento e Empatia"
    if any(k in norm for k in ['adoracao', 'santissimo', 'oracao', 'terco', 'rosario', 'missa diaria']):
        return "Adoração e Oração"
    if any(k in norm for k in ['visita', 'casa', 'idoso', 'doente', 'enfermo', 'padre ir']):
        return "Visitas a Enfermos e Idosos"
    if any(k in norm for k in ['agentes', 'voluntario', 'pessoas para ajudar', 'ajuda', 'pastorais']):
        return "Mais Voluntários nas Pastorais"
    if any(k in norm for k in ['comunicacao', 'divulgacao', 'informacao', 'redes sociais', 'avisos']):
        return "Comunicação e Divulgação"
    if any(k in norm for k in ['pobres', 'caridade', 'acao social', 'necessitados', 'cesta']):
        return "Ações Sociais aos Pobres"
    
    return "Outras Necessidades Comunitárias"

# -------------------------------------------------------------------
# 7. Alguma outra sugestão? (Strictly 10 Categories Max)
# -------------------------------------------------------------------
def categorizar_outras_sugestoes(val):
    norm = normalize_text(val)
    if is_generic_empty(norm):
        return "Sem resposta / Não informado"
    
    if any(k in norm for k in ['jovem', 'jovens', 'juventude', 'gincana', 'esporte', 'jusc']):
        return "Iniciativas para Jovens"
    if any(k in norm for k in ['musica', 'canto', 'grupo de canto', 'animacao', 'louvor']):
        return "Melhorias no Ministério de Música"
    if any(k in norm for k in ['som', 'banco', 'bancos', 'reforma', 'construcao', 'sala', 'infraestrutura', 'banheiro']):
        return "Infraestrutura, Som e Reformas"
    if any(k in norm for k in ['horario', 'missa de manha', 'domingo de manha', 'confissao sabado', 'missa diaria']):
        return "Horários de Missas e Confissões"
    if any(k in norm for k in ['curso', 'formacao', 'palestra', 'estudo', 'biblia', 'saude mental']):
        return "Cursos, Formações e Palestras"
    if any(k in norm for k in ['idoso', 'idosos', 'familia', 'casais', 'maes', 'filhos']):
        return "Atividades para Idosos e Famílias"
    if any(k in norm for k in ['redes sociais', 'instagram', 'site', 'divulgar', 'transparencia', 'comunicacao']):
        return "Comunicação e Redes Sociais"
    if any(k in norm for k in ['padre', 'pároco', 'paroco', 'homilia', 'portugues']):
        return "Proximidade do Pároco"
    
    return "Elogios e Outras Sugestões"


def aplicar_agrupamento_subjetivo(df: pd.DataFrame) -> pd.DataFrame:
    df_out = df.copy()
    
    mapping_cols = [
        ('O que mais lhe atrai na Igreja?', 'O que mais lhe atrai na Igreja? (Agrupado por IA)', categorizar_o_que_atrai),
        ('Você tem alguma sugestão para que a Igreja seja mais acolhedores?', 'Sugestão de Acolhimento (Agrupado por IA)', categorizar_sugestao_acolhimento),
        ('Sugestão:', 'Sugestão: Serviço aos Pobres (Agrupado por IA)', categorizar_servico_pobres),
        ('Em que impacta a igreja na sua experiência espiritual?', 'Impacto Espiritual (Agrupado por IA)', categorizar_impacto_espiritual),
        ('Há algum serviço que você gostaria de ver na programação da Igreja?', 'Serviço Desejado (Agrupado por IA)', categorizar_servico_desejado),
        ('Em sua opinião, o que falta na nossa comunidade de fé?', 'O que falta na Comunidade (Agrupado por IA)', categorizar_o_que_falta),
        ('Alguma outra sugestão?', 'Outras Sugestões (Agrupado por IA)', categorizar_outras_sugestoes)
    ]
    
    print("\n=== EXECUTANDO AGRUPAMENTO SUBJETIVO POR IA (ESTRITAMENTE MÁX. 10 GRUPOS POR COLUNA) ===")
    for orig_col, new_col, func in mapping_cols:
        if orig_col in df_out.columns:
            df_out[new_col] = df_out[orig_col].apply(func)
            counts = df_out[new_col].value_counts()
            print(f"\nColuna: '{new_col}' ({len(counts)} categorias geradas):")
            for cat, cnt in counts.items():
                print(f"  - {cat}: {cnt}")
        else:
            print(f"Aviso: Coluna '{orig_col}' não encontrada no dataframe.")
            
    return df_out

if __name__ == "__main__":
    file_path = "ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx"
    if os.path.exists(file_path):
        df_test = pd.read_excel(file_path)
        df_res = aplicar_agrupamento_subjetivo(df_test)
