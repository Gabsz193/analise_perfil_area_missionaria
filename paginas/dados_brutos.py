import streamlit as st
import pandas as pd

def render_page(df_filtered: pd.DataFrame):
    st.header("Visualização e Busca de Dados Brutos")
    st.write("Filtre e pesquise os dados diretamente na tabela abaixo:")
    
    search_term = st.text_input("Pesquisar qualquer termo na tabela (ex: Japiim, Pós-graduação, Catequese...):")
    
    df_display = df_filtered.copy()
    if search_term:
        mask = df_display.astype(str).apply(lambda row: row.str.contains(search_term, case=False, na=False)).any(axis=1)
        df_display = df_display[mask]
    
    st.dataframe(df_display, width='stretch')
    
    # Download dos dados filtrados em CSV
    csv_data = df_display.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Baixar Dados Filtrados (CSV)",
        data=csv_data,
        file_name="dados_area_missionaria_filtrados.csv",
        mime="text/csv"
    )
