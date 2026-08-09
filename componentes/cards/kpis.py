import streamlit as st
import pandas as pd

def render_kpi_cards(df_filtered: pd.DataFrame):
    col1, col2, col3 = st.columns(3)
    
    total = len(df_filtered)
    
    with col1:
        st.metric("Quantidade de Respostas", total)
    
    with col2:
        if 'Você é dizimista?' in df_filtered.columns:
            dizimistas = (df_filtered['Você é dizimista?'] == 'Sim').sum()
            pct_diz = (dizimistas / total * 100) if total > 0 else 0
            st.metric("Dizimistas", f"{dizimistas} ({pct_diz:.1f}%)")
        else:
            st.metric("Dizimistas", 0)
    
    with col3:
        if 'Participa de algum grupo, pastoral ou movimento?' in df_filtered.columns:
            agentes = (df_filtered['Participa de algum grupo, pastoral ou movimento?'] == 'Sim').sum()
            pct_agentes = (agentes / total * 100) if total > 0 else 0
            st.metric("Agentes de Pastoral", f"{agentes} ({pct_agentes:.1f}%)")
        else:
            st.metric("Agentes de Pastoral", 0)
