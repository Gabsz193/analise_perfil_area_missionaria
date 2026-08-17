import streamlit as st
import pandas as pd
import os

@st.cache_data
def load_data():
    clean_file = "ÁREA_MISSIONÁRIA_SAGRADA_FAMÍLIA_JAPIIM_2_LIMPO.xlsx"
    original_file = "ÁREA MISSIONÁRIA SAGRADA FAMÍLIAJAPIIM 2(1-364).xlsx"
    
    file_to_use = clean_file if os.path.exists(clean_file) else original_file
    df = pd.read_excel(file_to_use)
    return df, file_to_use

def get_last_updated():
    ts_file = "analises/ultima_atualizacao.txt"
    if os.path.exists(ts_file):
        with open(ts_file, "r", encoding="utf-8") as f:
            return f.read().strip()
    from datetime import datetime
    return datetime.now().strftime("%d/%m/%Y às %H:%M")
