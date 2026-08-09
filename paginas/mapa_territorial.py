import pandas as pd
from componentes.graficos.territorial import render_territorial_view

def render_page(df_filtered: pd.DataFrame):
    render_territorial_view(df_filtered)
