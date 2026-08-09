import pandas as pd
from componentes.graficos.dizimo_agentes import render_dizimo_agentes_view

def render_page(df_filtered: pd.DataFrame):
    render_dizimo_agentes_view(df_filtered)
