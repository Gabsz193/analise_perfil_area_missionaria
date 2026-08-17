import streamlit as st
import pandas as pd
import plotly.express as px
from streamlit_calendar import calendar
import datetime

def render_missas_view(df_filtered: pd.DataFrame = None):
    st.header("Análise Temporal: Calendário Interativo e Horários")
    st.write("Navegue pelo calendário abaixo. Clique em qualquer dia ou evento no calendário para atualizar instantaneamente o gráfico de horários abaixo.")
    
    if df_filtered is None or df_filtered.empty or 'Start time' not in df_filtered.columns:
        st.info("Nenhum dado disponível para a análise temporal.")
        return

    df_temporal = df_filtered.dropna(subset=['Start time', 'Qual a sua comunidade?']).copy()
    df_temporal['Start_dt'] = pd.to_datetime(df_temporal['Start time'])
    df_temporal['Data'] = df_temporal['Start_dt'].dt.date
    df_temporal['Data_Str'] = df_temporal['Start_dt'].dt.strftime('%Y-%m-%d')
    df_temporal['Hora'] = df_temporal['Start_dt'].dt.hour

    datas_com_dados = sorted(df_temporal['Data'].unique())
    all_comunidades = sorted([c for c in df_filtered['Qual a sua comunidade?'].dropna().unique() if isinstance(c, str)])

    if not datas_com_dados:
        st.warning("Nenhuma data válida encontrada nos dados filtrados.")
        return

    # Data padrão inicial: a data com maior volume de respostas
    data_mais_movimentada = df_temporal['Data'].value_counts().index[0]
    if 'selected_calendar_date' not in st.session_state or st.session_state['selected_calendar_date'] not in datas_com_dados:
        st.session_state['selected_calendar_date'] = data_mais_movimentada

    # Definir paleta de cores para cada comunidade no calendário
    community_colors = {
        'Sagrada Família': '#1f77b4',
        'Jesus Luz dos Povos': '#d62728',
        'Virgem da Piedade': '#2ca02c',
        'São João Paulo II': '#ff7f0e',
        'Núcleo Sagrado Coração de Jesus': '#e6ab02'
    }
    fallback_colors = px.colors.qualitative.Set1

    # Montar lista de eventos para o FullCalendar
    df_counts_dia_com = df_temporal.groupby(['Data_Str', 'Qual a sua comunidade?']).size().reset_index(name='Quantidade')
    
    events = []
    for idx, row in df_counts_dia_com.iterrows():
        com = row['Qual a sua comunidade?']
        color = community_colors.get(com, fallback_colors[idx % len(fallback_colors)])
        events.append({
            "id": f"event_{idx}",
            "title": f"{com}: {row['Quantidade']}",
            "start": row['Data_Str'],
            "backgroundColor": color,
            "borderColor": color,
            "allDay": True
        })

    # Opções do FullCalendar
    calendar_options = {
        "editable": False,
        "selectable": True,
        "headerToolbar": {
            "left": "today prev,next",
            "center": "title",
            "right": "dayGridMonth,listMonth"
        },
        "initialView": "dayGridMonth",
        "initialDate": "2026-08-01",
        "height": 550
    }

    custom_css = """
        .fc {
            min-height: 550px !important;
            font-family: inherit;
        }
        .fc-toolbar-title {
            font-size: 1.3rem !important;
            font-weight: bold;
        }
        .fc-event {
            cursor: pointer !important;
            padding: 2px 4px;
        }
        .fc-daygrid-day {
            cursor: pointer !important;
        }
    """

    # Injetar CSS no Streamlit para impedir que o iframe colapse para height="0" em produção
    st.markdown("""
        <style>
        iframe[title="streamlit_calendar.calendar"] {
            height: 600px !important;
            min-height: 600px !important;
        }
        div[data-testid="stCustomComponentV1"] {
            min-height: 600px !important;
        }
        </style>
    """, unsafe_allow_html=True)

    # 1. Renderizar o componente FullCalendar
    state = calendar(
        events=events,
        options=calendar_options,
        custom_css=custom_css,
        callbacks=["dateClick", "eventClick", "select"],
        key="missas_fullcalendar_component"
    )

    # 2. Capturar clique no calendário e atualizar o dia selecionado imediatamente nesta mesma execução
    clicked_date_str = None
    if state:
        cb = state.get("callback")
        if cb == "dateClick" and "dateClick" in state:
            clicked_date_str = state["dateClick"].get("dateStr")
        elif cb == "eventClick" and "eventClick" in state:
            evt = state["eventClick"].get("event", {})
            clicked_date_str = evt.get("start")
        elif cb == "select" and "select" in state:
            clicked_date_str = state["select"].get("startStr")
        else:
            if "dateClick" in state and "dateStr" in state["dateClick"]:
                clicked_date_str = state["dateClick"]["dateStr"]
            elif "eventClick" in state and "event" in state["eventClick"]:
                clicked_date_str = state["eventClick"].get("event", {}).get("start")

    if clicked_date_str:
        clean_date_str = str(clicked_date_str).split("T")[0]
        try:
            parsed_dt = pd.to_datetime(clean_date_str).date()
            if parsed_dt in datas_com_dados:
                st.session_state['selected_calendar_date'] = parsed_dt
        except Exception:
            pass

    st.markdown("---")

    # -------------------------------------------------------------------
    # 3. DETALHAMENTO POR HORÁRIO NO DIA SELECIONADO (5 barras por hora)
    # -------------------------------------------------------------------
    target_date = st.session_state['selected_calendar_date']
    
    col_d1, col_d2 = st.columns([2, 1])
    with col_d1:
        st.subheader(f"Distribuição por Horário — Dia {target_date.strftime('%d/%m/%Y')}")
    with col_d2:
        datas_ordenadas = sorted(list(datas_com_dados))
        novo_dia = st.selectbox(
            "Selecione o dia para detalhar:",
            options=datas_ordenadas,
            format_func=lambda d: d.strftime('%d/%m/%Y'),
            index=datas_ordenadas.index(target_date) if target_date in datas_ordenadas else 0
        )
        if novo_dia != target_date:
            st.session_state['selected_calendar_date'] = novo_dia
            st.rerun()

    df_dia = df_temporal[df_temporal['Data'] == target_date]
    
    if df_dia.empty:
        st.info(f"Não foram encontradas respostas registradas no dia {target_date.strftime('%d/%m/%Y')}.")
        return

    st.caption(f"Total de respostas registradas nesta data: **{len(df_dia)}**")

    # Montar grid de 00:00 às 23:00 para todas as comunidades (barras agrupadas)
    horas_ativas = sorted(df_dia['Hora'].unique())
    if horas_ativas:
        min_h = max(0, min(horas_ativas) - 1)
        max_h = min(23, max(horas_ativas) + 1)
        intervalo_horas = list(range(min_h, max_h + 1))
    else:
        intervalo_horas = list(range(24))

    grid = pd.MultiIndex.from_product([intervalo_horas, all_comunidades], names=['Hora', 'Qual a sua comunidade?']).to_frame().reset_index(drop=True)
    
    counts_hora = df_dia.groupby(['Hora', 'Qual a sua comunidade?']).size().reset_index(name='Quantidade')
    
    df_grouped = pd.merge(grid, counts_hora, on=['Hora', 'Qual a sua comunidade?'], how='left').fillna(0)
    df_grouped['Quantidade'] = df_grouped['Quantidade'].astype(int)
    df_grouped['Hora_Label'] = df_grouped['Hora'].apply(lambda h: f"{h:02d}:00")

    # Gráfico com barras agrupadas (5 barras lado a lado por hora)
    fig_hora = px.bar(
        df_grouped,
        x='Hora_Label',
        y='Quantidade',
        color='Qual a sua comunidade?',
        barmode='group',
        text='Quantidade',
        color_discrete_map=community_colors,
        labels={'Hora_Label': 'Horário do Dia', 'Quantidade': 'Quantidade de Respostas', 'Qual a sua comunidade?': 'Comunidade'}
    )
    
    fig_hora.update_traces(textposition='outside')
    fig_hora.update_layout(
        xaxis_title="Horário do Dia",
        yaxis_title="Quantidade de Respostas",
        legend_title="Comunidade",
        height=480
    )
    
    st.plotly_chart(fig_hora, width='stretch')
