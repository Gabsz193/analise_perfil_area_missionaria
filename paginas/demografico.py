import pandas as pd
from componentes.graficos.demografia import render_demographics_charts

def render_page(df_filtered: pd.DataFrame):
    render_demographics_charts(df_filtered)
