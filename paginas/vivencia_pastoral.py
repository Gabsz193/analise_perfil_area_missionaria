import pandas as pd
from componentes.graficos.pastoral import render_pastoral_charts

def render_page(df_filtered: pd.DataFrame):
    render_pastoral_charts(df_filtered)
