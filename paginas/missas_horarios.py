import pandas as pd
from componentes.graficos.missas import render_missas_view

def render_page(df_filtered: pd.DataFrame):
    render_missas_view(df_filtered)
