import streamlit as st
import pandas as pd
import plotly.express as px

def render_subjetivas_view(df_filtered: pd.DataFrame = None):
    st.header("Análises Qualitativas e Subjetivas (Agrupadas por IA)")
    st.write("Visualização das respostas de texto livre categorizadas automaticamente por IA em até 10 temas padronizados por pergunta.")
    
    if df_filtered is None or df_filtered.empty:
        st.info("Nenhum dado disponível para análise de respostas subjetivas.")
        return

    # Lista das 7 perguntas com suas respectivas colunas agrupadas
    perguntas_map = {
        "O que mais lhe atrai na Igreja?": ("O que mais lhe atrai na Igreja?", "O que mais lhe atrai na Igreja? (Agrupado por IA)"),
        "Sugestão para Acolhimento": ("Você tem alguma sugestão para que a Igreja seja mais acolhedores?", "Sugestão de Acolhimento (Agrupado por IA)"),
        "Sugestão: Serviço aos Pobres": ("Sugestão:", "Sugestão: Serviço aos Pobres (Agrupado por IA)"),
        "Impacto na Experiência Espiritual": ("Em que impacta a igreja na sua experiência espiritual?", "Impacto Espiritual (Agrupado por IA)"),
        "Serviço Desejado na Programação": ("Há algum serviço que você gostaria de ver na programação da Igreja?", "Serviço Desejado (Agrupado por IA)"),
        "O que falta na Comunidade de Fé": ("Em sua opinião, o que falta na nossa comunidade de fé?", "O que falta na Comunidade (Agrupado por IA)"),
        "Outras Sugestões Gerais": ("Alguma outra sugestão?", "Outras Sugestões (Agrupado por IA)")
    }

    pergunta_selecionada = st.selectbox(
        "Selecione a Pergunta Subjetiva para Analisar:",
        options=list(perguntas_map.keys()),
        index=5 # Padrão: O que falta na comunidade
    )

    orig_col, group_col = perguntas_map[pergunta_selecionada]

    if group_col not in df_filtered.columns:
        st.warning(f"A coluna de agrupamento '{group_col}' não foi encontrada nos dados.")
        return

    # Toggle para ocultar 'Sem resposta / Não informado'
    ocultar_sem_resposta = st.checkbox("Ocultar 'Sem resposta / Não informado'", value=True)

    df_view = df_filtered.copy()
    if ocultar_sem_resposta:
        df_view = df_view[df_view[group_col] != "Sem resposta / Não informado"]

    if df_view.empty:
        st.info("Nenhuma resposta válida encontrada com o filtro selecionado.")
        return

    st.markdown(f"### Distribuição dos Temas: *{pergunta_selecionada}*")
    st.caption(f"Total de respostas analisadas nesta visualização: **{len(df_view)}**")

    # 1. Gráfico de Ranking das Categorias (IA)
    counts = df_view[group_col].value_counts().reset_index()
    counts.columns = ['Categoria (IA)', 'Quantidade']
    counts['Porcentagem'] = (counts['Quantidade'] / counts['Quantidade'].sum() * 100).round(1)

    fig_rank = px.bar(
        counts,
        x='Quantidade',
        y='Categoria (IA)',
        orientation='h',
        text=counts['Porcentagem'].apply(lambda p: f"{p:.1f}%"),
        color='Quantidade',
        color_continuous_scale='Viridis',
        labels={'Quantidade': 'Quantidade de Respostas', 'Categoria (IA)': 'Categoria (IA)'}
    )
    fig_rank.update_layout(yaxis=dict(autorange="reversed"), height=460)
    fig_rank.update_traces(textposition='outside')
    st.plotly_chart(fig_rank, width='stretch')

    st.markdown("---")

    # 2. Agrupamento por Comunidade
    col_comunidade = 'Qual a sua comunidade?'
    if col_comunidade in df_view.columns:
        st.subheader(f"Distribuição dos Temas por Comunidade — {pergunta_selecionada}")
        
        df_com_group = df_view.groupby([group_col, col_comunidade]).size().reset_index(name='Quantidade')
        
        fig_com = px.bar(
            df_com_group,
            x='Quantidade',
            y=group_col,
            color=col_comunidade,
            orientation='h',
            barmode='stack',
            color_discrete_sequence=px.colors.qualitative.Set1,
            labels={'Quantidade': 'Quantidade de Respostas', group_col: 'Categoria (IA)', col_comunidade: 'Comunidade'}
        )
        fig_com.update_layout(yaxis=dict(autorange="reversed"), height=480)
        st.plotly_chart(fig_com, width='stretch')

    st.markdown("---")

    # 3. Tabela de Inspeção de Respostas Textuais por Grupo da IA
    st.subheader("Inspeção Detalhada de Respostas por Categoria (IA)")
    
    categorias_disponiveis = sorted(df_view[group_col].unique())
    cat_filtro = st.selectbox(
        "Filtrar por Categoria Temática (IA):",
        options=["Todas as Categorias"] + categorias_disponiveis
    )

    df_tabela = df_view.copy()
    if cat_filtro != "Todas as Categorias":
        df_tabela = df_tabela[df_tabela[group_col] == cat_filtro]

    cols_exibir = ['ID', 'Qual a sua comunidade?', group_col, orig_col]
    cols_existentes = [c for c in cols_exibir if c in df_tabela.columns]

    st.dataframe(
        df_tabela[cols_existentes].rename(columns={
            group_col: 'Categoria Agrupada por IA',
            orig_col: 'Resposta Original em Texto Livre'
        }),
        width='stretch',
        height=400
    )
